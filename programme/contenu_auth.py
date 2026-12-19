"""Authentification par jeton de service, réservée à /api/contenu/ (jamais configurée globalement)."""
from datetime import timedelta

from django.utils import timezone
from rest_framework import exceptions
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import BasePermission
from rest_framework.throttling import SimpleRateThrottle

from .models_contenu import JetonContenu, empreinte_jeton

ENTETE = "HTTP_X_CONTENU_TOKEN"


class PrincipalService:
    """Identité d'un jeton : ce n'est PAS un utilisateur (aucun rôle, aucune ligne dans la table des comptes)."""

    is_authenticated = True
    is_anonymous = False
    pk = None
    id = None

    def __init__(self, jeton: JetonContenu):
        self.jeton = jeton

    def __str__(self):
        return f"service:{self.jeton.nom}"


class JetonContenuAuthentication(BaseAuthentication):
    def authenticate(self, request):
        brut = request.META.get(ENTETE, "").strip()
        if not brut:
            return None
        jeton = JetonContenu.objects.filter(empreinte=empreinte_jeton(brut)).first()
        if jeton is None or not jeton.actif:
            raise exceptions.AuthenticationFailed("Jeton invalide, expiré ou révoqué.")
        maintenant = timezone.now()
        if jeton.dernier_usage is None or maintenant - jeton.dernier_usage > timedelta(minutes=1):
            JetonContenu.objects.filter(pk=jeton.pk).update(dernier_usage=maintenant)
        return PrincipalService(jeton), jeton

    def authenticate_header(self, request):
        return "X-Contenu-Token"


class ContenuLecture(BasePermission):
    message = "Jeton de service requis."

    def has_permission(self, request, view):
        return isinstance(request.auth, JetonContenu)


class ContenuEcriture(BasePermission):
    message = "Ce jeton est en lecture seule."

    def has_permission(self, request, view):
        return isinstance(request.auth, JetonContenu) and request.auth.niveau == JetonContenu.Niveau.ECRITURE


class ThrottleJeton(SimpleRateThrottle):
    scope = "contenu"

    def get_rate(self):
        return "600/min"

    def get_cache_key(self, request, view):
        return f"throttle_contenu_{request.auth.pk}" if isinstance(request.auth, JetonContenu) else None
