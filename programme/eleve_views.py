"""
Endpoints "espace élève" — lecture seule, réservés IsEleveActif (JWT +
role==eleve + statut==actif).

Règle de sécurité absolue de tout ce fichier : la classe (niveau + série) de
l'élève vient TOUJOURS de request.user, jamais d'un paramètre client. Chaque
vue qui prend un id restreint son queryset à CE périmètre AVANT de chercher
l'objet — un id d'une autre classe, ou une leçon non publiée, tombe donc dans
le 404 générique de get_object(), sans jamais confirmer qu'il existe ailleurs
(pas de distinction 403 "existe mais interdit" / 404 "n'existe pas").

GET /api/eleve/mon-programme/     → programmes de SA classe (liste plate)
GET /api/eleve/programmes/{id}/   → arbre d'UN de ses programmes, filtré
GET /api/eleve/lecons/{id}/       → contenu complet d'UNE leçon publiée de SA classe (téléchargement hors-ligne)
GET /api/eleve/lecons/{id}/resume/            → identité, menu, droits, objectifs, catalogue des exercices (ouverture de la page)
GET /api/eleve/lecons/{id}/rubriques/{cle}/   → le texte d'UNE rubrique (chargement progressif)
GET /api/eleve/lecons/{id}/exercices/{ex}/    → l'énoncé d'UN exercice ; .../corrige/ → sa correction (droit vérifié ici)
GET /api/eleve/mes-lecons/        → (optionnel) liste plate des leçons publiées de SA classe
GET /api/eleve/glossaire/{slug}/  → un terme du glossaire (public pour tout élève actif)
GET /api/eleve/glossaire/?slugs=  → plusieurs termes en un appel (?slugs=a,b,c)

Le glossaire fait exception à la règle de cloisonnement par classe ci-dessus
pour son CONTENU (définition/exemple, voir TermeGlossaireEleveSerializer) —
seul le lien vers une leçon reste soumis à cette règle.
"""

import logging
import time

from django.db.models import Count, Q
from django.http import Http404
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from comptes.permissions import IsEleveActif

from .eleve_serializers import (
    LeconEleveSerializer,
    LeconListeEleveSerializer,
    ProgrammeDetailEleveSerializer,
    ProgrammeEleveSerializer,
    TermeGlossaireEleveSerializer,
)
from . import eleve_rubriques as rub
from .models import Lecon, Programme, TermeGlossaire

journal = logging.getLogger("fahimta.eleve")
SEUIL_LENT_SECONDES = 1.5

_LECON_LIEE_SELECT_RELATED = (
    "lecon_liee",
    "lecon_liee__notion",
    "lecon_liee__notion__chapitre",
    "lecon_liee__notion__chapitre__theme",
    "lecon_liee__notion__chapitre__theme__programme",
)


def _programmes_de_la_classe(user):
    """Programme(s) dont niveau+série correspondent EXACTEMENT à ceux de
    l'utilisateur — `serie_id=None` matche bien "sans série" (premier cycle)."""
    return Programme.objects.filter(niveau_id=user.niveau_id, serie_id=user.serie_id)


class MonProgrammeView(ListAPIView):
    """GET /api/eleve/mon-programme/ — pas de pagination : la liste des
    matières d'une classe est toujours courte, une page suffit."""

    permission_classes = [IsEleveActif]
    serializer_class = ProgrammeEleveSerializer
    pagination_class = None

    def get_queryset(self):
        return (
            _programmes_de_la_classe(self.request.user)
            .select_related("matiere", "niveau", "serie")
            .annotate(
                nb_lecons_publiees=Count(
                    "themes__chapitres__notions__lecon",
                    filter=Q(themes__chapitres__notions__lecon__statut=Lecon.Statut.PUBLIE),
                    distinct=True,
                )
            )
            .order_by("matiere__nom")
        )


class ProgrammeDetailEleveView(RetrieveAPIView):
    """GET /api/eleve/programmes/{id}/ — arbre complet, notions marquées
    a_lecon_publiee. Le queryset restreint à la classe de l'élève fait toute
    la sécurité : un id hors classe n'y figure simplement pas → 404."""

    permission_classes = [IsEleveActif]
    serializer_class = ProgrammeDetailEleveSerializer
    lookup_url_kwarg = "id"

    def get_queryset(self):
        return (
            _programmes_de_la_classe(self.request.user)
            .select_related("matiere", "niveau", "serie")
            .prefetch_related("themes__chapitres__notions__lecon")
        )


class LeconEleveDetailView(RetrieveAPIView):
    """GET /api/eleve/lecons/{id}/ — contenu complet, uniquement si la leçon
    est publiée ET rattachée à la classe de l'élève (les deux conditions sont
    dans le queryset : ni une leçon d'une autre classe, ni un brouillon de SA
    classe, ne peuvent jamais y apparaître)."""

    permission_classes = [IsEleveActif]
    serializer_class = LeconEleveSerializer
    lookup_url_kwarg = "id"

    def get_queryset(self):
        user = self.request.user
        return (
            Lecon.objects.filter(
                statut=Lecon.Statut.PUBLIE,
                notion__chapitre__theme__programme__niveau_id=user.niveau_id,
                notion__chapitre__theme__programme__serie_id=user.serie_id,
            )
            .select_related(
                "notion",
                "notion__chapitre",
                "notion__chapitre__theme",
                "notion__chapitre__theme__programme",
                "notion__chapitre__theme__programme__matiere",
                "notion__chapitre__theme__programme__niveau",
                "notion__chapitre__theme__programme__serie",
            )
            .prefetch_related("exercices", "videos", "ressources")
        )


class MesLeconsView(ListAPIView):
    """GET /api/eleve/mes-lecons/?matiere=&search= — liste plate des leçons
    publiées de SA classe (recherche par titre, filtre par matière)."""

    permission_classes = [IsEleveActif]
    serializer_class = LeconListeEleveSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = (
            Lecon.objects.filter(
                statut=Lecon.Statut.PUBLIE,
                notion__chapitre__theme__programme__niveau_id=user.niveau_id,
                notion__chapitre__theme__programme__serie_id=user.serie_id,
            )
            .select_related(
                "notion",
                "notion__chapitre",
                "notion__chapitre__theme",
                "notion__chapitre__theme__programme",
                "notion__chapitre__theme__programme__niveau",
                "notion__chapitre__theme__programme__serie",
            )
            .order_by("titre")
        )

        matiere_id = self.request.query_params.get("matiere")
        if matiere_id:
            queryset = queryset.filter(notion__chapitre__theme__programme__matiere_id=matiere_id)

        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(titre__icontains=search)

        return queryset


class TermeGlossaireEleveDetailView(RetrieveAPIView):
    """GET /api/eleve/glossaire/{slug}/ — 404 générique si le slug n'existe
    pas (le front doit alors rendre [[slug]] comme du texte normal, non
    cliquable, plutôt que de planter)."""

    permission_classes = [IsEleveActif]
    serializer_class = TermeGlossaireEleveSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"
    queryset = TermeGlossaire.objects.select_related(*_LECON_LIEE_SELECT_RELATED)


class TermeGlossaireEleveListeView(ListAPIView):
    """GET /api/eleve/glossaire/?slugs=slug1,slug2,... — plusieurs termes en
    un appel, pour éviter une requête par [[...]] rencontré dans un cours.
    Pas de pagination : c'est un lot ciblé, pas une liste à parcourir.
    Les slugs inconnus sont simplement absents du résultat (pas d'erreur)."""

    permission_classes = [IsEleveActif]
    serializer_class = TermeGlossaireEleveSerializer
    pagination_class = None

    def get_queryset(self):
        slugs_bruts = self.request.query_params.get("slugs", "")
        slugs = [s.strip() for s in slugs_bruts.split(",") if s.strip()]
        if not slugs:
            return TermeGlossaire.objects.none()
        return TermeGlossaire.objects.filter(slug__in=slugs).select_related(*_LECON_LIEE_SELECT_RELATED)


# --- Chargement progressif : une requête légère par action de l'élève (voir eleve_rubriques.py) ---

class LeconEleveProgressiveBase(APIView):
    """Même périmètre que LeconEleveDetailView : leçon PUBLIÉE de SA classe, sinon 404 générique."""

    permission_classes = [IsEleveActif]
    nom_action = ""

    def lecon(self, id_):
        user = self.request.user
        try:
            return (
                Lecon.objects.filter(
                    statut=Lecon.Statut.PUBLIE,
                    notion__chapitre__theme__programme__niveau_id=user.niveau_id,
                    notion__chapitre__theme__programme__serie_id=user.serie_id,
                )
                .select_related(
                    "notion", "notion__chapitre", "notion__chapitre__theme", "notion__chapitre__theme__programme",
                    "notion__chapitre__theme__programme__matiere", "notion__chapitre__theme__programme__niveau",
                    "notion__chapitre__theme__programme__serie",
                )
                .prefetch_related("exercices", "videos", "ressources")
                .get(pk=id_)
            )
        except Lecon.DoesNotExist:
            raise Http404

    def repondre(self, debut: float, charge: dict, status: int = 200, **extra_journal) -> Response:
        duree = time.monotonic() - debut
        niveau = logging.WARNING if duree > SEUIL_LENT_SECONDES else logging.INFO
        journal.log(niveau, "%s lecon=%s duree=%.3fs statut=%s %s", self.nom_action, self.kwargs.get("id"), duree, status,
                    " ".join(f"{k}={v}" for k, v in extra_journal.items()))
        reponse = Response(charge, status=status)
        reponse["Cache-Control"] = "private, no-store"  # jamais de cache HTTP partagé : contenu soumis aux droits
        return reponse


class LeconEleveResumeView(LeconEleveProgressiveBase):
    """GET /api/eleve/lecons/{id}/resume/"""

    nom_action = "lecon.resume"

    def get(self, request, id):
        debut = time.monotonic()
        lecon = self.lecon(id)
        from .eleve_serializers import LeconEleveSerializer

        notion = LeconEleveSerializer().get_notion(lecon)
        charge = rub.resume_lecon(lecon, request.user, notion)
        return self.repondre(debut, charge, nb_exercices=len(charge["exercices"]))


class LeconEleveRubriqueView(LeconEleveProgressiveBase):
    """GET /api/eleve/lecons/{id}/rubriques/{cle}/ — texte d'UNE rubrique, déjà vidé si elle est verrouillée."""

    nom_action = "lecon.rubrique"

    def get(self, request, id, cle):
        debut = time.monotonic()
        if cle not in rub.RUBRIQUES:
            raise Http404
        lecon = self.lecon(id)
        _droits, ok = rub.droits_de(lecon, request.user)
        texte, verrouille = rub.texte_rubrique(lecon, cle, ok)
        charge = {"cle": cle, "contenu": texte, "verrouille": verrouille}
        if cle == "examen":
            charge["sujet_corrige_verrouille"] = not ok["sujet_corrige"]
        return self.repondre(debut, charge, rubrique=cle, caracteres=len(texte))


class LeconEleveGlossaireView(LeconEleveProgressiveBase):
    """GET /api/eleve/lecons/{id}/glossaire/ — catalogue compact des termes de la leçon (gratuit)."""

    nom_action = "lecon.glossaire"

    def get(self, request, id):
        debut = time.monotonic()
        lecon = self.lecon(id)
        termes = rub.catalogue_glossaire(lecon, request.user)
        return self.repondre(debut, {"termes": termes}, termes=len(termes))


class LeconEleveExerciceView(LeconEleveProgressiveBase):
    """GET /api/eleve/lecons/{id}/exercices/{exercice}/ — énoncé d'un exercice (vide s'il est verrouillé)."""

    nom_action = "lecon.exercice"

    def get(self, request, id, exercice):
        debut = time.monotonic()
        lecon = self.lecon(id)
        e = rub.exercice_de(lecon, exercice)
        if e is None:
            raise Http404
        charge = rub.enonce_exercice(lecon, e, request.user)
        return self.repondre(debut, charge, exercice=exercice, caracteres=len(charge["enonce"]))


class LeconEleveCorrigeView(LeconEleveProgressiveBase):
    """GET /api/eleve/lecons/{id}/exercices/{exercice}/corrige/ — 403 sans le droit : le texte n'est jamais envoyé."""

    nom_action = "lecon.corrige"

    def get(self, request, id, exercice):
        debut = time.monotonic()
        lecon = self.lecon(id)
        e = rub.exercice_de(lecon, exercice)
        if e is None:
            raise Http404
        charge, verrouille = rub.corrige_exercice(lecon, e, request.user)
        if verrouille:
            return self.repondre(debut, {"detail": "Cette correction est réservée aux abonnés.", "corrige_verrouille": True},
                                 status=403, exercice=exercice)
        return self.repondre(debut, charge, exercice=exercice, caracteres=len(charge["corrige"]))
