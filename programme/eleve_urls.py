from django.urls import path

from comptes.nita_views import AnnulerPaiementNitaView, EtatNitaView, InitierPaiementNitaView, VerifierPaiementNitaView
from comptes.views import ActiverCarteView, MesCartesEleveView, ProfilEleveView

from .eleve_views import (
    LeconEleveCorrigeView,
    LeconEleveDetailView,
    LeconEleveExerciceView,
    LeconEleveGlossaireView,
    LeconEleveResumeView,
    LeconEleveRubriqueView,
    MesLeconsView,
    MonProgrammeView,
    ProgrammeDetailEleveView,
    TermeGlossaireEleveDetailView,
    TermeGlossaireEleveListeView,
)
from .correction_views import CorrectionExerciceView
from .professeur_views import (ExplicationView, IndiceView, ReponseView, SeanceDetailView, SeancesView,
                               SolutionView, SuivanteView)
from .exercice_views import DepotExerciceView
from traitement_ia.views import RepriseView, TacheDetailView, TacheListeView

app_name = "eleve"

urlpatterns = [
    path("mon-programme/", MonProgrammeView.as_view(), name="mon-programme"),
    path("programmes/<int:id>/", ProgrammeDetailEleveView.as_view(), name="programme-detail"),
    path("lecons/<int:id>/", LeconEleveDetailView.as_view(), name="lecon-detail"),
    # Chargement progressif (voir eleve_rubriques.py) : résumé, une rubrique, un exercice, une correction.
    path("lecons/<int:id>/resume/", LeconEleveResumeView.as_view(), name="lecon-resume"),
    path("lecons/<int:id>/rubriques/<str:cle>/", LeconEleveRubriqueView.as_view(), name="lecon-rubrique"),
    path("lecons/<int:id>/glossaire/", LeconEleveGlossaireView.as_view(), name="lecon-glossaire"),
    path("lecons/<int:id>/exercices/<int:exercice>/", LeconEleveExerciceView.as_view(), name="lecon-exercice"),
    path("lecons/<int:id>/exercices/<int:exercice>/corrige/", LeconEleveCorrigeView.as_view(), name="lecon-corrige"),
    path("mes-lecons/", MesLeconsView.as_view(), name="mes-lecons"),
    # Réception + validation seule d'un exercice déposé (voir exercice_views.py).
    path("resoudre/", DepotExerciceView.as_view(), name="resoudre"),
    # Correction complète (maths, pilote) d'un énoncé confirmé : voir correction_views.py.
    path("correction/", CorrectionExerciceView.as_view(), name="correction"),
    # Professeur particulier IA (maths, pilote) : séances temporaires, voir professeur_views.py.
    path("professeur/seances/", SeancesView.as_view(), name="professeur-seances"),
    path("professeur/seances/<str:id>/", SeanceDetailView.as_view(), name="professeur-seance"),
    path("professeur/seances/<str:id>/reponse/", ReponseView.as_view(), name="professeur-reponse"),
    path("professeur/seances/<str:id>/indice/", IndiceView.as_view(), name="professeur-indice"),
    path("professeur/seances/<str:id>/explication/", ExplicationView.as_view(), name="professeur-explication"),
    path("professeur/seances/<str:id>/solution/", SolutionView.as_view(), name="professeur-solution"),
    path("professeur/seances/<str:id>/suivante/", SuivanteView.as_view(), name="professeur-suivante"),
    # Suivi d'une tâche IA longue (voir traitement_ia) : état, puis résultat.
    path("reprise/", RepriseView.as_view(), name="reprise"),
    path("taches/", TacheListeView.as_view(), name="tache-liste"),
    path("taches/<uuid:id>/", TacheDetailView.as_view(), name="tache-detail"),
    path("glossaire/", TermeGlossaireEleveListeView.as_view(), name="glossaire-liste"),
    path("glossaire/<slug:slug>/", TermeGlossaireEleveDetailView.as_view(), name="glossaire-detail"),
    # Défini dans comptes/ (porte sur le modèle User), exposé ici pour
    # rester sous le même préfixe /api/eleve/ que le reste de cet espace.
    path("profil/", ProfilEleveView.as_view(), name="profil"),
    path("activer-carte/", ActiverCarteView.as_view(), name="activer-carte"),
    path("mes-cartes/", MesCartesEleveView.as_view(), name="mes-cartes"),
    # Idem : défini dans comptes/nita_views.py (paiement NITA), exposé ici.
    path("nita/etat/", EtatNitaView.as_view(), name="nita-etat"),
    path("nita/initier/", InitierPaiementNitaView.as_view(), name="nita-initier"),
    path("nita/verifier/", VerifierPaiementNitaView.as_view(), name="nita-verifier"),
    path("nita/annuler/", AnnulerPaiementNitaView.as_view(), name="nita-annuler"),
]
