"""Audit des paiements NITA « confirmés » et annulation d'un crédit injustifié.

  python manage.py nita_audit
      Lecture seule : re-vérifie auprès de NITA CHAQUE paiement confirmé avec
      le contrôle strict (data.code), sans rien modifier.

  python manage.py nita_audit --corriger <request_id> --ancien-abonnement aucun|AAAA-MM-JJ [--appliquer]
      Annule le crédit d'UN paiement, à ces conditions toutes réunies :
        - NITA répond explicitement « créé, pas encore réglé » (jamais « payé »,
          jamais une réponse inconnue/injoignable) ;
        - l'abonnement actuel de l'élève est exactement celui que ce crédit a
          produit (aucune autre carte/paiement n'est venu s'y ajouter) ;
      puis restaure l'abonnement indiqué et passe le paiement à « invalidé »
      (la ligne, la référence et le montant sont CONSERVÉS pour la traçabilité).
      Sans --appliquer : simulation, rien n'est écrit.

Aucun secret ni numéro complet n'est affiché.
"""
import json

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from comptes.models import PaiementNita, User
from comptes.nita import ETAT_EN_ATTENTE, ETAT_PAYE, NitaError, nita_check_status, normaliser_telephone_nita


def _tel(t):
    t = t or ""
    return t[:4] + "****" + t[-2:]


class Command(BaseCommand):
    help = "Audite les paiements NITA confirmés ; annule un crédit injustifié."

    def add_arguments(self, parser):
        parser.add_argument("--corriger", metavar="REQUEST_ID")
        parser.add_argument("--ancien-abonnement", metavar="aucun|AAAA-MM-JJ")
        parser.add_argument("--appliquer", action="store_true")
        parser.add_argument(
            "--absence-paiement-attestee", action="store_true",
            help="Accepte une réponse NITA inconnue/introuvable (jamais « payé ») sur attestation humaine qu'aucun paiement n'a été fait.",
        )

    def _verifier(self, p):
        return nita_check_status(
            request_id=p.request_id,
            reference=p.reference_nita,
            telephone_nita=normaliser_telephone_nita(p.telephone),
            montant=p.montant,
        )

    def handle(self, *args, **o):
        if o["corriger"]:
            return self.corriger(o)
        confirmes = list(PaiementNita.objects.filter(statut=PaiementNita.Statut.CONFIRME).select_related("user").order_by("date_creation"))
        self.stdout.write(f"{len(confirmes)} paiement(s) confirmé(s).")
        for p in confirmes:
            try:
                r = self._verifier(p)
                verdict = f"NITA: {r.etat} ({r.raison})"
            except NitaError as exc:
                verdict = f"NITA injoignable ({exc})"
            self.stdout.write(
                f"id={p.id} {_tel(p.telephone)} {p.montant} FCFA ref={p.reference_nita} request={p.request_id} "
                f"créé={p.date_creation:%Y-%m-%d %H:%M} confirmé={p.date_confirmation:%Y-%m-%d %H:%M} "
                f"abo={p.user.abonnement_actif_jusqu_au} | {verdict}"
            )
        self.stdout.write("Règle : seul « paye » est légitime. « en_attente » = crédit injustifié à annuler.")

    def corriger(self, o):
        rid, ancien = o["corriger"], o["ancien_abonnement"]
        if not ancien:
            raise CommandError("--ancien-abonnement est obligatoire (aucun ou AAAA-MM-JJ).")
        ancienne_date = None if ancien == "aucun" else timezone.datetime.strptime(ancien, "%Y-%m-%d").date()
        p = PaiementNita.objects.select_related("user").filter(request_id=rid).first()
        if p is None:
            raise CommandError("request_id introuvable.")
        if p.statut != PaiementNita.Statut.CONFIRME:
            raise CommandError(f"ABANDON : ce paiement est « {p.statut} », pas « confirme ».")
        try:
            r = self._verifier(p)
        except NitaError as exc:
            raise CommandError(f"ABANDON : NITA injoignable ({exc}). Rien n'a été modifié.")
        self.stdout.write(f"Vérification NITA : {r.etat} ({r.raison})")
        if r.etat == ETAT_PAYE:
            raise CommandError("ABANDON : NITA indique que le paiement est réglé. Aucune annulation.")
        if "état financier non reconnu" in r.raison:
            raise CommandError(f"ABANDON : NITA renvoie un état financier non reconnu ({r.raison}) : jamais d'annulation automatique.")
        if r.etat != ETAT_EN_ATTENTE and not o["absence_paiement_attestee"]:
            raise CommandError("ABANDON : NITA ne dit pas explicitement « pas encore réglé ». Aucune correction automatique.")
        credit_attendu = timezone.localtime(p.date_confirmation).date() + timezone.timedelta(days=p.duree_jours)
        user = p.user
        if user.abonnement_actif_jusqu_au != credit_attendu:
            raise CommandError(
                f"ABANDON : abonnement actuel {user.abonnement_actif_jusqu_au} ≠ crédit de ce paiement {credit_attendu} : "
                "un autre crédit s'y est ajouté, correction manuelle nécessaire."
            )
        sauvegarde = {
            "paiement": {"id": p.id, "request_id": p.request_id, "reference": p.reference_nita, "montant": p.montant,
                         "statut": p.statut, "date_confirmation": str(p.date_confirmation)},
            "user": {"id": user.id, "abonnement_avant_correction": str(user.abonnement_actif_jusqu_au)},
        }
        self.stdout.write("[sauvegarde] " + json.dumps(sauvegarde, ensure_ascii=False))
        self.stdout.write(f"Abonnement : {user.abonnement_actif_jusqu_au} -> {ancienne_date or 'aucun'} ; paiement -> invalide")
        if not o["appliquer"]:
            self.stdout.write("SIMULATION : rien n'a été écrit (ajouter --appliquer).")
            return
        with transaction.atomic():
            u = User.objects.select_for_update().get(pk=user.pk)
            q = PaiementNita.objects.select_for_update().get(pk=p.pk)
            assert q.statut == PaiementNita.Statut.CONFIRME and u.abonnement_actif_jusqu_au == credit_attendu
            u.abonnement_actif_jusqu_au = ancienne_date
            u.save(update_fields=["abonnement_actif_jusqu_au"])
            q.statut = PaiementNita.Statut.INVALIDE
            q.diagnostic = ((q.diagnostic or "") + f"\nCrédit annulé le {timezone.now():%Y-%m-%d %H:%M} : NITA = {r.etat} ({r.raison}). {r.resume}")[:2000]
            q.save(update_fields=["statut", "diagnostic"])
        u.refresh_from_db()
        self.stdout.write(f"TERMINÉ : abonnement = {u.abonnement_actif_jusqu_au}, paiement conservé en « invalide ». Aucun SMS envoyé.")
