"""
Droits d'accès aux leçons, PAR RUBRIQUE (Gratuit / Premium).

Une seule source de vérité, utilisée par le serializer élève (qui NE TRANSMET
JAMAIS un contenu verrouillé : il est vidé côté serveur, jamais seulement caché à
l'écran) et par l'administration. Treize droits couvrent les onze rubriques :
exercices et sujets d'examen distinguent énoncé et correction.

Règles :
- Admin / enseignant : tout accessible. Élève avec abonnement actif : tout accessible.
- Élève sans abonnement (absent ou expiré) : seules les rubriques « gratuit » le sont.
- `Lecon.acces_rubriques` vide = leçon jamais réglée rubrique par rubrique : elle suit
  l'ancienne règle `est_gratuit` (gratuite = tout gratuit ; sinon premium avec
  histoire et objectifs visibles, cours en aperçu) — les droits existants sont préservés.
"""

from comptes.models import User

from .models import Exercice, Lecon, PolitiqueAcces

GRATUIT = "gratuit"
PREMIUM = "premium"

# (clé, libellé) — ordre d'affichage dans l'administration.
RUBRIQUES_ACCES: tuple[tuple[str, str], ...] = (
    ("histoire", "Pourquoi cette notion ?"),
    ("objectifs", "Objectifs pédagogiques"),
    ("prerequis", "Prérequis"),
    ("cours", "Cours"),
    ("demonstrations", "Démonstrations"),
    ("a_retenir", "À retenir"),
    ("exercices_enonces", "Exercices — énoncés"),
    ("exercices_corrections", "Exercices — corrections"),
    ("glossaire", "Glossaire"),
    ("sujet_enonce", "Sujet d'examen — énoncé"),
    ("sujet_corrige", "Sujet d'examen — correction"),
    ("simuler", "Simuler pour comprendre"),
    ("plus_loin", "Pour aller plus loin"),
)
CLES_ACCES = tuple(k for k, _ in RUBRIQUES_ACCES)

# Politique commerciale initiale : tout gratuit sauf les corrections détaillées.
POLITIQUE_DEFAUT: dict[str, str] = {k: GRATUIT for k in CLES_ACCES} | {
    "exercices_corrections": PREMIUM,
    "sujet_corrige": PREMIUM,
}

# Ancien comportement d'une leçon premium (voir docstring) : ce qui restait lisible.
_LEGACY_PREMIUM: dict[str, str] = {k: PREMIUM for k in CLES_ACCES} | {
    "histoire": GRATUIT, "objectifs": GRATUIT, "glossaire": GRATUIT,
}


def normaliser_droits(valeurs: dict | None) -> dict[str, str]:
    """Garde uniquement les clés connues avec une valeur valide (le reste est ignoré)."""
    return {k: v for k, v in (valeurs or {}).items() if k in CLES_ACCES and v in (GRATUIT, PREMIUM)}


def politique_globale() -> dict[str, str]:
    """Politique par défaut : celle enregistrée en base (administration) complétée par celle du code."""
    ligne = PolitiqueAcces.objects.first()
    return POLITIQUE_DEFAUT | normaliser_droits(ligne.rubriques if ligne else {})


def droits_lecon(lecon: Lecon, politique: dict[str, str] | None = None) -> dict[str, str]:
    """Droit effectif (gratuit/premium) de chacune des rubriques de la leçon.
    `politique` : politique globale déjà lue (évite une requête par leçon dans une liste)."""
    regles = normaliser_droits(lecon.acces_rubriques)
    if regles:
        # Rubrique non renseignée dans un réglage partiel : politique par défaut.
        return (politique if politique is not None else politique_globale()) | regles
    return {k: GRATUIT for k in CLES_ACCES} if lecon.est_gratuit else dict(_LEGACY_PREMIUM)


def droits_depuis_est_gratuit(est_gratuit: bool) -> dict[str, str]:
    """Réglage équivalent à l'ancien interrupteur « cours gratuit »."""
    return {k: GRATUIT for k in CLES_ACCES} if est_gratuit else dict(_LEGACY_PREMIUM)


def est_tout_gratuit(droits: dict[str, str]) -> bool:
    return all(v == GRATUIT for v in droits.values())


def _acces_complet(user: User) -> bool:
    return user.role in (User.Role.ADMIN, User.Role.ENSEIGNANT) or bool(user.a_un_abonnement_actif)


def rubriques_accessibles(user: User, lecon: Lecon, droits: dict[str, str] | None = None) -> dict[str, bool]:
    """{clé: l'utilisateur peut-il lire cette rubrique ?} — décision SERVEUR."""
    droits = droits or droits_lecon(lecon)
    complet = _acces_complet(user)
    return {k: complet or droits.get(k) == GRATUIT for k in CLES_ACCES}


def acces_exercice(exercice: Exercice, droits: dict[str, str], accessibles: dict[str, bool], user: User) -> tuple[bool, bool]:
    """(énoncé accessible, correction accessible) d'un exercice, réglage individuel prioritaire."""
    complet = _acces_complet(user)

    def decide(individuel: str, cle: str) -> bool:
        if complet:
            return True
        if individuel == Exercice.Acces.GRATUIT:
            return True
        if individuel == Exercice.Acces.PREMIUM:
            return False
        return accessibles[cle]

    enonce = decide(exercice.acces_enonce, "exercices_enonces")
    # Une correction sans son énoncé n'a pas de sens : jamais renvoyée seule.
    corrige = enonce and decide(exercice.acces_corrige, "exercices_corrections")
    return enonce, corrige


def eleve_peut_acceder(user: User, lecon: Lecon) -> bool:
    """Compatibilité : accès au COURS de la leçon (l'ancienne notion de « leçon verrouillée »)."""
    return rubriques_accessibles(user, lecon)["cours"]
