from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .admin_cartes_views import CarteFahimtaAdminViewSet
from .admin_vendeurs_views import VendeurAdminViewSet
from .admin_nita_views import (
    AdminNitaExportView,
    AdminNitaResumeView,
    AdminNitaSoldeView,
    AdminNitaTransactionsView,
)
from .admin_views import AdminCompteViewSet, AdminStatsView

router = DefaultRouter()
router.register("comptes", AdminCompteViewSet, basename="admin-comptes")
router.register("cartes", CarteFahimtaAdminViewSet, basename="admin-cartes")
router.register("vendeurs", VendeurAdminViewSet, basename="admin-vendeurs")

app_name = "comptes_admin"

urlpatterns = [
    path("stats/", AdminStatsView.as_view(), name="stats"),
    path("nita/resume/", AdminNitaResumeView.as_view(), name="nita-resume"),
    path("nita/solde/", AdminNitaSoldeView.as_view(), name="nita-solde"),
    path("nita/transactions/", AdminNitaTransactionsView.as_view(), name="nita-transactions"),
    path("nita/export/", AdminNitaExportView.as_view(), name="nita-export"),
    path("", include(router.urls)),
]
