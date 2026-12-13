"""Verrou d'accès de la RECETTE : le backend contient une copie des données réelles et ne doit répondre
qu'au frontend de recette.

Actif UNIQUEMENT si RECETTE_CLE_ACCES est définie (absente sur Heroku : aucun effet en production).
Toute requête doit alors porter l'en-tête X-Fahimta-Acces égal à cette clé (comparaison à temps constant),
sauf la sonde /api/sante/. Le relais Next.js (app/api/[...chemin]) l'ajoute à partir de BACKEND_ACCESS_KEY ;
un navigateur ou un robot qui appelle directement le domaine de l'API reçoit 403.
"""
import hmac

from django.conf import settings
from django.http import JsonResponse

ENTETE = "HTTP_X_FAHIMTA_ACCES"
CHEMINS_LIBRES = ("/api/sante/",)


class AccesRecetteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        cle = getattr(settings, "RECETTE_CLE_ACCES", "")
        if cle and request.path not in CHEMINS_LIBRES:
            fournie = request.META.get(ENTETE, "")
            if not hmac.compare_digest(fournie.encode(), cle.encode()):
                return JsonResponse({"detail": "Accès restreint."}, status=403)
        return self.get_response(request)
