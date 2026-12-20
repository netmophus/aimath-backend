"""
Lecture PAR RUBRIQUE d'une leçon (chargement progressif de l'espace élève).

Avant : GET /api/eleve/lecons/{id}/ renvoyait d'un coup les onze rubriques (jusqu'à 1,6 Mo de Markdown pour la
leçon 21), que le navigateur devait télécharger, analyser puis rendre ensemble. Désormais la page n'appelle que :

  GET /api/eleve/lecons/{id}/resume/                      identité, menu, droits, objectifs, catalogue des exercices
  GET /api/eleve/lecons/{id}/rubriques/{cle}/             le texte d'UNE rubrique
  GET /api/eleve/lecons/{id}/exercices/{exercice}/        l'énoncé d'UN exercice
  GET /api/eleve/lecons/{id}/exercices/{exercice}/corrige/ la correction d'UN exercice, après action explicite
  GET /api/eleve/lecons/{id}/glossaire/                   catalogue COMPACT des termes de la leçon (définition à la demande)

Les règles de verrouillage sont CELLES de LeconEleveSerializer (même source de vérité : acces.py) : ici comme là, c'est
le serveur qui vide ou refuse un contenu verrouillé, jamais le front qui le masque. L'ancien endpoint complet reste en
place : il sert au téléchargement volontaire d'une leçon pour la lecture hors-ligne.
"""

import re

from .acces import CLES_ACCES, acces_exercice, droits_lecon, rubriques_accessibles
from .models import Exercice, Lecon, TermeGlossaire

# clé d'URL → (champ du modèle Lecon, clé de droit d'accès)
RUBRIQUES = {
    "pourquoi": ("histoire", "histoire"),
    "prerequis": ("prerequis_texte", "prerequis"),
    "cours": ("cours_redige", "cours"),
    "a_retenir": ("a_retenir", "a_retenir"),
    "demonstrations": ("demonstrations", "demonstrations"),
    "examen": ("sujet_examen", "sujet_enonce"),
    "simuler": ("simuler_pour_comprendre", "simuler"),
    "plus_loin": ("pour_aller_plus_loin", "plus_loin"),
}

APERCU_COURS_LONGUEUR = 500  # identique à eleve_serializers.APERCU_COURS_LONGUEUR


def droits_de(lecon: Lecon, user) -> tuple[dict, dict]:
    """(droits Gratuit/Premium, accessibilité pour CET élève)."""
    droits = droits_lecon(lecon)
    return droits, rubriques_accessibles(user, lecon, droits)


def _sans_marqueurs(texte: str) -> str:
    from .eleve_serializers import _sans_marqueurs_glossaire

    return _sans_marqueurs_glossaire(texte)


def texte_rubrique(lecon: Lecon, cle: str, ok: dict) -> tuple[str, bool]:
    """(texte transmis à l'élève, verrouillé ?) — mêmes règles que LeconEleveSerializer.to_representation."""
    from .eleve_serializers import scinder_sujet

    champ, cle_acces = RUBRIQUES[cle]
    brut = getattr(lecon, champ) or ""
    verrouille = not ok[cle_acces]
    if cle == "cours":
        texte = brut if ok["cours"] else brut[:APERCU_COURS_LONGUEUR]
    elif cle == "examen":
        if not ok["sujet_enonce"]:
            texte = ""
        elif not ok["sujet_corrige"]:
            texte = scinder_sujet(brut)[0]
        else:
            texte = brut
    else:
        texte = brut if ok[cle_acces] else ""
    if not ok["glossaire"]:
        texte = _sans_marqueurs(texte)
    return texte, verrouille


_RE_TITRE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", re.M)
_RE_DUREE = re.compile(r"Durée\s+indicative\s*:?\s*\**\s*:?\s*([^—\n*|]+)", re.I)
_RE_COMPETENCES = re.compile(r"Compétences?\s+évaluées?\s*:?\s*\**\s*:?\s*([^\n]+)", re.I)


def meta_exercice(enonce: str) -> dict:
    """Titre, durée indicative et compétences lus dans l'énoncé (sans le rendre). Valeurs vides si absentes."""
    enonce = enonce or ""
    m = _RE_TITRE.search(enonce)
    titre = (m.group(1) if m else "").replace("**", "").strip()
    titre = re.sub(r"^(?:Exercice|Corrigé)\s*\d*\s*:\s*", "", titre, flags=re.I)
    d = _RE_DUREE.search(enonce)
    c = _RE_COMPETENCES.search(enonce)
    return {
        "titre": titre[:200],
        "duree": (d.group(1).strip(" .") if d else "")[:60],
        "competences": (c.group(1).replace("**", "").strip() if c else "")[:300],
    }


def catalogue_exercices(lecon: Lecon, droits: dict, ok: dict, user) -> list[dict]:
    sortie = []
    for e in lecon.exercices.all():
        enonce_ok, corrige_ok = acces_exercice(e, droits, ok, user)
        sortie.append({
            "id": e.pk, "ordre": e.ordre, "difficulte": e.difficulte,
            **(meta_exercice(e.enonce) if enonce_ok else {"titre": "", "duree": "", "competences": ""}),
            "a_corrige": bool((e.corrige or "").strip()),
            "enonce_verrouille": not enonce_ok, "corrige_verrouille": not corrige_ok,
        })
    return sortie


_MARQUEUR = re.compile(r"\[\[([a-z0-9][a-z0-9-]*)(?:\|[^\]]*)?\]\]", re.IGNORECASE)
_EN_CLAIR = re.compile(r"\*\*En clair\.\*\*\s*(.+?)(?:\n\s*\n|$)", re.DOTALL)
COURT_MAX = 220


def _textes_de(lecon: Lecon):
    for champ in ("histoire", "objectifs_pedagogiques", "prerequis_texte", "cours_redige", "demonstrations", "a_retenir",
                  "sujet_examen", "simuler_pour_comprendre", "pour_aller_plus_loin"):
        yield getattr(lecon, champ) or ""
    for e in lecon.exercices.all():
        yield e.enonce or ""
        yield e.corrige or ""


def termes_de_la_lecon(lecon: Lecon) -> list[TermeGlossaire]:
    """Termes rattachés à la leçon (lecon_liee) ou cités par [[slug]] dans l'un de ses textes — un terme du glossaire
    est public pour tout élève actif : connaître son nom ne révèle rien d'un contenu verrouillé."""
    cites = {m.lower() for t in _textes_de(lecon) for m in _MARQUEUR.findall(t)}
    from django.db.models import Q

    return list(TermeGlossaire.objects.filter(Q(lecon_liee=lecon) | Q(slug__in=cites)).order_by("terme"))


def _court(definition: str) -> str:
    """Une phrase d'accroche pour la carte compacte : le paragraphe « En clair. » s'il existe, sinon le début."""
    m = _EN_CLAIR.search(definition or "")
    texte = m.group(1) if m else re.sub(r"^\*\*[^*]+\*\*\s*", "", (definition or "").strip())
    texte = _MARQUEUR.sub(lambda x: x.group(0).split("|")[-1].strip("[]") if "|" in x.group(0) else x.group(1), texte)
    texte = re.sub(r"\s+", " ", texte.replace("**", "")).strip()
    if len(texte) <= COURT_MAX:
        return texte
    coupe = texte[:COURT_MAX]
    coupe = coupe[: max(coupe.rfind(" "), 40)]
    if coupe.count("$") % 2:
        coupe = coupe[: coupe.rfind("$")]
    return coupe.rstrip() + " …"


def catalogue_glossaire(lecon: Lecon, user) -> list[dict]:
    """Catalogue compact (sans définition complète : elle s'ouvre à la demande via /api/eleve/glossaire/{slug}/)."""
    _droits, ok = droits_de(lecon, user)
    if not ok["glossaire"]:
        return []
    return [
        {"slug": t.slug, "terme": t.terme, "court": _court(t.definition), "propre": t.lecon_liee_id == lecon.pk}
        for t in termes_de_la_lecon(lecon)
    ]


def resume_lecon(lecon: Lecon, user, notion: dict) -> dict:
    """Ce que la page charge à l'ouverture : AUCUN texte de rubrique sauf les objectifs (présentation de la leçon)."""
    droits, ok = droits_de(lecon, user)
    presence = {}
    for cle, (champ, _) in RUBRIQUES.items():
        texte, _verrou = texte_rubrique(lecon, cle, ok)
        presence[cle] = bool(texte.strip())
    objectifs = (lecon.objectifs_pedagogiques or "") if ok["objectifs"] else ""
    if not ok["glossaire"]:
        objectifs = _sans_marqueurs(objectifs)
    sujet_corrige_verrouille = not ok["sujet_corrige"]
    return {
        "id": lecon.pk, "titre": lecon.titre, "notion": notion,
        "objectifs_pedagogiques": objectifs,
        "presence": presence,
        "verrouille": not ok["cours"],
        "acces": {k: {"premium": droits[k] == "premium", "verrouille": not ok[k]} for k in CLES_ACCES},
        "sujet_corrige_verrouille": sujet_corrige_verrouille,
        "glossaire_nb": len(termes_de_la_lecon(lecon)) if ok["glossaire"] else 0,
        "exercices": catalogue_exercices(lecon, droits, ok, user),
        "videos": [{"titre": v.titre, "url": v.url, "description": v.description, "ordre": v.ordre} for v in lecon.videos.all()] if ok["cours"] else [],
        "ressources": [{"titre": r.titre, "url": r.url, "ordre": r.ordre} for r in lecon.ressources.all()] if ok["cours"] else [],
    }


def exercice_de(lecon: Lecon, exercice_id: int) -> Exercice | None:
    return next((e for e in lecon.exercices.all() if e.pk == exercice_id), None)


def enonce_exercice(lecon: Lecon, exercice: Exercice, user) -> dict:
    droits, ok = droits_de(lecon, user)
    enonce_ok, corrige_ok = acces_exercice(exercice, droits, ok, user)
    enonce = exercice.enonce if enonce_ok else ""
    if enonce and not ok["glossaire"]:
        enonce = _sans_marqueurs(enonce)
    return {"id": exercice.pk, "enonce": enonce, "enonce_verrouille": not enonce_ok,
            "corrige_verrouille": not corrige_ok, "a_corrige": bool((exercice.corrige or "").strip())}


def corrige_exercice(lecon: Lecon, exercice: Exercice, user) -> tuple[dict | None, bool]:
    """(charge utile, verrouillé ?) — la correction n'est JAMAIS renvoyée si le droit manque."""
    droits, ok = droits_de(lecon, user)
    _enonce_ok, corrige_ok = acces_exercice(exercice, droits, ok, user)
    if not corrige_ok:
        return None, True
    corrige = exercice.corrige or ""
    if corrige and not ok["glossaire"]:
        corrige = _sans_marqueurs(corrige)
    return {"id": exercice.pk, "corrige": corrige, "corrige_verrouille": False}, False
