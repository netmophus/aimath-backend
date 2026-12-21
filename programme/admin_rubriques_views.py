"""
Administration pédagogique — chargement progressif et sauvegarde ciblée (réservé au rôle admin).

L'ancienne page d'édition téléchargeait toute la leçon (jusqu'à plusieurs Mo) et montait tous les éditeurs ; ces routes permettent
de charger seulement ce que l'on édite, et d'enregistrer UNE rubrique / UN exercice à la fois :

GET  /api/admin/lecons/{id}/resume/                     métadonnées + catalogue (rubriques avec taille, exercices avec titre/difficulté)
GET  /api/admin/lecons/{id}/rubriques/{champ}/          contenu d'une rubrique + empreinte (etag)
PUT  /api/admin/lecons/{id}/rubriques/{champ}/          {contenu, etag} → enregistre (409 si modifiée entre-temps)
GET  /api/admin/lecons/{id}/exercices/{eid}/            énoncé + corrigé + empreinte
PUT  /api/admin/lecons/{id}/exercices/{eid}/            {enonce, corrige, difficulte, acces_*, etag}
POST /api/admin/lecons/{id}/exercices/                  crée un exercice (ajouté à la fin)
DELETE /api/admin/lecons/{id}/exercices/{eid}/?etag=    supprime UN exercice (action explicite, sauvegardée avant)
POST /api/admin/lecons/{id}/exercices/ordre/            {ids: [...]} réordonne (liste complète des exercices de la leçon)
PUT  /api/admin/lecons/{id}/meta/                       {titre?, acces_rubriques?, videos?, ressources?, etag} (pas de texte de rubrique)

Contrôle d'écrasement : chaque lecture renvoie un `etag` ; une écriture avec un etag périmé est refusée (409) et ne modifie rien.
Historique : avant chaque écriture, une copie complète de la leçon est ajoutée à `VersionLecon` (la même que celle des accès par jeton,
donc restaurable avec /api/contenu/lecons/{id}/restaurer/).
"""
import hashlib
import json
import re

from django.db import transaction
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from comptes.permissions import IsAdminRole

from .acces import droits_lecon
from .contenu_views import CHAMPS_TEXTE, contenu_lecon, etag_de
from .lecon_serializers import LeconEcritureSerializer, construire_libelle
from .models import Exercice, Lecon
from .models_contenu import VersionLecon

LIBELLES_RUBRIQUES = {
    "histoire": "1. Pourquoi cette notion ?",
    "objectifs_pedagogiques": "2. Objectifs pédagogiques",
    "prerequis_texte": "3. Prérequis",
    "cours_redige": "4. Cours",
    "demonstrations": "5. Démonstrations",
    "a_retenir": "6. À retenir",
    "sujet_examen": "9. Sujet type examen",
    "simuler_pour_comprendre": "10. Simuler pour comprendre",
    "pour_aller_plus_loin": "11. Pour aller plus loin",
}
TAILLE_MAX_RUBRIQUE = 2_000_000  # garde-fou (plus que la plus grosse leçon actuelle, ≈ 1,1 Mo au total)


def _hash(valeur) -> str:
    return hashlib.sha256(json.dumps(valeur, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:32]


def etag_rubrique(lecon: Lecon, champ: str) -> str:
    return _hash(getattr(lecon, champ) or "")


def etag_exercice(e: Exercice) -> str:
    return _hash([e.enonce, e.corrige, e.difficulte, e.acces_enonce, e.acces_corrige])


def _meta(lecon: Lecon) -> dict:
    return {
        "titre": lecon.titre,
        "acces_rubriques": droits_lecon(lecon),
        "videos": [{"id": v.id, "titre": v.titre, "url": v.url, "description": v.description, "ordre": v.ordre} for v in lecon.videos.all()],
        "ressources": [{"id": r.id, "titre": r.titre, "url": r.url, "ordre": r.ordre} for r in lecon.ressources.all()],
    }


def etag_meta(lecon: Lecon) -> str:
    return _hash(_meta(lecon))


_MD = re.compile(r"[#*_`>$\\\[\]|]|^\s*[-+]\s+|^\s*\d+[.)]\s+", re.M)


def titre_exercice(enonce: str) -> str:
    """Première ligne utile de l'énoncé, débarrassée de la mise en forme — sert d'intitulé dans le catalogue."""
    for ligne in (enonce or "").splitlines():
        t = _MD.sub("", ligne).strip()
        if t:
            return t[:90]
    return "(énoncé vide)"


def _entree_exercice(e: Exercice) -> dict:
    return {
        "id": e.id, "ordre": e.ordre, "difficulte": e.difficulte, "titre": titre_exercice(e.enonce),
        "taille_enonce": len(e.enonce or ""), "taille_corrige": len(e.corrige or ""),
        "acces_enonce": e.acces_enonce, "acces_corrige": e.acces_corrige,
    }


def construire_resume(lecon: Lecon) -> dict:
    notion = lecon.notion
    chap = notion.chapitre
    theme = chap.theme
    prog = theme.programme
    return {
        "id": lecon.id, "titre": lecon.titre, "statut": lecon.statut, "est_gratuit": lecon.est_gratuit,
        "acces_rubriques": droits_lecon(lecon), "modifie_le": lecon.modifie_le.isoformat(),
        "notion": {
            "id": notion.id, "titre": notion.titre, "chapitre": {"id": chap.id, "titre": chap.titre},
            "theme": {"id": theme.id, "titre": theme.titre}, "programme": {"id": prog.id, "libelle": construire_libelle(prog)},
        },
        "prerequis_lecons": [{"id": p.id, "titre": p.titre} for p in lecon.prerequis_lecons.all()],
        "rubriques": [
            {"champ": c, "libelle": LIBELLES_RUBRIQUES[c], "caracteres": len(getattr(lecon, c) or ""), "etag": etag_rubrique(lecon, c)}
            for c in CHAMPS_TEXTE
        ],
        "exercices": [_entree_exercice(e) for e in lecon.exercices.order_by("ordre", "id")],
        "meta": {**_meta(lecon), "etag": etag_meta(lecon)},
    }


def _sauvegarder(lecon: Lecon, request, operation: str, motif: str) -> None:
    contenu = contenu_lecon(lecon)
    VersionLecon.objects.create(
        lecon=lecon, jeton=None, jeton_nom=f"admin #{request.user.pk}"[:80], operation=operation, motif=motif[:300],
        etag=etag_de(contenu), contenu=contenu,
    )


def _conflit(courant: str):
    return Response({"detail": "Ce contenu a été modifié ailleurs depuis votre lecture : rien n'a été enregistré.", "etag_courant": courant}, status=409)


class _Base(APIView):
    permission_classes = [IsAdminRole]

    def lecon_lecture(self, pk):
        return Lecon.objects.select_related("notion__chapitre__theme__programme__matiere", "notion__chapitre__theme__programme__niveau", "notion__chapitre__theme__programme__serie").get(pk=pk)

    def lecon_verrouillee(self, pk):
        return Lecon.objects.select_for_update(of=("self",)).get(pk=pk)


def _404():
    return Response({"detail": "Introuvable."}, status=404)


class ResumeView(_Base):
    def get(self, request, pk):
        try:
            lecon = Lecon.objects.select_related("notion__chapitre__theme__programme").prefetch_related("prerequis_lecons", "videos", "ressources").get(pk=pk)
        except Lecon.DoesNotExist:
            return _404()
        return Response(construire_resume(lecon))


class RubriqueView(_Base):
    def get(self, request, pk, champ):
        if champ not in CHAMPS_TEXTE:
            return _404()
        lecon = Lecon.objects.filter(pk=pk).only("id", champ).first()
        if lecon is None:
            return _404()
        return Response({"champ": champ, "contenu": getattr(lecon, champ) or "", "etag": etag_rubrique(lecon, champ)})

    def put(self, request, pk, champ):
        if champ not in CHAMPS_TEXTE:
            return _404()
        contenu = request.data.get("contenu")
        etag = request.data.get("etag")
        if not isinstance(contenu, str):
            return Response({"detail": "Champ « contenu » (texte) obligatoire."}, status=400)
        if len(contenu) > TAILLE_MAX_RUBRIQUE:
            return Response({"detail": "Contenu trop volumineux."}, status=400)
        if not etag:
            return Response({"detail": "Champ « etag » obligatoire (celui de la dernière lecture)."}, status=400)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return _404()
            courant = etag_rubrique(lecon, champ)
            if etag != courant:
                return _conflit(courant)
            if (getattr(lecon, champ) or "") != contenu:
                _sauvegarder(lecon, request, f"admin:{champ}", LIBELLES_RUBRIQUES[champ])
                setattr(lecon, champ, contenu)
                lecon.save(update_fields=[champ, "modifie_le"])
        return Response({"champ": champ, "caracteres": len(contenu), "etag": etag_rubrique(lecon, champ), "modifie_le": lecon.modifie_le.isoformat()})


class ExerciceEcritureSerializer(serializers.Serializer):
    enonce = serializers.CharField(allow_blank=False, trim_whitespace=False, max_length=TAILLE_MAX_RUBRIQUE)
    corrige = serializers.CharField(allow_blank=True, required=False, trim_whitespace=False, max_length=TAILLE_MAX_RUBRIQUE)
    difficulte = serializers.ChoiceField(choices=Exercice.Difficulte.choices, required=False)
    acces_enonce = serializers.ChoiceField(choices=Exercice.Acces.choices, required=False)
    acces_corrige = serializers.ChoiceField(choices=Exercice.Acces.choices, required=False)


def _detail_exercice(e: Exercice) -> dict:
    return {
        "id": e.id, "ordre": e.ordre, "enonce": e.enonce, "corrige": e.corrige, "difficulte": e.difficulte,
        "acces_enonce": e.acces_enonce, "acces_corrige": e.acces_corrige, "etag": etag_exercice(e),
    }


class ExercicesView(_Base):
    def post(self, request, pk):
        s = ExerciceEcritureSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return _404()
            _sauvegarder(lecon, request, "admin:exercice-creation", "")
            dernier = lecon.exercices.order_by("-ordre").values_list("ordre", flat=True).first() or 0
            e = Exercice.objects.create(lecon=lecon, ordre=dernier + 1, **s.validated_data)
            lecon.save(update_fields=["modifie_le"])
        return Response(_detail_exercice(e), status=201)


class ExerciceView(_Base):
    def _exercice(self, pk, eid):
        return Exercice.objects.filter(lecon_id=pk, pk=eid).first()

    def get(self, request, pk, eid):
        e = self._exercice(pk, eid)
        return _404() if e is None else Response(_detail_exercice(e))

    def put(self, request, pk, eid):
        s = ExerciceEcritureSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        etag = request.data.get("etag")
        if not etag:
            return Response({"detail": "Champ « etag » obligatoire (celui de la dernière lecture)."}, status=400)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return _404()
            e = Exercice.objects.select_for_update().filter(lecon=lecon, pk=eid).first()
            if e is None:
                return _404()
            courant = etag_exercice(e)
            if etag != courant:
                return _conflit(courant)
            _sauvegarder(lecon, request, "admin:exercice", f"exercice {e.ordre}")
            for k, v in s.validated_data.items():
                setattr(e, k, v)
            e.save()
            lecon.save(update_fields=["modifie_le"])
        return Response(_detail_exercice(e))

    def delete(self, request, pk, eid):
        etag = request.query_params.get("etag")
        if not etag:
            return Response({"detail": "Paramètre « etag » obligatoire."}, status=400)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return _404()
            e = Exercice.objects.filter(lecon=lecon, pk=eid).first()
            if e is None:
                return _404()
            courant = etag_exercice(e)
            if etag != courant:
                return _conflit(courant)
            _sauvegarder(lecon, request, "admin:exercice-suppression", f"exercice {e.ordre}")
            e.delete()
            lecon.save(update_fields=["modifie_le"])
        return Response(status=204)


class OrdreExercicesView(_Base):
    def post(self, request, pk):
        ids = request.data.get("ids")
        if not isinstance(ids, list) or not all(isinstance(i, int) for i in ids):
            return Response({"detail": "« ids » : liste d'entiers obligatoire."}, status=400)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return _404()
            existants = set(lecon.exercices.values_list("id", flat=True))
            if set(ids) != existants or len(ids) != len(existants):
                return Response({"detail": "La liste doit contenir exactement les exercices de la leçon."}, status=400)
            _sauvegarder(lecon, request, "admin:exercices-ordre", "")
            for ordre, eid in enumerate(ids, start=1):
                Exercice.objects.filter(pk=eid).update(ordre=ordre)
            lecon.save(update_fields=["modifie_le"])
        return Response([_entree_exercice(e) for e in lecon.exercices.order_by("ordre", "id")])


class MetaView(_Base):
    def put(self, request, pk):
        etag = request.data.get("etag")
        if not etag:
            return Response({"detail": "Champ « etag » obligatoire."}, status=400)
        donnees = {k: v for k, v in request.data.items() if k in ("titre", "acces_rubriques", "videos", "ressources")}
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return _404()
            courant = etag_meta(lecon)
            if etag != courant:
                return _conflit(courant)
            s = LeconEcritureSerializer(lecon, data=donnees, partial=True, context={"request": request})
            s.is_valid(raise_exception=True)
            _sauvegarder(lecon, request, "admin:meta", "")
            s.save()
            lecon = Lecon.objects.select_related("notion__chapitre__theme__programme").prefetch_related("prerequis_lecons", "videos", "ressources").get(pk=pk)
        return Response(construire_resume(lecon))
