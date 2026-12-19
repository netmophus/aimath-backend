from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .acces_admin_views import AdminAccesAppliquerView, AdminAccesPolitiqueView, AdminAccesRubriquesView
from .contenu_admin_views import AdminJetonContenuRevoquerView, AdminJetonsContenuView, AdminJournalContenuView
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
    path("", include(router.urls)),
]
