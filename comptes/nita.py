"""
Client NITA (paiement mobile par référence) — auth, création d'achat,
vérification de statut. Regroupé ici (comme comptes/cartes.py pour les
cartes Fahimta) pour être réutilisé identiquement par comptes/nita_views.py
(initier/callback/vérifier), jamais dupliqué.

RÈGLES DE SÉCURITÉ appliquées ici (voir aussi nita_views.py) :
- AUCUNE clé en dur, aucun fallback "|| valeur" : les 4 réglages NITA_* sont
  lus depuis l'environnement (config/settings.py, python-decouple), avec un
  défaut vide (jamais une vraie valeur) — un appel réel sans configuration
  échoue proprement via NitaError, jamais silencieusement avec une clé
  secrète codée en dur (c'était LA faille du projet dont on s'inspire ici).
- Normalisation du téléphone CENTRALISÉE dans une seule fonction
  (normaliser_telephone_nita) — contrairement à l'intégration source qui en
  avait trois éparpillées avec des règles légèrement différentes.
- Mode simulé (NITA_MOCK=1, jamais à activer en production) : aucun appel
  réseau réel n'est fait. Voir la section "MODE SIMULÉ" plus bas pour le
  détail du mécanisme.

JOURNALISATION (ajoutée suite à un 502 muet en prod, aucune trace dans les
logs Heroku) : chaque appel réseau logge l'URL exacte appelée, le statut
HTTP et le corps de réponse NITA en cas d'échec (ERROR/WARNING) — INDISPENSABLE
pour diagnostiquer une intégration tierce dont le comportement réel diffère
parfois de sa documentation. JAMAIS le mot de passe ni la clé API en clair :
seul un booléen "renseigné/manquant" est loggé pour ces deux-là, jamais la
valeur (voir _diagnostiquer_config ci-dessous). Le nom d'utilisateur NITA
(NITA_USERNAME) n'est, lui, pas un secret à proprement parler (un
identifiant de compte, pas un mot de passe) mais n'est pas non plus loggé
par prudence, par défense en profondeur.
"""

import json
import logging
import random
import re
import uuid

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class NitaError(Exception):
    """Toute erreur d'appel à l'API NITA (config manquante, timeout, HTTP
    en erreur, réponse inattendue) — un seul type d'exception, à charge de
    l'appelant (comptes/nita_views.py) de choisir le message/status HTTP
    renvoyé à l'élève ou à NITA. Le DÉTAIL diagnostique est déjà dans les
    logs au moment où cette exception est levée (voir les logger.error()
    juste avant chaque `raise` dans ce module) — le message de l'exception
    elle-même reste court, c'est le log qui porte le détail complet."""


# ============================================================
#  Normalisation du téléphone — UNE seule fonction, tous les formats
#  d'entrée possibles (saisie élève / User.telephone) vers le format que
#  NITA attend en paramètre `phoneClient` : "00227XXXXXXXX".
# ============================================================

def normaliser_telephone_nita(telephone: str) -> str:
    """"+22790000000" / "22790000000" / "090000000" / "90000000" →
    "0022790000000". Ne lève jamais : une entrée qui ne correspond à aucun
    format connu est renvoyée "aplatie" (chiffres seuls, préfixée 00 si
    besoin) — l'appelant (l'achat NITA lui-même) échouera alors côté NITA
    avec un message clair, plutôt qu'une exception ici sur un cas limite."""
    chiffres = re.sub(r"\D", "", telephone or "")

    # Retire un 0 initial de type "090000000" (8 chiffres locaux précédés
    # d'un 0) avant d'appliquer l'indicatif — un 09XXXXXXX ne doit jamais
    # devenir 0022709XXXXXXX.
    if re.fullmatch(r"0\d{8}", chiffres):
        chiffres = chiffres[1:]

    if chiffres.startswith("00227") and len(chiffres) == 13:
        return chiffres
    if chiffres.startswith("227") and len(chiffres) == 11:
        return "00" + chiffres
    if re.fullmatch(r"\d{8}", chiffres):
        return "00227" + chiffres

    # Format non reconnu : "00" + tel quel, plutôt que planter — NITA
    # rejettera proprement un numéro mal formé.
    return "00" + chiffres if not chiffres.startswith("00") else chiffres


# ============================================================
#  Catalogue de plans — structure explicite (PAS de seuil magique du type
#  "montant >= 15000 => annuel"), facile à étendre (trimestriel, annuel…)
#  sans toucher à la logique des vues.
# ============================================================

PLANS_NITA: dict[str, dict] = {
    "mensuel": {"label": "Mensuel", "montant": 2000, "duree_jours": 30},
}


def generer_request_id() -> str:
    """"FAH-<hex unique>" — un UUID4 rend une collision non-nulle mais
    astronomiquement improbable (contrairement aux codes de carte Fahimta,
    tirés d'un petit alphabet, aucune boucle de re-génération n'est
    nécessaire ici)."""
    return f"FAH-{uuid.uuid4().hex.upper()}"


# ============================================================
#  Client HTTP NITA — chaque fonction bascule sur une réponse SIMULÉE si
#  settings.NITA_MOCK est vrai, sans jamais toucher au réseau dans ce cas.
# ============================================================

def _coordonnees_uniques() -> dict:
    """Champs de géolocalisation (optionnels dans le SDK NITA) rendus UNIQUES à
    chaque appel. Constat réel (19/12/2026) : checkAchatStatus renvoie
    {"status":"error","code":500,"message":"une requête aux mêmes informations
    est en cours de traitement…"} pour toute requête au corps IDENTIQUE à une
    précédente — y compris des minutes après, y compris pour annulerAchat suivi
    d'un contrôle. Un corps légèrement différent est accepté. Sans cela, une
    vérification après paiement pouvait rester bloquée indéfiniment. Les valeurs
    restent autour de Niamey ; ce n'est qu'un décalage de quelques mètres."""
    return {
        "latTransaction": f"{13.5116 + random.uniform(-0.002, 0.002):.6f}",
        "longTransaction": f"{2.1254 + random.uniform(-0.002, 0.002):.6f}",
    }


def _config_requise() -> tuple[str, str, str, str]:
    """Lève NitaError si un seul des 4 réglages NITA_* manque — jamais de
    valeur par défaut secrète, l'appel échoue proprement à la place. Logge
    PRÉCISÉMENT quelle(s) variable(s) manque(nt) (juste le NOM, jamais la
    valeur) — sans ça, un 502 "Configuration NITA manquante" en prod ne dit
    pas LAQUELLE des 4 variables Heroku n'a en fait jamais été configurée."""
    base_url = settings.NITA_BASE_URL
    api_key = settings.NITA_API_KEY
    username = settings.NITA_USERNAME
    password = settings.NITA_PASSWORD

    manquantes = [
        nom
        for nom, valeur in [
            ("NITA_BASE_URL", base_url),
            ("NITA_API_KEY", api_key),
            ("NITA_USERNAME", username),
            ("NITA_PASSWORD", password),
        ]
        if not valeur
    ]
    if manquantes:
        logger.error(
            "Configuration NITA incomplète — variable(s) manquante(s) : %s. "
            "Vérifie les config vars Heroku (heroku config) pour cette app.",
            ", ".join(manquantes),
        )
        raise NitaError(
            "Configuration NITA manquante (NITA_BASE_URL / NITA_API_KEY / "
            "NITA_USERNAME / NITA_PASSWORD) — voir .env.example."
        )
    return base_url.rstrip("/"), api_key, username, password


def _lire_json_ou_texte(reponse: requests.Response, contexte: str) -> dict:
    """`.json()` protégée : si NITA renvoie un corps non-JSON (page d'erreur
    HTML, texte brut d'un proxy/passerelle en amont…), `.json()` lève une
    exception qui n'était PAS rattrapée avant cet ajout — elle remontait
    alors telle quelle, non gérée, jusqu'à devenir un 502 opaque sans
    aucune trace exploitable. Ici : le corps brut (tronqué) est loggé et une
    NitaError normale est levée à la place, comme toute autre erreur NITA."""
    if not reponse.content:
        return {}
    try:
        return reponse.json()
    except ValueError:
        logger.error(
            "%s : réponse NITA non-JSON (HTTP %s) — corps brut (tronqué) : %r",
            contexte, reponse.status_code, reponse.text[:500],
        )
        raise NitaError(f"{contexte} : réponse NITA illisible (pas du JSON).")


def nita_auth() -> str:
    """POST {NITA_BASE_URL}/api/authenticate → JWT. Le nom du champ porteur
    du jeton varie selon la doc/les retours observés (token / access_token
    / jwt / data.token) — on teste les variantes plutôt que d'en figer une."""
    if settings.NITA_MOCK:
        return "MOCK-JWT-TOKEN"

    base_url, api_key, username, password = _config_requise()
    url = f"{base_url}/api/authenticate"
    logger.info("NITA auth → POST %s (X-NT-API-KEY: %s, username: %s)",
                url, "renseignée" if api_key else "MANQUANTE", "renseigné" if username else "MANQUANT")

    try:
        reponse = requests.post(
            url,
            json={"username": username, "password": password},
            headers={"X-NT-API-KEY": api_key, "Accept": "application/json"},
            timeout=settings.NITA_TIMEOUT_SECONDES,
        )
    except requests.RequestException as exc:
        logger.exception("NITA auth → %s injoignable", url)
        raise NitaError(f"NITA injoignable (authentification) : {exc}") from exc

    if not reponse.ok:
        logger.error(
            "NITA auth ← HTTP %s pour %s — corps (tronqué) : %r",
            reponse.status_code, url, reponse.text[:500],
        )
        raise NitaError(f"Authentification NITA refusée (HTTP {reponse.status_code}).")

    donnees = _lire_json_ou_texte(reponse, "NITA auth")
    jeton = (
        donnees.get("token")
        or donnees.get("access_token")
        or donnees.get("jwt")
        or (donnees.get("data") or {}).get("token")
    )
    if not jeton:
        logger.error(
            "NITA auth ← HTTP %s OK mais aucun jeton trouvé dans la réponse — corps : %r",
            reponse.status_code, donnees,
        )
        raise NitaError("Authentification NITA : jeton introuvable dans la réponse.")

    logger.info("NITA auth ← OK (HTTP %s)", reponse.status_code)
    return jeton


class ReferenceAchat(str):
    """Référence d'achat (str) portant, en plus, le compte bénéficiaire renvoyé
    par saveAchatEnLigne (attribut `beneficiaire`, texte masqué)."""

    beneficiaire = ""


def _beneficiaire(echo: dict) -> str:
    compte = str(echo.get("comptePartenaire") or echo.get("ComptePartenaire") or "")
    if re.fullmatch(r"[\d\s+-]{6,}", compte):  # numéro de compte : on ne garde que la fin
        compte = "…" + re.sub(r"\D", "", compte)[-4:]
    nom = " ".join(str(echo.get(k) or "") for k in ("prenomPartenaire", "nomPartenaire")).strip()
    return " — ".join(x for x in (nom, f"compte {compte}" if compte else "") if x)[:200]


def nita_creer_achat(
    *, request_id: str, montant: int, motif: str, telephone_nita: str, url_callback: str
) -> str:
    """POST .../achatEnLigne/saveAchatEnLigne → référence d'achat NITA
    (à communiquer à l'élève). `telephone_nita` DOIT déjà être au format
    NITA (voir normaliser_telephone_nita) — cette fonction ne renormalise
    rien, pour garder une seule source de vérité sur le format."""
    if settings.NITA_MOCK:
        return f"MOCK-REF-{request_id}"

    base_url, api_key, _, _ = _config_requise()
    jeton = nita_auth()

    payload = {
        "descriptionAchat": [motif],
        "montantTransaction": montant,
        "motifTransaction": motif,
        "requestId": request_id,
        "adresseIp": "102.45.67.89",
        "phoneClient": telephone_nita,
        "urlCallback": url_callback,
    }
    url = f"{base_url}/api/nitaServices/achatEnLigne/saveAchatEnLigne"
    # Rien de secret dans le payload lui-même (la clé/le jeton sont dans les
    # en-têtes, jamais loggés ici) — sûr à logger tel quel pour diagnostic.
    logger.info("NITA créer achat → POST %s payload=%s", url, _masquer(repr(payload)))

    try:
        reponse = requests.post(
            url,
            json=payload,
            headers={
                "X-NT-API-KEY": api_key,
                "Authorization": f"Bearer {jeton}",
                "Accept": "application/json",
            },
            timeout=settings.NITA_TIMEOUT_SECONDES,
        )
    except requests.RequestException as exc:
        logger.exception("NITA créer achat → %s injoignable", url)
        raise NitaError(f"NITA injoignable (création d'achat) : {exc}") from exc

    donnees = _lire_json_ou_texte(reponse, "NITA créer achat")

    if not reponse.ok or int(donnees.get("code", 0) or 0) != 200:
        logger.error(
            "NITA créer achat ← HTTP %s pour %s — corps : %r",
            reponse.status_code, url, donnees,
        )
        message = donnees.get("message") or f"HTTP {reponse.status_code}"
        raise NitaError(f"Création d'achat NITA refusée : {message}")

    reference = (
        donnees.get("referenceAchat")
        or donnees.get("codeAchat")
        or donnees.get("reference")
        or (donnees.get("data") or {}).get("referenceAchat")
        or (donnees.get("data") or {}).get("codeAchat")
    )
    if not reference:
        logger.error(
            "NITA créer achat ← HTTP %s OK (code=200) mais aucune référence trouvée — corps : %r",
            reponse.status_code, donnees,
        )
        raise NitaError("Création d'achat NITA : référence introuvable dans la réponse.")

    # Cohérence de l'achat créé : montant et requestId renvoyés par NITA
    # doivent être ceux demandés (sinon on n'affiche pas de référence).
    echo = donnees.get("data") if isinstance(donnees.get("data"), dict) else {}
    montant_nita = echo.get("montant", echo.get("montantTransaction"))
    if montant_nita not in (None, ""):
        try:
            incoherent = int(float(montant_nita)) != int(montant)
        except (TypeError, ValueError):
            incoherent = True
        if incoherent:
            logger.error("NITA créer achat ← montant renvoyé incohérent (%r pour %s)", montant_nita, montant)
            raise NitaError("Création d'achat NITA : montant incohérent dans la réponse.")
    if echo.get("requestId") not in (None, "", request_id):
        logger.error("NITA créer achat ← requestId renvoyé différent")
        raise NitaError("Création d'achat NITA : requestId incohérent dans la réponse.")

    logger.info("NITA créer achat ← OK, référence=%s", reference)
    ref = ReferenceAchat(reference)
    ref.beneficiaire = _beneficiaire(echo)
    return ref


# ---------------------------------------------------------------------
#  SUCCÈS TECHNIQUE ≠ PAIEMENT. Constat réel (sondage du 18/12/2026) :
#  checkAchatStatus répond HTTP 200 et {"status": "Success", "code": 200}
#  MÊME pour un achat créé mais non réglé ; le statut financier est dans
#  data.code ("0" + description « n'a pas encore été réglé »). L'ancien code
#  lisait le "status" de l'enveloppe : « Success » = « payé », d'où un
#  abonnement crédité sans aucun paiement. L'enveloppe (status/code de
#  premier niveau) n'est donc JAMAIS une preuve de paiement ici.
# ---------------------------------------------------------------------

ETAT_PAYE = "paye"
ETAT_EN_ATTENTE = "en_attente"
ETAT_ECHOUE = "echoue"
ETAT_INCONNU = "inconnu"
ETAT_BLOQUE = "bloque"

# Valeurs de data.code. "0" = créé, non réglé (observé). Les codes « réglé »
# viennent de settings.NITA_CODES_PAYES (vide tant que NITA n'a pas confirmé
# leur signification) ; toute autre valeur reste « inconnue » et ne crédite jamais.
# Doc officielle NITA ACHAT_EN_LIGNE (v1 = v2) : data.code "0" non payé, "1" payé,
# "2" annulé, "3" bloqué. Les descriptions textuelles ne servent JAMAIS à décider.
_CODE_EN_ATTENTE = {"0"}
_CODE_ANNULE = {"2"}
_CODE_BLOQUE = {"3"}

_RE_TEL = re.compile(r"(?:00227|\+?227)?\d{6}(\d{2})(?!\d)")


def _masquer(texte: str) -> str:
    return _RE_TEL.sub(lambda m: "****" + m.group(1), texte)


def _codes_payes() -> set[str]:
    return {c.strip().lower() for c in str(settings.NITA_CODES_PAYES or "").split(",") if c.strip()}


def resume_diagnostic(donnees) -> str:
    """Résumé de la réponse NITA pour les journaux/le diagnostic : jamais de
    secret (la réponse n'en contient pas), téléphones masqués, tronqué."""
    try:
        brut = json.dumps(donnees, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        brut = repr(donnees)
    return _masquer(brut)[:1500]


def interpreter_statut_achat(
    donnees, *, request_id: str, reference: str | None, montant: int | None = None
) -> tuple[str, str]:
    """(état, raison) à partir de la réponse de checkAchatStatus. Pure et
    sans réseau. N'accorde ETAT_PAYE que sur une preuve financière explicite
    portant sur CET achat ; tout le reste (incomplet, ambigu, inconnu) ne
    crédite pas."""
    if not isinstance(donnees, dict):
        return ETAT_INCONNU, "réponse non structurée"
    try:
        code_enveloppe = int(donnees.get("code", 0) or 0)
    except (TypeError, ValueError):
        code_enveloppe = 0
    if code_enveloppe != 200:
        message = str(donnees.get("message") or "")[:120]
        return ETAT_INCONNU, f"appel non abouti (code enveloppe {code_enveloppe or 'absent'}) : {message}"

    data = donnees.get("data")
    if not isinstance(data, dict):
        return ETAT_INCONNU, "aucun bloc data décrivant l'achat"

    # L'achat décrit doit être le nôtre.
    rid = data.get("requestId")
    if rid not in (None, "") and str(rid) != str(request_id):
        return ETAT_INCONNU, "requestId différent"
    for champ in ("codeAchat", "referenceAchat"):
        valeur = data.get(champ)
        if valeur not in (None, "") and reference and str(valeur) != str(reference):
            return ETAT_INCONNU, "référence différente"

    code = data.get("code")
    code = "" if code is None else str(code).strip().lower()
    if code in _CODE_EN_ATTENTE:
        return ETAT_EN_ATTENTE, "non payé (code 0)"
    if code in _CODE_ANNULE:
        return ETAT_ECHOUE, "annulé côté NITA (code 2)"
    if code in _CODE_BLOQUE:
        return ETAT_BLOQUE, "bloqué côté NITA (code 3)"
    if code and code in _codes_payes():
        # Le montant, s'il est renvoyé, doit être celui de la transaction créée.
        for champ in ("montant", "montantTransaction", "amount"):
            valeur = data.get(champ)
            if valeur in (None, "") or montant is None:
                continue
            try:
                if int(float(valeur)) != int(montant):
                    return ETAT_INCONNU, "montant différent"
            except (TypeError, ValueError):
                return ETAT_INCONNU, "montant illisible"
            break
        return ETAT_PAYE, "payé (code 1)"
    return ETAT_INCONNU, f"état financier non reconnu (code={code or 'absent'})"


class ResultatStatut:
    """Résultat d'une vérification : état + raison + résumé diagnostique."""

    def __init__(self, etat: str, raison: str, resume: str = "", payeur: str = ""):
        self.etat, self.raison, self.resume, self.payeur = etat, raison, resume, payeur

    @property
    def paye(self) -> bool:
        return self.etat == ETAT_PAYE


def nita_actif() -> bool:
    """Interrupteur général (settings.NITA_ENABLED)."""
    return bool(settings.NITA_ENABLED)


def nita_check_status(
    *, request_id: str, reference: str | None, telephone_nita: str, montant: int | None = None
) -> ResultatStatut:
    """POST .../achatEnLigne/checkAchatStatus → ResultatStatut. Seul
    `.paye` autorise un crédit. Lève NitaError si NITA est injoignable ou
    refuse l'appel (jamais un crédit dans ce cas)."""
    if settings.NITA_MOCK:
        paye = bool(cache.get(f"nita_mock_paye_{request_id}", False))
        return ResultatStatut(ETAT_PAYE if paye else ETAT_EN_ATTENTE, "simulé")

    base_url, api_key, _, _ = _config_requise()
    jeton = nita_auth()

    payload = {
        "requestId": request_id,
        "referenceAchat": reference,
        "codeAchat": reference,
        "phoneClient": telephone_nita,
        "adresseIp": "102.45.67.89",
        **_coordonnees_uniques(),
    }
    url = f"{base_url}/api/nitaServices/achatEnLigne/checkAchatStatus"
    logger.info("NITA check status → POST %s payload=%s", url, _masquer(repr(payload)))

    try:
        reponse = requests.post(
            url,
            json=payload,
            headers={
                "X-NT-API-KEY": api_key,
                "Authorization": f"Bearer {jeton}",
                "Accept": "application/json",
            },
            timeout=settings.NITA_TIMEOUT_SECONDES,
        )
    except requests.RequestException as exc:
        logger.exception("NITA check status → %s injoignable", url)
        raise NitaError(f"NITA injoignable (vérification de statut) : {exc}") from exc

    if not reponse.ok:
        logger.error(
            "NITA check status ← HTTP %s pour %s — corps (tronqué) : %r",
            reponse.status_code, url, reponse.text[:500],
        )
        raise NitaError(f"Vérification de statut NITA refusée (HTTP {reponse.status_code}).")

    donnees = _lire_json_ou_texte(reponse, "NITA check status")
    etat, raison = interpreter_statut_achat(
        donnees, request_id=request_id, reference=reference, montant=montant
    )
    resume = resume_diagnostic(donnees)
    logger.info(
        "NITA check status ← HTTP %s → état=%s (%s) ; réponse=%s",
        reponse.status_code, etat, raison, resume,
    )
    payeur = ""
    d = donnees.get("data") if isinstance(donnees, dict) else None
    if etat == ETAT_PAYE and isinstance(d, dict) and d.get("phonePayeur"):
        payeur = _masquer(str(d["phonePayeur"]))[:30]
    return ResultatStatut(etat, raison, resume, payeur)


# ============================================================
#  Annulation d'un achat non réglé + consultation du solde (lecture seule).
#  Chemins : ceux déjà utilisés par nos appels (/api/nitaServices/...) d'abord,
#  puis la variante documentée par le SDK officiel (/api/v2/nitaServices/...)
#  si NITA répond 404/405 — on n'invente aucun chemin.
# ============================================================

def _appel_nita(methode: str, chemin: str, payload: dict | None, contexte: str) -> tuple[int, dict]:
    """Appel authentifié, essaie /api/<chemin> puis /api/v2/<chemin> sur
    404/405. Retourne (http, json). Lève NitaError si injoignable/illisible."""
    base_url, api_key, _, _ = _config_requise()
    jeton = nita_auth()
    entetes = {"X-NT-API-KEY": api_key, "Authorization": f"Bearer {jeton}", "Accept": "application/json"}
    dernier = None
    for prefixe in ("/api", "/api/v2"):
        url = f"{base_url}{prefixe}/{chemin}"
        logger.info("NITA %s → %s %s", contexte, methode, url)
        try:
            reponse = requests.request(
                methode, url, json=payload, headers=entetes, timeout=settings.NITA_TIMEOUT_SECONDES
            )
        except requests.RequestException as exc:
            logger.exception("NITA %s → %s injoignable", contexte, url)
            raise NitaError(f"NITA injoignable ({contexte}) : {exc}") from exc
        dernier = reponse
        if reponse.status_code in (404, 405) and prefixe == "/api":
            # Peut être un « achat inconnu » métier (corps JSON) : on ne
            # retente la variante v2 que si le corps n'est pas un JSON NITA.
            try:
                if isinstance(reponse.json(), dict) and "status" in reponse.json():
                    break
            except ValueError:
                pass
            continue
        break
    donnees = _lire_json_ou_texte(dernier, f"NITA {contexte}")
    logger.info("NITA %s ← HTTP %s : %s", contexte, dernier.status_code, resume_diagnostic(donnees)[:500])
    return dernier.status_code, donnees


class ResultatAnnulation:
    def __init__(self, ok: bool, raison: str, resume: str = ""):
        self.ok, self.raison, self.resume = ok, raison, resume


def nita_annuler_achat(*, request_id: str, reference: str) -> ResultatAnnulation:
    """PUT .../achatEnLigne/annulerAchat. `ok` = NITA CONFIRME l'annulation
    (enveloppe 200, achat identique, description « annul… »). NITA refuse
    d'annuler un achat déjà payé ; tout doute → ok=False (rien n'est annulé
    chez nous)."""
    if settings.NITA_MOCK:
        cache.set(f"nita_mock_annule_{request_id}", True)
        return ResultatAnnulation(True, "simulé")
    http, donnees = _appel_nita(
        "PUT",
        "nitaServices/achatEnLigne/annulerAchat",
        {"codeAchat": reference, "requestId": request_id, "adresseIp": "102.45.67.89", **_coordonnees_uniques()},
        "annulation",
    )
    resume = resume_diagnostic(donnees)
    if not isinstance(donnees, dict) or http != 200:
        return ResultatAnnulation(False, f"refusée par NITA (HTTP {http})", resume)
    if str(donnees.get("code")) != "200":
        return ResultatAnnulation(False, f"refusée par NITA (code {donnees.get('code')})", resume)
    data = donnees.get("data")
    if not isinstance(data, dict):
        return ResultatAnnulation(False, "réponse sans détail de l'achat", resume)
    if data.get("requestId") not in (None, "") and str(data["requestId"]) != str(request_id):
        return ResultatAnnulation(False, "requestId différent", resume)
    if data.get("codeAchat") not in (None, "") and str(data["codeAchat"]) != str(reference):
        return ResultatAnnulation(False, "référence différente", resume)
    if str(data.get("code")).strip() == "2":
        return ResultatAnnulation(True, "annulation confirmée par NITA (code 2)", resume)
    return ResultatAnnulation(False, f"annulation non confirmée (code {data.get('code')})", resume)


def nita_solde() -> dict:
    """GET .../account/balance (lecture seule). Retourne
    {"solde": float|None, "brut": <réponse masquée>} ; lève NitaError."""
    if settings.NITA_MOCK:
        return {"solde": None, "brut": "simulé"}
    http, donnees = _appel_nita("GET", "nitaServices/account/balance", None, "solde")
    brut = resume_diagnostic(donnees)
    if http != 200 or not isinstance(donnees, dict) or str(donnees.get("code")) != "200":
        raise NitaError(f"Solde NITA indisponible (HTTP {http}) : {brut[:200]}")
    valeur = donnees.get("data")
    if isinstance(valeur, dict):
        valeur = next((valeur[k] for k in ("solde", "balance", "montant", "amount") if k in valeur), None)
    try:
        solde = float(valeur)
    except (TypeError, ValueError):
        solde = None
    return {"solde": solde, "brut": brut}
