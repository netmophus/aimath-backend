from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .acces_admin_views import AdminAccesAppliquerView, AdminAccesPolitiqueView, AdminAccesRubriquesView
from .contenu_admin_views import AdminJetonContenuRevoquerView, AdminJetonsContenuView, AdminJournalContenuView
from . import admin_rubriques_views as rv
from .glossaire_views import TermeGlossaireViewSet
from .lecon_views import LeconViewSet
from .programme_views import ChapitreViewSet, NotionViewSet, ProgrammeViewSet, ThemeViewSet

router = DefaultRouter()
router.register("programmes", ProgrammeViewSet, basename="admin-programmes")
router.register("themes", ThemeViewSet, basename="admin-themes")
router.register("chapitres", ChapitreViewSet, basename="admin-chapitres")
router.register("notions", NotionViewSet, basename="admin-notions")
router.register("lecons", LeconViewSet, basename="admin-lecons")
router.register("glossaire", TermeGlossaireViewSet, basename="admin-glossaire")

app_name = "programme_hierarchie_admin"

urlpatterns = [
    path("acces/rubriques/", AdminAccesRubriquesView.as_view(), name="acces-rubriques"),
    path("acces/politique/", AdminAccesPolitiqueView.as_view(), name="acces-politique"),
    path("acces/appliquer/", AdminAccesAppliquerView.as_view(), name="acces-appliquer"),
    path("jetons-contenu/", AdminJetonsContenuView.as_view(), name="jetons-contenu"),
    path("jetons-contenu/journal/", AdminJournalContenuView.as_view(), name="jetons-contenu-journal"),
    path("jetons-contenu/<int:pk>/revoquer/", AdminJetonContenuRevoquerView.as_view(), name="jetons-contenu-revoquer"),
    path("lecons/<int:pk>/resume/", rv.ResumeView.as_view(), name="lecon-resume"),
    path("lecons/<int:pk>/rubriques/<str:champ>/", rv.RubriqueView.as_view(), name="lecon-rubrique"),
    path("lecons/<int:pk>/exercices/", rv.ExercicesView.as_view(), name="lecon-exercices"),
    path("lecons/<int:pk>/exercices/ordre/", rv.OrdreExercicesView.as_view(), name="lecon-exercices-ordre"),
    path("lecons/<int:pk>/exercices/<int:eid>/", rv.ExerciceView.as_view(), name="lecon-exercice"),
    path("lecons/<int:pk>/meta/", rv.MetaView.as_view(), name="lecon-meta"),
    path("", include(router.urls)),
]
