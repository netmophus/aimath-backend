"""Rapprochement NITA : revérifie auprès de NITA les paiements encore EN ATTENTE
(créés, non expirés, avec référence) — filet de sécurité si le callback n'arrive pas.

À planifier toutes les 5 à 15 minutes (tâche planifiée Coolify). Ne touche que
les paiements en attente ; passe par verifier_paiement (même chemin que le
callback : vérification checkAchatStatus, crédit unique, SMS unique). Sans
interrogation toutes les 10 secondes : une requête par paiement en attente et
par passage, espacées d'une seconde."""
import time
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from comptes.models import PaiementNita
from comptes.nita import NitaError, nita_actif
from comptes.nita_views import verifier_paiement


class Command(BaseCommand):
    help = "Revérifie les paiements NITA en attente (rapprochement périodique)."

    def handle(self, *args, **options):
        if not nita_actif():
            self.stdout.write("NITA désactivé : rien à faire.")
            return
        limite = timezone.now() - timedelta(hours=settings.NITA_REFERENCE_TTL_HEURES)
        ids = list(
            PaiementNita.objects.filter(statut=PaiementNita.Statut.EN_ATTENTE, date_creation__gte=limite)
            .exclude(reference_nita__isnull=True).exclude(reference_nita="")
            .order_by("date_creation").values_list("pk", flat=True)
        )
        credites = erreurs = 0
        for pk in ids:
            try:
                if verifier_paiement(pk, forcer=True)["credite"]:
                    credites += 1
            except NitaError:
                erreurs += 1
            except Exception as exc:  # un paiement en défaut ne bloque pas les autres
                erreurs += 1
                self.stderr.write(f"paiement {pk} : {type(exc).__name__}")
            time.sleep(1)
        self.stdout.write(f"Rapprochement : {len(ids)} en attente, {credites} crédité(s), {erreurs} erreur(s).")
