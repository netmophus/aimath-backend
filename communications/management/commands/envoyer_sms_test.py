"""Envoi d'UN SEUL SMS de test vers UN numéro explicitement autorisé. Ne touche à aucune file d'attente.

  python manage.py envoyer_sms_test --numero 22790000000                       essai à blanc : rien n'est envoyé
  python manage.py envoyer_sms_test --numero 22790000000 --envoi-reel \
        --confirmer ENVOYER-90000000                                            envoi réel (une seule requête)

Garde-fous, tous obligatoires pour un envoi réel :
- SMS_TEST_NUMERO_AUTORISE (variable d'environnement) égal au numéro demandé : un numéro d'un autre élève est refusé.
- --envoi-reel ET --confirmer ENVOYER-<8 derniers chiffres du numéro>.
- SMS_MOCK faux : sinon la commande refuse (aucun SMS ne partirait réellement, le test serait trompeur).
- Texte fixe, non modifiable : aucun contenu libre.
Une seule requête, jamais de relance : sur un délai dépassé le résultat est « incertain » et le SMS est peut-être parti.
Le numéro est masqué dans la sortie ; identifiants et mot de passe ne sont jamais affichés.
"""
import json

import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from comptes.sms import TIMEOUT_SECONDES, _DLR_URL, normaliser_telephone_sms

TEXTE = "FAHIMTA : test technique d'envoi SMS. Aucune action requise."


def _masque(numero: str) -> str:
    return f"+227****{numero[-2:]}"


def _epurer(texte: str) -> str:
    for secret in (settings.LAM_ACCOUNTID, settings.LAM_PASSWORD):
        if secret:
            texte = texte.replace(secret, "***")
    return texte[:300]


class Command(BaseCommand):
    help = "Envoie un unique SMS de test vers un numéro autorisé (aucune file d'attente)."

    def add_arguments(self, parser):
        parser.add_argument("--numero", required=True, help="Un seul numéro (8 chiffres, ou 227XXXXXXXX).")
        parser.add_argument("--envoi-reel", action="store_true", help="Sans cette option : essai à blanc.")
        parser.add_argument("--confirmer", default="", help="ENVOYER-<8 derniers chiffres du numéro>.")

    def handle(self, *args, **options):
        brut = options["numero"]
        if any(c in brut for c in ",; "):
            raise CommandError("Un seul numéro est accepté.")
        numero = normaliser_telephone_sms(brut)
        if not (numero.startswith("227") and len(numero) == 11 and numero.isdigit()):
            raise CommandError("Numéro invalide : 8 chiffres (ou 227 suivi de 8 chiffres) attendus.")
        autorise = normaliser_telephone_sms(getattr(settings, "SMS_TEST_NUMERO_AUTORISE", "") or "")
        config = all([settings.LAM_SMS_URL, settings.LAM_ACCOUNTID, settings.LAM_PASSWORD, settings.LAM_DEFAULT_SENDER])
        self.stdout.write(f"Destinataire : {_masque(numero)} | autorisé : {'oui' if numero_autorise(numero, autorise) else 'non'} | "
                          f"SMS_MOCK : {'1' if settings.SMS_MOCK else '0'} | configuration LAM complète : {'oui' if config else 'non'}")

        if not options["envoi_reel"]:
            self.stdout.write("Essai à blanc : aucun SMS envoyé.")
            return
        if not numero_autorise(numero, autorise):
            raise CommandError("Numéro non autorisé : SMS_TEST_NUMERO_AUTORISE doit valoir exactement ce numéro.")
        if options["confirmer"] != f"ENVOYER-{numero[-8:]}":
            raise CommandError("Confirmation absente ou incorrecte : --confirmer ENVOYER-<8 derniers chiffres>.")
        if settings.SMS_MOCK:
            raise CommandError("SMS_MOCK est actif : aucun SMS réel ne partirait. Envoi refusé.")
        if not config:
            raise CommandError("Configuration LAM incomplète. Envoi refusé.")

        payload = {
            "accountid": settings.LAM_ACCOUNTID, "password": settings.LAM_PASSWORD,
            "sender": settings.LAM_DEFAULT_SENDER, "text": TEXTE, "from": settings.LAM_DEFAULT_SENDER,
            "content": TEXTE, "to": numero, "dlr": "yes", "dlr-level": 3, "dlr-method": "GET", "dlr-url": _DLR_URL,
        }
        try:   # UNE seule requête, aucune relance
            rep = requests.post(settings.LAM_SMS_URL, json=payload, auth=(settings.LAM_ACCOUNTID, settings.LAM_PASSWORD),
                                headers={"Content-Type": "application/json"}, timeout=TIMEOUT_SECONDES)
        except (requests.ConnectTimeout, requests.ConnectionError):
            raise CommandError("Résultat : non_envoye (LAM injoignable). Rien n'est parti ; aucune relance automatique.")
        except requests.RequestException:
            raise CommandError("Résultat : INCERTAIN (pas de réponse exploitable). Le SMS est peut-être parti : "
                               "ne PAS renvoyer sans vérifier sur le téléphone.")
        corps = _epurer(rep.text or "")
        reference = ""
        try:
            data = rep.json()
            if isinstance(data, dict):
                reference = str(next((data[k] for k in ("messageid", "messageId", "message_id", "id", "reference") if k in data), ""))
        except (ValueError, json.JSONDecodeError):
            pass
        etat = "accepte" if rep.ok else "refuse"
        self.stdout.write(f"Résultat : {etat} | HTTP {rep.status_code} | référence fournisseur : {_epurer(reference) or 'non fournie'}")
        self.stdout.write(f"Réponse LAM (épurée) : {corps}")
        self.stdout.write("« accepte » = pris en charge par LAM, pas une confirmation de livraison : vérifier sur le téléphone.")
        if not rep.ok:
            raise CommandError("SMS refusé par LAM.")


def numero_autorise(numero: str, autorise: str) -> bool:
    return bool(autorise) and numero == autorise
