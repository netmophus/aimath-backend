"""
Paiement NITA — second moyen (avec les cartes Fahimta) de créditer
abonnement_actif_jusqu_au. Voir comptes/nita.py pour le client HTTP/mock et
le catalogue de plans, comptes/models.py pour PaiementNita.

GET  n/a
GET  /api/eleve/nita/etat/      (élève connecté)  → {actif, paiement en attente éventuel}
POST /api/eleve/nita/initier/   (élève connecté)  → crée l'achat NITA (ou reprend celui en attente), renvoie {reference, requestId, ...}
POST /api/nita/callback/        (PUBLIC, pas de JWT — appelé par NITA)     → déclencheur, RE-VÉRIFIE toujours
POST /api/eleve/nita/verifier/  (élève connecté)  → filet de secours, même logique de crédit que le callback
POST /api/nita/mock/confirmer/  (admin, actif SEULEMENT si NITA_MOCK)      → simule une confirmation NITA

RÈGLES DE SÉCURITÉ (voir comptes/nita.py pour le détail) :
- Le webhook NE FAIT JAMAIS confiance au statut reçu dans son body/sa query
  — il ré-interroge activement NITA (nita_check_status) avant de créditer.
- Idempotence stricte : `crediter_paiement_nita()` verrouille la ligne
  PaiementNita (select_for_update) et vérifie qu'elle n'est pas déjà
  "confirme" avant de toucher à l'abonnement — callback et "vérifier" (ou
  deux appels concurrents du même mécanisme) partagent CETTE MÊME fonction,
  jamais deux implémentations séparées du crédit.
"""

import logging
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .cartes import formater_date_fr
from .models import PaiementNita, User
from .nita import (
    ETAT_BLOQUE,
    ETAT_ECHOUE,
    ETAT_PAYE,
    PLANS_NITA,
    NitaError,
    generer_request_id,
    nita_actif,
    ResultatAnnulation,
    nita_annuler_achat,
    nita_check_status,
    nita_creer_achat,
    normaliser_telephone_nita,
)
from .nita_serializers import (
    InitierPaiementNitaSerializer,
    MockConfirmerSerializer,
    VerifierPaiementNitaSerializer,
)
from .permissions import IsAdminRole, IsEleveActif
from .sms import envoyer_sms

logger = logging.getLogger(__name__)

MESSAGE_DESACTIVE = "Le paiement NITA est temporairement indisponible. Réessaie plus tard."
# Une ligne créée mais sans référence depuis plus longtemps que ça est une
# génération qui a échoué en route (process arrêté) : on la clôture.
DELAI_GENERATION_ORPHELINE = timedelta(minutes=2)


def _reponse_desactive():
    return Response({"detail": MESSAGE_DESACTIVE, "code": "nita_desactive"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


def _expire_le(paiement):
    return paiement.date_creation + timedelta(hours=settings.NITA_REFERENCE_TTL_HEURES)


def _serialiser(paiement) -> dict:
    return {
        "reference": paiement.reference_nita,
        "requestId": paiement.request_id,
        "montant": paiement.montant,
        "duree_jours": paiement.duree_jours,
        "etat": paiement.statut,
        "expire_le": _expire_le(paiement).isoformat(),
    }


def _expirer_si_besoin(paiement) -> bool:
    """Passe un paiement EN_ATTENTE périmé à EXPIRE. Retourne True si expiré."""
    if paiement.statut == PaiementNita.Statut.EN_ATTENTE and timezone.now() >= _expire_le(paiement):
        PaiementNita.objects.filter(pk=paiement.pk, statut=PaiementNita.Statut.EN_ATTENTE).update(
            statut=PaiementNita.Statut.EXPIRE
        )
        paiement.statut = PaiementNita.Statut.EXPIRE
        return True
    return paiement.statut == PaiementNita.Statut.EXPIRE


def crediter_paiement_nita(paiement_id: int, diagnostic: str = "", payeur: str = "") -> bool:
    """Crédite l'abonnement pour ce PaiementNita SI ET SEULEMENT SI il est
    encore "en_attente" — appelée uniquement après que l'appelant a lui-même
    obtenu de NITA une PREUVE FINANCIÈRE (ResultatStatut.paye), jamais sur la
    foi d'un statut reçu.

    Verrouille la ligne (select_for_update) : deux appels concurrents (webhook,
    "vérifier", polling) se sérialisent ici ; le second voit "confirme" et ne
    crédite pas. Un paiement échoué/expiré/invalidé ne peut jamais être
    crédité. Retourne True si CET appel a crédité.

    Le SMS de confirmation est envoyé ICI (un seul point de crédit), après la
    transaction, et seulement quand le crédit a réellement eu lieu."""
    with transaction.atomic():
        paiement = PaiementNita.objects.select_for_update().get(pk=paiement_id)
        if paiement.statut != PaiementNita.Statut.EN_ATTENTE:
            return False

        user = User.objects.select_for_update().get(pk=paiement.user_id)
        aujourdhui = timezone.localdate()
        base = max(aujourdhui, user.abonnement_actif_jusqu_au or aujourdhui)
        nouvelle_date = base + timedelta(days=paiement.duree_jours)
        user.abonnement_actif_jusqu_au = nouvelle_date
        user.save(update_fields=["abonnement_actif_jusqu_au"])

        paiement.statut = PaiementNita.Statut.CONFIRME
        paiement.date_confirmation = timezone.now()
        if diagnostic:
            paiement.diagnostic = diagnostic
        if payeur:
            paiement.payeur_masque = payeur
        paiement.save(update_fields=["statut", "date_confirmation", "diagnostic", "payeur_masque"])

        telephone = user.telephone

    envoyer_sms(
        telephone,
        f"Fahimta : ton abonnement est actif jusqu'au {formater_date_fr(nouvelle_date)}. Bon travail !",
    )
    return True


def verifier_paiement(paiement_id: int, *, forcer: bool = False) -> dict:
    """Vérifie auprès de NITA puis crédite si (et seulement si) le paiement
    est prouvé. Point UNIQUE partagé par le webhook et « Vérifier mon
    paiement ». Lève NitaError si NITA est injoignable. Retourne
    {"etat": statut FAHIMTA, "credite": bool}."""
    EA = PaiementNita.Statut.EN_ATTENTE
    with transaction.atomic():
        p = PaiementNita.objects.select_for_update().get(pk=paiement_id)
        if p.statut != EA:
            return {"etat": p.statut, "credite": False}
        if _expirer_si_besoin(p):
            return {"etat": p.statut, "credite": False}
        if not p.reference_nita:
            return {"etat": p.statut, "credite": False}
        maintenant = timezone.now()
        recent = p.derniere_verification and (maintenant - p.derniere_verification).total_seconds() < settings.NITA_VERIF_INTERVALLE_SECONDES
        if recent and not forcer:
            return {"etat": p.statut, "credite": False}
        p.derniere_verification = maintenant
        p.save(update_fields=["derniere_verification"])
        request_id, reference, montant, telephone = p.request_id, p.reference_nita, p.montant, p.telephone

    # Appel réseau HORS verrou.
    resultat = nita_check_status(
        request_id=request_id,
        reference=reference,
        telephone_nita=normaliser_telephone_nita(telephone),
        montant=montant,
    )

    if resultat.etat == ETAT_PAYE:
        credite = crediter_paiement_nita(paiement_id, diagnostic=resultat.resume, payeur=resultat.payeur)
        return {"etat": PaiementNita.objects.get(pk=paiement_id).statut, "credite": credite}

    if resultat.etat == ETAT_ECHOUE:  # data.code "2" : annulé chez NITA
        PaiementNita.objects.filter(pk=paiement_id, statut=EA).update(
            statut=PaiementNita.Statut.ANNULE, diagnostic=resultat.resume
        )
    elif resultat.etat == ETAT_BLOQUE:  # data.code "3" : conservé, jamais crédité
        PaiementNita.objects.filter(pk=paiement_id, statut=EA).update(
            statut=PaiementNita.Statut.BLOQUE, diagnostic=resultat.resume
        )
    else:
        PaiementNita.objects.filter(pk=paiement_id, statut=EA).update(diagnostic=resultat.resume)
        if resultat.etat != "en_attente":
            logger.warning("NITA : état non concluant pour request_id=%s : %s", request_id, resultat.raison)
    return {"etat": PaiementNita.objects.get(pk=paiement_id).statut, "credite": False}


MESSAGES_ETAT = {
    "en_attente": "Paiement pas encore confirmé. Une fois payé dans MYNITA, appuie sur « Vérifier mon paiement ».",
    "confirme": "✅ Paiement confirmé, abonnement crédité.",
    "echoue": "Le paiement a échoué ou a été annulé. Tu peux générer une nouvelle référence.",
    "expire": "Cette référence a expiré. Génère une nouvelle référence.",
    "bloque": "Ce paiement est bloqué chez NITA. Contacte le support avec ta référence.",
    "annule": "Paiement annulé. Tu peux générer une nouvelle référence.",
    "invalide": "Ce paiement a été invalidé. Contacte le support si tu as réellement payé.",
}


class EtatNitaView(APIView):
    """GET /api/eleve/nita/etat/ — le paiement en attente de l'élève (s'il y
    en a un) pour le retrouver après un rechargement de la page, sans
    générer de nouvelle référence."""

    permission_classes = [IsEleveActif]

    def get(self, request):
        if not nita_actif():
            return Response({"actif": False, "paiement": None})
        paiement = (
            PaiementNita.objects.filter(user=request.user)
            .exclude(reference_nita__isnull=True).exclude(reference_nita="")
            .order_by("-date_creation").first()
        )
        if paiement is not None:
            _expirer_si_besoin(paiement)
            if paiement.statut in (PaiementNita.Statut.CONFIRME, PaiementNita.Statut.ANNULE):
                paiement = None  # crédité ou annulé volontairement : rien à reprendre
        return Response({"actif": True, "paiement": _serialiser(paiement) if paiement else None})


class InitierPaiementNitaView(APIView):
    """POST /api/eleve/nita/initier/ — { "plan": "mensuel" }. Reprend la
    référence en attente non expirée au lieu d'en créer une nouvelle."""

    permission_classes = [IsEleveActif]

    def post(self, request):
        if not nita_actif():
            return _reponse_desactive()
        serializer = InitierPaiementNitaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = PLANS_NITA[serializer.validated_data["plan"]]
        user = request.user
        EA = PaiementNita.Statut.EN_ATTENTE

        with transaction.atomic():
            # Verrou sur l'élève : deux clics/onglets simultanés se sérialisent.
            User.objects.select_for_update().get(pk=user.pk)
            for ancien in PaiementNita.objects.filter(user=user, statut=EA):
                if _expirer_si_besoin(ancien):
                    continue
                if ancien.reference_nita:
                    return Response({**_serialiser(ancien), "repris": True}, status=status.HTTP_200_OK)
                if timezone.now() - ancien.date_creation < DELAI_GENERATION_ORPHELINE:
                    return Response(
                        {"detail": "Génération de la référence en cours, patiente quelques secondes."},
                        status=status.HTTP_409_CONFLICT,
                    )
                PaiementNita.objects.filter(pk=ancien.pk, statut=EA).update(statut=PaiementNita.Statut.ECHOUE)

            request_id = generer_request_id()
            # La ligne existe dès ici (reference_nita vide) : un échec juste
            # après reste traçable ("echoue"), jamais une tentative perdue.
            paiement = PaiementNita.objects.create(
                user=user,
                telephone=user.telephone,
                montant=plan["montant"],
                duree_jours=plan["duree_jours"],
                request_id=request_id,
                statut=EA,
            )

        telephone_nita = normaliser_telephone_nita(user.telephone)
        url_callback = request.build_absolute_uri("/api/nita/callback/")
        try:
            reference = nita_creer_achat(
                request_id=request_id,
                montant=plan["montant"],
                motif=f"Abonnement Fahimta - {plan['label']}",
                telephone_nita=telephone_nita,
                url_callback=url_callback,
            )
        except Exception:
            # NitaError ou bug imprévu : détail déjà loggé à l'origine ; ici
            # la trace situe l'appel. Jamais de référence affichée.
            logger.exception(
                "Échec de l'initiation du paiement NITA (user_id=%s, request_id=%s)", user.id, request_id
            )
            PaiementNita.objects.filter(pk=paiement.pk).update(statut=PaiementNita.Statut.ECHOUE)
            return Response(
                {"detail": "Paiement NITA indisponible. Réessaie dans quelques instants."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        paiement.reference_nita = str(reference)
        paiement.beneficiaire = getattr(reference, "beneficiaire", "") or ""
        paiement.save(update_fields=["reference_nita", "beneficiaire"])
        return Response({**_serialiser(paiement), "repris": False}, status=status.HTTP_201_CREATED)


class NitaCallbackView(APIView):
    """
    POST /api/nita/callback/ — PUBLIC (appelé par les serveurs NITA, sans
    JWT). Le body n'est JAMAIS cru : seul `requestId` sert à retrouver le
    paiement ; l'état réel est re-vérifié auprès de NITA (verifier_paiement)
    avant tout crédit. Répond toujours 200 (pas de retentatives en boucle).
    Désactivé (NITA_ENABLED faux) : ne vérifie ni ne crédite rien.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        if not nita_actif():
            return Response({"detail": "Désactivé."}, status=status.HTTP_200_OK)
        return self._traiter(request)

    def get(self, request):
        """Notification v1 : GET ?status=1&transaction_id=ACHAT… (non signée).
        transaction_id = codeAchat (notre reference_nita), PAS le requestId.
        `status` n'est jamais utilisé : seule la vérification checkAchatStatus compte."""
        if not nita_actif():
            return Response({"detail": "Désactivé."}, status=status.HTTP_200_OK)
        return self._traiter(request)

    def _traiter(self, request):
        data = getattr(request, "data", None) or {}
        if request.headers.get("X-NT-SIGNATURE"):
            # v2 (futur) : notification signée HMAC. Non exploitée tant que le compte est en v1 ;
            # de toute façon rien n'est cru sans checkAchatStatus.
            logger.info("Callback NITA : en-tête de signature HMAC reçu (ignoré en v1).")
        request_id = data.get("requestId") or request.query_params.get("requestId")
        transaction_id = (
            request.query_params.get("transaction_id") or data.get("transaction_id")
            or data.get("codeAchat") or request.query_params.get("codeAchat")
        )
        if not request_id and not transaction_id:
            return Response({"detail": "Identifiant de transaction manquant."}, status=status.HTTP_200_OK)
        if request_id:
            paiement = PaiementNita.objects.filter(request_id=request_id).first()
        else:
            paiement = PaiementNita.objects.filter(reference_nita=str(transaction_id)).first()
        if paiement is None:
            return Response({"detail": "requestId inconnu."}, status=status.HTTP_200_OK)
        if paiement.statut == PaiementNita.Statut.CONFIRME:
            return Response({"detail": "Déjà confirmé."}, status=status.HTTP_200_OK)
        try:
            resultat = verifier_paiement(paiement.pk, forcer=True)
        except NitaError as exc:
            logger.warning("Callback NITA : vérification impossible pour request_id=%s : %s", request_id, exc)
            return Response({"detail": "Vérification NITA impossible pour l'instant."}, status=status.HTTP_200_OK)
        if resultat["etat"] == PaiementNita.Statut.CONFIRME:
            return Response({"detail": "OK"}, status=status.HTTP_200_OK)
        return Response({"detail": "Paiement non confirmé pour l'instant."}, status=status.HTTP_200_OK)


class VerifierPaiementNitaView(APIView):
    """
    POST /api/eleve/nita/verifier/ — { "requestId": "FAH-..." } : « Vérifier
    mon paiement » (et polling). Même logique de crédit que le webhook
    (verifier_paiement). Limité aux paiements de l'élève connecté.
    """

    permission_classes = [IsEleveActif]

    def post(self, request):
        if not nita_actif():
            return _reponse_desactive()
        serializer = VerifierPaiementNitaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request_id = serializer.validated_data["requestId"]

        paiement = PaiementNita.objects.filter(request_id=request_id, user=request.user).first()
        if paiement is None:
            return Response({"detail": "Paiement introuvable."}, status=status.HTTP_404_NOT_FOUND)

        try:
            resultat = verifier_paiement(paiement.pk)
        except NitaError as exc:
            logger.warning(
                "Vérification manuelle NITA impossible (user_id=%s, request_id=%s) : %s",
                request.user.id, request_id, exc,
            )
            return Response(
                {"detail": "NITA est injoignable pour l'instant. Réessaie dans quelques secondes."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        etat = resultat["etat"]
        user = User.objects.get(pk=paiement.user_id)
        confirme = etat == PaiementNita.Statut.CONFIRME
        return Response(
            {
                "confirme": confirme,
                "etat": etat,
                "message": MESSAGES_ETAT.get(etat, MESSAGES_ETAT["en_attente"]),
                "abonnement_actif_jusqu_au": user.abonnement_actif_jusqu_au if confirme else None,
            }
        )


class AnnulerPaiementNitaView(APIView):
    """
    POST /api/eleve/nita/annuler/ — { "requestId": "FAH-..." } : « Annuler le
    paiement ». Ordre strict :
      1. on interroge NITA : déjà payé → on CRÉDITE (jamais d'annulation) ;
      2. seul l'état « créé, pas encore réglé » (data.code 0) autorise la
         demande d'annulation ; un état non reconnu bloque tout ;
      3. NITA doit CONFIRMER l'annulation (sinon rien ne change chez nous) ;
      4. la ligne passe à « annule » (historique conservé) : une nouvelle
         référence peut alors être générée.
    """

    permission_classes = [IsEleveActif]

    def post(self, request):
        if not nita_actif():
            return _reponse_desactive()
        serializer = VerifierPaiementNitaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        EA = PaiementNita.Statut.EN_ATTENTE
        paiement = PaiementNita.objects.filter(
            request_id=serializer.validated_data["requestId"], user=request.user
        ).first()
        if paiement is None:
            return Response({"detail": "Paiement introuvable."}, status=status.HTTP_404_NOT_FOUND)
        if paiement.statut != EA:
            return Response(
                {"etat": paiement.statut, "annule": paiement.statut == PaiementNita.Statut.ANNULE,
                 "message": MESSAGES_ETAT.get(paiement.statut, "")},
                status=status.HTTP_200_OK if paiement.statut == PaiementNita.Statut.ANNULE else status.HTTP_409_CONFLICT,
            )
        if not paiement.reference_nita:
            return Response({"detail": "Aucune référence à annuler."}, status=status.HTTP_409_CONFLICT)

        telephone_nita = normaliser_telephone_nita(paiement.telephone)
        try:
            avant = nita_check_status(
                request_id=paiement.request_id, reference=paiement.reference_nita,
                telephone_nita=telephone_nita, montant=paiement.montant,
            )
            if avant.etat == ETAT_PAYE:
                credite = crediter_paiement_nita(paiement.pk, diagnostic=avant.resume, payeur=avant.payeur)
                etat = PaiementNita.objects.get(pk=paiement.pk).statut
                user = User.objects.get(pk=paiement.user_id)
                return Response(
                    {"etat": etat, "annule": False, "confirme": etat == PaiementNita.Statut.CONFIRME,
                     "message": "Ce paiement a déjà été effectué : il ne peut pas être annulé. "
                                + MESSAGES_ETAT.get(etat, ""),
                     "abonnement_actif_jusqu_au": user.abonnement_actif_jusqu_au if credite or etat == "confirme" else None},
                    status=status.HTTP_409_CONFLICT,
                )
            if avant.etat == ETAT_ECHOUE:
                PaiementNita.objects.filter(pk=paiement.pk, statut=EA).update(
                    statut=PaiementNita.Statut.ANNULE, diagnostic=avant.resume)
                return Response({"etat": "annule", "annule": True, "message": MESSAGES_ETAT["annule"]})
            if avant.etat != "en_attente":
                logger.warning("Annulation NITA refusée (état non concluant) request_id=%s : %s",
                               paiement.request_id, avant.raison)
                return Response(
                    {"detail": f"Annulation impossible pour l'instant : l'état du paiement n'a pas pu être confirmé par NITA ({avant.raison}). Réessaie dans un instant."},
                    status=status.HTTP_409_CONFLICT,
                )
            try:
                resultat = nita_annuler_achat(request_id=paiement.request_id, reference=paiement.reference_nita)
            except NitaError as exc:
                # Timeout / erreur 500 : on ne suppose rien, on relit le statut réel.
                logger.warning("Annulation NITA en erreur (request_id=%s) : %s", paiement.request_id, exc)
                resultat = ResultatAnnulation(False, "erreur d'appel", "")
            if not resultat.ok:
                apres = nita_check_status(
                    request_id=paiement.request_id, reference=paiement.reference_nita,
                    telephone_nita=telephone_nita, montant=paiement.montant,
                )
                if apres.etat == ETAT_PAYE:
                    credite = crediter_paiement_nita(paiement.pk, diagnostic=apres.resume, payeur=apres.payeur)
                    etat = PaiementNita.objects.get(pk=paiement.pk).statut
                    user = User.objects.get(pk=paiement.user_id)
                    return Response(
                        {"etat": etat, "annule": False, "confirme": etat == "confirme",
                         "message": "Ce paiement a été effectué entre-temps : il ne peut pas être annulé. "
                                    + MESSAGES_ETAT.get(etat, ""),
                         "abonnement_actif_jusqu_au": user.abonnement_actif_jusqu_au if etat == "confirme" else None},
                        status=status.HTTP_409_CONFLICT,
                    )
                if apres.etat == ETAT_ECHOUE:  # code 2 confirmé par NITA
                    resultat = ResultatAnnulation(True, "code 2 constaté", apres.resume)
        except NitaError as exc:
            logger.warning("Annulation NITA impossible (user_id=%s, request_id=%s) : %s",
                           request.user.id, paiement.request_id, exc)
            return Response(
                {"detail": "NITA est injoignable pour l'instant. Réessaie dans quelques secondes."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        if not resultat.ok:
            PaiementNita.objects.filter(pk=paiement.pk, statut=EA).update(
                diagnostic=f"Annulation non confirmée : {resultat.raison} | {resultat.resume}"[:1500])
            return Response(
                {"detail": f"NITA n'a pas confirmé l'annulation ({resultat.raison}). Ton paiement reste en attente ; "
                           "si tu viens de payer, appuie sur « Vérifier mon paiement »."},
                status=status.HTTP_409_CONFLICT,
            )
        PaiementNita.objects.filter(pk=paiement.pk, statut=EA).update(
            statut=PaiementNita.Statut.ANNULE,
            diagnostic=f"Annulé (confirmé par NITA) : {resultat.resume}"[:1500],
        )
        return Response({"etat": "annule", "annule": True, "message": MESSAGES_ETAT["annule"]})


class NitaMockConfirmerView(APIView):
    """
    POST /api/nita/mock/confirmer/ — { "requestId": "FAH-..." } : bascule
    la réponse SIMULÉE de nita_check_status() à "payé" (tests uniquement).
    N'existe RÉELLEMENT que si settings.NITA_MOCK est vrai (jamais en
    production) ; réservé admin en plus.
    """

    permission_classes = [IsAdminRole]

    def post(self, request):
        if not settings.NITA_MOCK:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = MockConfirmerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request_id = serializer.validated_data["requestId"]

        if not PaiementNita.objects.filter(request_id=request_id).exists():
            return Response({"detail": "requestId inconnu."}, status=status.HTTP_404_NOT_FOUND)

        cache.set(f"nita_mock_paye_{request_id}", True)
        return Response({"detail": f"Paiement simulé confirmé pour {request_id}."})
