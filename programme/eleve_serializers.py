"""
Serializers pour l'espace élève : lecture seule, dédiés (jamais les
serializers admin, qui exposent trop — statut de leçon, ids internes de
vidéos/ressources, compteurs de brouillons, etc.).

La classe (niveau + série) vient toujours de request.user côté vue ; ces
serializers se contentent de mettre en forme des querysets déjà filtrés.
"""

from rest_framework import serializers

import re

from .acces import CLES_ACCES, acces_exercice, droits_lecon, est_tout_gratuit, politique_globale, rubriques_accessibles
from .lecon_serializers import construire_chemin
from .models import Chapitre, Exercice, Lecon, Notion, Programme, Ressource, TermeGlossaire, Theme, Video
from .programme_serializers import construire_libelle

# Nombre de caractères de cours_redige renvoyés en aperçu à un élève non
# autorisé (voir LeconEleveSerializer.to_representation) — un extrait, jamais
# le cours complet.
APERCU_COURS_LONGUEUR = 500


class InfosProgrammeMixin:
    """Champs matiere/niveau/serie/libelle communs aux deux serializers Programme élève."""

    def get_matiere(self, obj: Programme) -> dict:
        return {"id": obj.matiere_id, "nom": obj.matiere.nom}

    def get_niveau(self, obj: Programme) -> dict:
        return {"id": obj.niveau_id, "nom": obj.niveau.nom}

    def get_serie(self, obj: Programme) -> dict | None:
        return {"id": obj.serie_id, "nom": obj.serie.nom} if obj.serie_id else None

    def get_libelle(self, obj: Programme) -> str:
        return construire_libelle(obj)


# --- GET /api/eleve/mon-programme/ ---

class ProgrammeEleveSerializer(InfosProgrammeMixin, serializers.ModelSerializer):
    matiere = serializers.SerializerMethodField()
    niveau = serializers.SerializerMethodField()
    serie = serializers.SerializerMethodField()
    libelle = serializers.SerializerMethodField()
    nb_lecons_publiees = serializers.SerializerMethodField()

    class Meta:
        model = Programme
        fields = ["id", "matiere", "niveau", "serie", "libelle", "nb_lecons_publiees"]

    def get_nb_lecons_publiees(self, obj: Programme) -> int:
        valeur = getattr(obj, "nb_lecons_publiees", None)
        if valeur is not None:
            return valeur
        return Lecon.objects.filter(
            notion__chapitre__theme__programme=obj, statut=Lecon.Statut.PUBLIE
        ).count()


# --- GET /api/eleve/programmes/{id}/ : arbre filtré ---

class NotionEleveSerializer(serializers.ModelSerializer):
    """Une notion, visible même sans leçon publiée ("leçon à venir" côté front)."""

    a_lecon_publiee = serializers.SerializerMethodField()
    lecon_id = serializers.SerializerMethodField()
    lecon_est_gratuite = serializers.SerializerMethodField()

    class Meta:
        model = Notion
        fields = ["id", "titre", "ordre", "a_lecon_publiee", "lecon_id", "lecon_est_gratuite", "lecon_acces"]

    def _lecon_publiee(self, obj: Notion) -> Lecon | None:
        lecon = getattr(obj, "lecon", None)
        return lecon if lecon and lecon.statut == Lecon.Statut.PUBLIE else None

    def get_a_lecon_publiee(self, obj: Notion) -> bool:
        return self._lecon_publiee(obj) is not None

    def get_lecon_id(self, obj: Notion) -> int | None:
        lecon = self._lecon_publiee(obj)
        return lecon.id if lecon else None

    def get_lecon_est_gratuite(self, obj: Notion) -> bool | None:
        """None si aucune leçon publiée (rien à qualifier) — pour que le
        front (NotionRow) sache afficher un cadenas sur les cours premium
        avant même que l'élève clique dessus."""
        lecon = self._lecon_publiee(obj)
        return est_tout_gratuit(self._droits_notion(lecon)) if lecon else None

    lecon_acces = serializers.SerializerMethodField()

    def _droits_notion(self, lecon: Lecon) -> dict:
        if "_politique" not in self.context:
            self.context["_politique"] = politique_globale()
        return droits_lecon(lecon, self.context["_politique"])

    def get_lecon_acces(self, obj: Notion) -> str | None:
        """« gratuit » (tout est gratuit), « premium » (le cours l'est) ou « mixte » ; None sans leçon publiée."""
        lecon = self._lecon_publiee(obj)
        if lecon is None:
            return None
        droits = self._droits_notion(lecon)
        if est_tout_gratuit(droits):
            return "gratuit"
        return "premium" if droits["cours"] == "premium" else "mixte"


class ChapitreEleveSerializer(serializers.ModelSerializer):
    notions = NotionEleveSerializer(many=True, read_only=True)

    class Meta:
        model = Chapitre
        fields = ["id", "titre", "ordre", "notions"]


class ThemeEleveSerializer(serializers.ModelSerializer):
    chapitres = ChapitreEleveSerializer(many=True, read_only=True)

    class Meta:
        model = Theme
        fields = ["id", "titre", "volume_horaire", "ordre", "chapitres"]


class ProgrammeDetailEleveSerializer(InfosProgrammeMixin, serializers.ModelSerializer):
    matiere = serializers.SerializerMethodField()
    niveau = serializers.SerializerMethodField()
    serie = serializers.SerializerMethodField()
    libelle = serializers.SerializerMethodField()
    themes = ThemeEleveSerializer(many=True, read_only=True)

    class Meta:
        model = Programme
        fields = ["id", "matiere", "niveau", "serie", "libelle", "presentation", "themes"]


# --- GET /api/eleve/lecons/{id}/ : contenu complet d'une leçon publiée ---

class ExerciceEleveSerializer(serializers.ModelSerializer):
    """Exercice : `enonce` et `corrige` sont vidés par LeconEleveSerializer quand le droit manque
    (jamais un champ renvoyé puis masqué à l'écran) ; les deux drapeaux disent ce qui est verrouillé."""

    enonce_verrouille = serializers.SerializerMethodField()
    corrige_verrouille = serializers.SerializerMethodField()

    class Meta:
        model = Exercice
        fields = ["id", "enonce", "corrige", "difficulte", "ordre", "enonce_verrouille", "corrige_verrouille"]

    def get_enonce_verrouille(self, obj):
        return False

    def get_corrige_verrouille(self, obj):
        return False


class VideoEleveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = ["titre", "url", "description", "ordre"]


class RessourceEleveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ressource
        fields = ["titre", "url", "ordre"]


class LeconEleveSerializer(serializers.ModelSerializer):
    """Contenu d'une leçon pour l'espace élève — verrouillé (aperçu
    seulement) si eleve_peut_acceder() renvoie False pour l'utilisateur de la
    requête. Voir to_representation : c'est là, et SEULEMENT là, que se joue
    la troncature — jamais un champ conditionnel côté front."""

    notion = serializers.SerializerMethodField()
    exercices = ExerciceEleveSerializer(many=True, read_only=True)
    videos = VideoEleveSerializer(many=True, read_only=True)
    ressources = RessourceEleveSerializer(many=True, read_only=True)
    verrouille = serializers.SerializerMethodField()
    acces = serializers.SerializerMethodField()

    class Meta:
        model = Lecon
        fields = [
            "id", "titre",
            "notion",
            "histoire",
            "objectifs_pedagogiques", "prerequis_texte",
            "cours_redige", "demonstrations", "a_retenir",
            "sujet_examen",
            "simuler_pour_comprendre", "pour_aller_plus_loin",
            "exercices", "videos", "ressources",
            "verrouille", "acces",
        ]

    def get_notion(self, obj: Lecon) -> dict:
        chapitre = obj.notion.chapitre
        theme = chapitre.theme
        programme = theme.programme
        return {
            "id": obj.notion_id,
            "titre": obj.notion.titre,
            "chapitre": {"id": chapitre.id, "titre": chapitre.titre},
            "theme": {"id": theme.id, "titre": theme.titre},
            "programme": {"id": programme.id, "libelle": construire_libelle(programme)},
        }

    def _droits(self, obj: Lecon) -> tuple[dict, dict]:
        """(droits Gratuit/Premium, accessibilité pour l'élève de la requête), calculés une fois par leçon."""
        cache = self.context.setdefault("_droits_cache", {})
        if obj.pk not in cache:
            droits = droits_lecon(obj)
            cache[obj.pk] = (droits, rubriques_accessibles(self.context["request"].user, obj, droits))
        return cache[obj.pk]

    def get_verrouille(self, obj: Lecon) -> bool:
        """Le cours (l'ancienne « leçon verrouillée ») n'est pas accessible."""
        return not self._droits(obj)[1]["cours"]

    def get_acces(self, obj: Lecon) -> dict:
        """Par rubrique : premium ? verrouillé pour CET élève ? (le front n'affiche un cadenas que si verrouillé)."""
        droits, ok = self._droits(obj)
        return {k: {"premium": droits[k] == "premium", "verrouille": not ok[k]} for k in CLES_ACCES}

    def to_representation(self, instance: Lecon) -> dict:
        """C'est ICI, côté serveur, que tout contenu verrouillé est vidé : rien n'est transmis puis caché
        côté front. Pour une rubrique non accessible : texte vide ; le cours garde un court aperçu ; le sujet
        d'examen est coupé au titre « ## Corrigé » (la correction n'est transmise que si son droit est accordé) ;
        chaque exercice garde son identité mais perd énoncé et/ou corrigé selon ses droits."""
        data = super().to_representation(instance)
        droits, ok = self._droits(instance)
        user = self.context["request"].user

        def vider(champ: str, cle: str) -> None:
            if not ok[cle]:
                data[champ] = ""

        vider("histoire", "histoire")
        vider("objectifs_pedagogiques", "objectifs")
        vider("prerequis_texte", "prerequis")
        vider("demonstrations", "demonstrations")
        vider("a_retenir", "a_retenir")
        vider("simuler_pour_comprendre", "simuler")
        vider("pour_aller_plus_loin", "plus_loin")
        if not ok["cours"]:
            data["cours_redige"] = instance.cours_redige[:APERCU_COURS_LONGUEUR]
            data["videos"] = []
            data["ressources"] = []

        # Sujet d'examen : énoncé / correction séparés au titre « ## Corrigé ».
        if not ok["sujet_enonce"]:
            data["sujet_examen"] = ""
        elif not ok["sujet_corrige"]:
            data["sujet_examen"] = scinder_sujet(instance.sujet_examen)[0]
        data["sujet_corrige_verrouille"] = not ok["sujet_corrige"]

        # Exercices : réglage individuel prioritaire sur celui de la leçon.
        modeles = {e.pk: e for e in instance.exercices.all()}
        for ex in data["exercices"]:
            enonce_ok, corrige_ok = acces_exercice(modeles[ex["id"]], droits, ok, user)
            ex["enonce_verrouille"] = not enonce_ok
            ex["corrige_verrouille"] = not corrige_ok
            if not enonce_ok:
                ex["enonce"] = ""
            if not corrige_ok:
                ex["corrige"] = ""

        # Glossaire verrouillé : les termes ne sont plus cliquables (texte simple).
        if not ok["glossaire"]:
            for champ in ("histoire", "objectifs_pedagogiques", "prerequis_texte", "cours_redige", "demonstrations",
                          "a_retenir", "sujet_examen", "simuler_pour_comprendre", "pour_aller_plus_loin"):
                data[champ] = _sans_marqueurs_glossaire(data[champ])
            for ex in data["exercices"]:
                ex["enonce"] = _sans_marqueurs_glossaire(ex["enonce"])
                ex["corrige"] = _sans_marqueurs_glossaire(ex["corrige"])
        return data


_RE_MARQUEUR = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def _sans_marqueurs_glossaire(texte: str) -> str:
    return _RE_MARQUEUR.sub(lambda m: m.group(2) or m.group(1), texte or "")


# Plus large que le front, par prudence : « Corrigé », « Correction », « Solution(s) » en titre ou en gras seul.
_RE_TITRE_CORRIGE = re.compile(r"^(?:#{1,3}\s*|\*\*\s*)(?:corrig|correction|solution)", re.IGNORECASE)
_RE_BORNE_CODE = re.compile(r"^(`{3,}|~{3,})")


def scinder_sujet(contenu: str) -> tuple[str, str | None]:
    """(énoncé, corrigé) d'un sujet type examen, coupé à la première ligne « ## Corrigé » hors bloc de code
    — même règle que le front (lib/scinderExamen.ts). Corrigé None s'il n'y a pas de tel titre."""
    lignes = (contenu or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    dans_code = False
    for i, ligne in enumerate(lignes):
        brut = ligne.strip()
        if _RE_BORNE_CODE.match(brut):
            dans_code = not dans_code
            continue
        if not dans_code and _RE_TITRE_CORRIGE.match(brut):
            return "\n".join(lignes[:i]), "\n".join(lignes[i + 1:])
    return "\n".join(lignes), None


# --- (optionnel) GET /api/eleve/mes-lecons/ : liste plate ---

class LeconListeEleveSerializer(serializers.ModelSerializer):
    notion = serializers.SerializerMethodField()
    chemin = serializers.SerializerMethodField()

    class Meta:
        model = Lecon
        fields = ["id", "titre", "notion", "chemin"]

    def get_notion(self, obj: Lecon) -> dict:
        return {"id": obj.notion_id, "titre": obj.notion.titre}

    def get_chemin(self, obj: Lecon) -> str:
        return construire_chemin(obj.notion)


# --- GET /api/eleve/glossaire/{slug}/ et /api/eleve/glossaire/?slugs=... ---

class TermeGlossaireEleveSerializer(serializers.ModelSerializer):
    """Le glossaire (définition/exemple) est visible par tout élève actif,
    sans cloisonnement par classe — seul le LIEN vers la leçon l'est :
    `lecon_liee` n'est renvoyé que si la leçon existe, est publiée, ET
    appartient à la classe de l'élève (mêmes règles que /api/eleve/lecons/).
    """

    lecon_liee = serializers.SerializerMethodField()

    class Meta:
        model = TermeGlossaire
        fields = ["terme", "slug", "definition", "exemple", "lecon_liee"]

    def get_lecon_liee(self, obj: TermeGlossaire) -> dict | None:
        lecon = obj.lecon_liee
        if lecon is None or lecon.statut != Lecon.Statut.PUBLIE:
            return None

        user = self.context["request"].user
        programme = lecon.notion.chapitre.theme.programme
        if programme.niveau_id != user.niveau_id or programme.serie_id != user.serie_id:
            return None

        return {"id": lecon.id, "titre": lecon.titre}
