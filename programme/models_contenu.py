"""
Accès de service « contenus pédagogiques » : jetons révocables, historique des versions d'une leçon, journal.

Le jeton n'est JAMAIS stocké en clair (empreinte SHA-256 seulement) et n'ouvre que /api/contenu/ : il n'est reconnu
par aucune autre route (voir contenu_auth.py), donc aucun accès aux comptes, paiements, abonnements, cartes ni réglages.
"""
import hashlib
import secrets

from django.conf import settings
from django.db import models
from django.utils import timezone


def empreinte_jeton(jeton: str) -> str:
    return hashlib.sha256(jeton.encode("utf-8")).hexdigest()


class JetonContenu(models.Model):
    class Niveau(models.TextChoices):
        LECTURE = "lecture", "Lecture pédagogique"
        ECRITURE = "ecriture", "Lecture et modification pédagogique"

    nom = models.CharField(max_length=80, help_text="Libellé libre (ex. « poste de Moussa — rédaction »).")
    niveau = models.CharField(max_length=10, choices=Niveau.choices)
    prefixe = models.CharField(max_length=12, editable=False, help_text="Début du jeton, pour le reconnaître sans le révéler.")
    empreinte = models.CharField(max_length=64, unique=True, editable=False)
    cree_le = models.DateTimeField(auto_now_add=True)
    cree_par = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    dernier_usage = models.DateTimeField(null=True, blank=True)
    expire_le = models.DateTimeField(null=True, blank=True)
    revoque_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.nom} ({self.niveau}, {self.prefixe}…)"

    @property
    def actif(self) -> bool:
        return self.revoque_le is None and (self.expire_le is None or self.expire_le > timezone.now())

    @classmethod
    def generer(cls, nom: str, niveau: str, cree_par=None, expire_le=None):
        """Crée un jeton et renvoie (objet, jeton en clair). Le clair n'existe nulle part ailleurs."""
        clair = "fct_" + secrets.token_urlsafe(36)
        obj = cls.objects.create(
            nom=nom, niveau=niveau, prefixe=clair[:8], empreinte=empreinte_jeton(clair), cree_par=cree_par, expire_le=expire_le,
        )
        return obj, clair


class VersionLecon(models.Model):
    """Copie complète du contenu d'une leçon, prise AVANT chaque modification faite par un jeton."""

    lecon = models.ForeignKey("programme.Lecon", on_delete=models.CASCADE, related_name="versions")
    cree_le = models.DateTimeField(auto_now_add=True)
    jeton = models.ForeignKey(JetonContenu, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    jeton_nom = models.CharField(max_length=80, blank=True)
    operation = models.CharField(max_length=40)
    motif = models.CharField(max_length=300, blank=True)
    etag = models.CharField(max_length=64)
    contenu = models.JSONField()

    class Meta:
        ordering = ["-id"]


class JournalContenu(models.Model):
    jeton = models.ForeignKey(JetonContenu, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    jeton_nom = models.CharField(max_length=80, blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)
    methode = models.CharField(max_length=8)
    chemin = models.CharField(max_length=200)
    action = models.CharField(max_length=60, blank=True)
    cible = models.CharField(max_length=60, blank=True)
    statut_http = models.PositiveSmallIntegerField(default=0)
    ip = models.CharField(max_length=45, blank=True)
    detail = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-id"]
