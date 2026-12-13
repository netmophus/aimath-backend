"""Sonde de disponibilité (Coolify / supervision) : vérifie que Django répond ET que PostgreSQL est joignable.

Publique, sans authentification, sans aucune donnée : seulement « ok » ou « indisponible ».
Ne révèle ni l'erreur, ni l'hôte, ni la version (le détail va dans les journaux, niveau WARNING).
"""
import logging

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

logger = logging.getLogger(__name__)


@never_cache
@require_safe
def sante(request):
    try:
        with connection.cursor() as curseur:
            curseur.execute("SELECT 1")
            curseur.fetchone()
    except Exception:  # toute panne de base => indisponible
        logger.warning("Sonde de santé : base de données injoignable.", exc_info=True)
        return JsonResponse({"statut": "indisponible"}, status=503)
    return JsonResponse({"statut": "ok"})
