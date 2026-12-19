"""
API « contenus pédagogiques » (/api/contenu/) : consulter le programme, lire et modifier les rubriques des leçons,
exercices et glossaire, avec sauvegarde avant chaque modification, restauration, journal et contrôle des écrasements.

Ce que ce jeton NE PEUT PAS faire, par construction : publier/dépublier, supprimer une leçon, changer les droits
Gratuit/Premium, toucher aux comptes, paiements, abonnements, cartes, réglages ou secrets (aucune de ces routes ne reconnaît
ce jeton). Les exercices et termes ne sont jamais supprimés par cette API (seule la restauration d'une version retire
les exercices ajoutés après elle, et elle est elle-même sauvegardée).
"""
import hashlib
import json
import re

from django.db import transaction
from rest_framework.response import Response
from rest_framework.views import APIView

from .acces import droits_lecon, est_tout_gratuit, politique_globale
from .contenu_auth import ContenuEcriture, ContenuLecture, JetonContenuAuthentication, ThrottleJeton
from .glossaire_serializers import TermeGlossaireEcritureSerializer, TermeGlossaireSerializer
from .lecon_serializers import construire_chemin
from .models import Exercice, Lecon, Notion, Programme, TermeGlossaire
from .models_contenu import JournalContenu, VersionLecon

CHAMPS_TEXTE = [
    "histoire", "objectifs_pedagogiques", "prerequis_texte", "cours_redige", "demonstrations",
    "a_retenir", "sujet_examen", "simuler_pour_comprendre", "pour_aller_plus_loin",
]
CHAMPS_MODIFIABLES = ["titre"] + CHAMPS_TEXTE
RUBRIQUES = [  # (libellé de la rubrique, champ)
    ("1. Pourquoi cette notion ?", "histoire"), ("2. Objectifs pédagogiques", "objectifs_pedagogiques"),
    ("3. Prérequis", "prerequis_texte"), ("4. Cours", "cours_redige"), ("5. Démonstrations", "demonstrations"),
    ("6. À retenir", "a_retenir"), ("9. Sujet d'examen", "sujet_examen"),
    ("10. Simuler pour comprendre", "simuler_pour_comprendre"), ("11. Pour aller plus loin", "pour_aller_plus_loin"),
]
TAILLE_MAX = 400_000
_FENCE = re.compile(r"^\s*(?:`{3,}|~{3,})\s*([\w-]+)", re.M)
_TITRE = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
_CORRIGE = re.compile(r"^(?:#{1,3}\s*|\*\*\s*)(?:corrig|correction|solution)", re.I | re.M)
COURS_COURT = 1500


# --- Contenu, empreinte (contrôle d'écrasement) et sauvegardes ---

def contenu_lecon(lecon: Lecon) -> dict:
    return {
        "champs": {c: getattr(lecon, c) or "" for c in CHAMPS_MODIFIABLES},
        "exercices": [
            {"id": e.id, "enonce": e.enonce, "corrige": e.corrige, "difficulte": e.difficulte, "ordre": e.ordre}
            for e in lecon.exercices.order_by("ordre", "id")
        ],
    }


def etag_de(contenu: dict) -> str:
    return hashlib.sha256(json.dumps(contenu, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:32]


def sauvegarder(lecon: Lecon, request, operation: str, motif: str = "") -> VersionLecon:
    contenu = contenu_lecon(lecon)
    jeton = request.auth
    return VersionLecon.objects.create(
        lecon=lecon, jeton=jeton, jeton_nom=jeton.nom, operation=operation, motif=motif[:300], etag=etag_de(contenu), contenu=contenu,
    )


def analyser_texte(texte: str) -> dict:
    texte = texte or ""
    return {
        "caracteres": len(texte), "vide": not texte.strip(),
        "titres": [f"{m.group(1)} {m.group(2).strip()[:90]}" for m in _TITRE.finditer(texte)],
        "blocs": sorted({m.group(1) for m in _FENCE.finditer(texte)}),
        "images": len(re.findall(r"!\[[^\]]*\]\(", texte)),
        "termes_glossaire": sorted(set(re.findall(r"\[\[([^\]|]+)", texte))),
        "formules": texte.count("$$") // 2 + len(re.findall(r"(?<!\$)\$(?!\$)[^$\n]+\$(?!\$)", texte)),
    }


def etat_lecon(lecon: Lecon) -> dict:
    """Rubriques vides / incomplètes. Les « alertes » sont des indicateurs (heuristiques), pas un verdict pédagogique."""
    exercices = list(lecon.exercices.all())
    rubriques = {libelle: analyser_texte(getattr(lecon, champ)) for libelle, champ in RUBRIQUES}
    nb_termes = lecon.termes_glossaire.count()
    alertes = []
    vides = [lib for lib, a in rubriques.items() if a["vide"]]
    if not exercices:
        vides.append("7. Exercices")
    if nb_termes == 0:
        vides.append("8. Glossaire (aucun terme lié)")
    cours = rubriques["4. Cours"]["caracteres"]
    if cours and cours < COURS_COURT:
        alertes.append(f"Cours court ({cours} car.)")
    sans_corrige = [e.ordre for e in exercices if not (e.corrige or "").strip()]
    if sans_corrige:
        alertes.append(f"Exercices sans corrigé : {sans_corrige}")
    sujet = lecon.sujet_examen or ""
    if sujet.strip() and not _CORRIGE.search(sujet):
        alertes.append("Sujet d'examen sans section « Corrigé »")
    return {
        "rubriques": rubriques, "vides": vides, "alertes": alertes,
        "exercices": {
            "nombre": len(exercices), "sans_corrige": len(sans_corrige),
            "difficultes": {d: sum(1 for e in exercices if e.difficulte == d) for d in ("facile", "moyen", "difficile")},
        },
        "glossaire": {"termes_lies": nb_termes},
    }


def detail_lecon(lecon: Lecon) -> dict:
    contenu = contenu_lecon(lecon)
    notion = lecon.notion
    chap = notion.chapitre
    prog = chap.theme.programme
    return {
        "id": lecon.id, "statut": lecon.statut, "chemin": construire_chemin(notion),
        "notion": {"id": notion.id, "titre": notion.titre, "contenus_officiels": notion.contenus_officiels,
                   "objectifs_officiels": notion.objectifs_officiels, "commentaires_officiels": notion.commentaires_officiels},
        "chapitre": {"id": chap.id, "titre": chap.titre}, "theme": {"id": chap.theme_id, "titre": chap.theme.titre},
        "programme": {"id": prog.id, "libelle": str(prog)},
        "droits_acces": droits_lecon(lecon),  # lecture seule : non modifiable avec ce jeton
        "etag": etag_de(contenu), "modifie_le": lecon.modifie_le.isoformat(),
        **contenu,
        "prerequis_lecons": [{"id": p.id, "titre": p.titre} for p in lecon.prerequis_lecons.all()],
        "videos": [{"id": v.id, "titre": v.titre, "url": v.url, "ordre": v.ordre} for v in lecon.videos.all()],
        "ressources": [{"id": r.id, "titre": r.titre, "url": r.url, "ordre": r.ordre} for r in lecon.ressources.all()],
        "etat": etat_lecon(lecon),
    }


def _ip(request) -> str:
    return (request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", ""))[:45]


class ContenuBase(APIView):
    authentication_classes = [JetonContenuAuthentication]
    permission_classes = [ContenuLecture]
    throttle_classes = [ThrottleJeton]
    action_nom = ""
    detail_journal: dict = {}

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        jeton = getattr(request, "auth", None)
        if jeton is not None and hasattr(jeton, "nom"):
            JournalContenu.objects.create(
                jeton=jeton, jeton_nom=jeton.nom, methode=request.method, chemin=request.path[:200], action=self.action_nom,
                cible=str(kwargs.get("pk", ""))[:60], statut_http=response.status_code, ip=_ip(request), detail=self.detail_journal or {},
            )
        return response

    def lecon_verrouillee(self, pk):
        return Lecon.objects.select_for_update(of=("self",)).select_related("notion__chapitre__theme__programme").get(pk=pk)

    def verifier_etag(self, lecon: Lecon, etag):
        if not etag:
            return Response({"detail": "Champ « etag » obligatoire (celui de la dernière lecture)."}, status=400)
        courant = etag_de(contenu_lecon(lecon))
        if etag != courant:
            return Response(
                {"detail": "La leçon a été modifiée depuis votre lecture : relisez-la avant d'écrire.", "etag_courant": courant}, status=409,
            )
        return None


class MoiView(ContenuBase):
    action_nom = "moi"

    def get(self, request):
        j = request.auth
        return Response({"nom": j.nom, "niveau": j.niveau, "prefixe": j.prefixe, "expire_le": j.expire_le})


class ArbreView(ContenuBase):
    """Programme(s) → thèmes → chapitres → notions, avec l'état de chaque leçon (vide / alertes)."""

    action_nom = "arbre"

    def get(self, request):
        programmes = Programme.objects.select_related("matiere", "niveau", "serie").order_by("matiere__nom", "niveau__ordre", "serie__nom")
        if request.query_params.get("programme"):
            programmes = programmes.filter(pk=request.query_params["programme"])
        if request.query_params.get("matiere"):
            programmes = programmes.filter(matiere__nom__icontains=request.query_params["matiere"])
        seulement_incomplets = request.query_params.get("incomplets") == "1"
        sortie = []
        for p in programmes:
            themes = []
            for t in p.themes.order_by("ordre", "id"):
                chapitres = []
                for c in t.chapitres.order_by("ordre", "id"):
                    notions = []
                    for n in c.notions.order_by("ordre", "id"):
                        lecon = Lecon.objects.filter(notion=n).first()
                        entree = {"id": n.id, "titre": n.titre, "ordre": n.ordre, "lecon": None}
                        if lecon:
                            e = etat_lecon(lecon)
                            entree["lecon"] = {
                                "id": lecon.id, "titre": lecon.titre, "statut": lecon.statut,
                                "tailles": {lib: a["caracteres"] for lib, a in e["rubriques"].items()},
                                "exercices": e["exercices"]["nombre"], "vides": e["vides"], "alertes": e["alertes"],
                            }
                        if seulement_incomplets and lecon and not entree["lecon"]["vides"] and not entree["lecon"]["alertes"]:
                            continue
                        notions.append(entree)
                    if notions or not seulement_incomplets:
                        chapitres.append({"id": c.id, "titre": c.titre, "ordre": c.ordre, "notions": notions})
                if chapitres or not seulement_incomplets:
                    themes.append({"id": t.id, "titre": t.titre, "ordre": t.ordre, "volume_horaire": t.volume_horaire, "chapitres": chapitres})
            sortie.append({"id": p.id, "libelle": str(p), "matiere": p.matiere.nom, "niveau": p.niveau.nom,
                           "serie": p.serie.nom if p.serie_id else None, "themes": themes})
        return Response({"programmes": sortie})


class LeconView(ContenuBase):
    def get_permissions(self):
        return [ContenuEcriture()] if self.request.method == "PATCH" else [ContenuLecture()]

    def get(self, request, pk):
        self.action_nom = "lecon.lire"
        try:
            lecon = Lecon.objects.select_related("notion__chapitre__theme__programme").get(pk=pk)
        except Lecon.DoesNotExist:
            return Response({"detail": "Leçon introuvable."}, status=404)
        return Response(detail_lecon(lecon))

    def patch(self, request, pk):
        self.action_nom = "lecon.modifier"
        donnees = request.data
        champs = donnees.get("champs")
        if not isinstance(champs, dict) or not champs:
            return Response({"detail": "« champs » (objet non vide) obligatoire."}, status=400)
        interdits = sorted(set(champs) - set(CHAMPS_MODIFIABLES))
        if interdits:
            return Response({"detail": f"Champs non modifiables avec ce jeton : {', '.join(interdits)} "
                                       f"(publication, droits d'accès et suppression restent à l'administrateur)."}, status=400)
        for k, v in champs.items():
            if not isinstance(v, str) or len(v) > TAILLE_MAX:
                return Response({"detail": f"« {k} » doit être un texte de {TAILLE_MAX} caractères au plus."}, status=400)
        if "titre" in champs and not champs["titre"].strip():
            return Response({"detail": "Le titre ne peut pas être vide."}, status=400)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return Response({"detail": "Leçon introuvable."}, status=404)
            refus = self.verifier_etag(lecon, donnees.get("etag"))
            if refus:
                return refus
            version = sauvegarder(lecon, request, "lecon.modifier", str(donnees.get("motif", "")))
            for k, v in champs.items():
                setattr(lecon, k, v)
            lecon.save()
            self.detail_journal = {"champs": sorted(champs), "version_avant": version.id}
        lecon.refresh_from_db()
        return Response({"version_sauvegardee": version.id, **detail_lecon(lecon)})


class CreerLeconView(ContenuBase):
    permission_classes = [ContenuEcriture]

    def post(self, request, pk):
        """Crée la leçon (BROUILLON) d'une notion qui n'en a pas. La publication reste à l'administrateur."""
        self.action_nom = "lecon.creer"
        try:
            notion = Notion.objects.get(pk=pk)
        except Notion.DoesNotExist:
            return Response({"detail": "Notion introuvable."}, status=404)
        if Lecon.objects.filter(notion=notion).exists():
            return Response({"detail": "Cette notion a déjà une leçon."}, status=409)
        titre = str(request.data.get("titre") or notion.titre).strip() or notion.titre
        droits = politique_globale()
        lecon = Lecon.objects.create(
            notion=notion, titre=titre, statut=Lecon.Statut.BROUILLON, acces_rubriques=droits, est_gratuit=est_tout_gratuit(droits),
        )
        self.detail_journal = {"lecon": lecon.id}
        return Response(detail_lecon(lecon), status=201)


class ExercicesView(ContenuBase):
    permission_classes = [ContenuEcriture]

    def put(self, request, pk):
        """Crée (sans id) ou met à jour (avec id) des exercices. Rien n'est supprimé."""
        self.action_nom = "exercices.ecrire"
        items = request.data.get("exercices")
        if not isinstance(items, list) or not items:
            return Response({"detail": "« exercices » (liste non vide) obligatoire."}, status=400)
        for i, it in enumerate(items, 1):
            if not isinstance(it, dict):
                return Response({"detail": f"Exercice {i} : objet attendu."}, status=400)
            inconnus = set(it) - {"id", "enonce", "corrige", "difficulte", "ordre"}
            if inconnus:
                return Response({"detail": f"Exercice {i} : champs non autorisés {sorted(inconnus)}."}, status=400)
            if not str(it.get("enonce", "")).strip():
                return Response({"detail": f"Exercice {i} : énoncé obligatoire."}, status=400)
            if it.get("difficulte", "moyen") not in ("facile", "moyen", "difficile"):
                return Response({"detail": f"Exercice {i} : difficulté invalide."}, status=400)
            if len(str(it.get("enonce", ""))) > TAILLE_MAX or len(str(it.get("corrige", ""))) > TAILLE_MAX:
                return Response({"detail": f"Exercice {i} : texte trop long."}, status=400)
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
            except Lecon.DoesNotExist:
                return Response({"detail": "Leçon introuvable."}, status=404)
            refus = self.verifier_etag(lecon, request.data.get("etag"))
            if refus:
                return refus
            existants = {e.id: e for e in lecon.exercices.all()}
            for it in items:
                if "id" in it and it["id"] not in existants:
                    return Response({"detail": f"Exercice id {it['id']} : n'appartient pas à cette leçon."}, status=400)
            version = sauvegarder(lecon, request, "exercices.ecrire", str(request.data.get("motif", "")))
            suivant = max([e.ordre for e in existants.values()] + [0]) + 1
            for it in items:
                if "id" in it:
                    e = existants[it["id"]]
                else:
                    e = Exercice(lecon=lecon, ordre=suivant)
                    suivant += 1
                e.enonce = it["enonce"]
                if "corrige" in it:
                    e.corrige = it["corrige"]
                if "difficulte" in it:
                    e.difficulte = it["difficulte"]
                if "ordre" in it:
                    e.ordre = it["ordre"]
                e.save()
            self.detail_journal = {"nb": len(items), "version_avant": version.id}
        lecon.refresh_from_db()
        return Response({"version_sauvegardee": version.id, **detail_lecon(lecon)})


class VersionsView(ContenuBase):
    def get(self, request, pk):
        self.action_nom = "versions.lister"
        vs = VersionLecon.objects.filter(lecon_id=pk).order_by("-id")[:100]
        return Response({"versions": [
            {"id": v.id, "cree_le": v.cree_le, "par": v.jeton_nom, "operation": v.operation, "motif": v.motif, "etag": v.etag,
             "taille": sum(len(x) for x in v.contenu["champs"].values()), "exercices": len(v.contenu["exercices"])} for v in vs]})


class VersionDetailView(ContenuBase):
    def get(self, request, pk, vid):
        self.action_nom = "versions.lire"
        try:
            v = VersionLecon.objects.get(pk=vid, lecon_id=pk)
        except VersionLecon.DoesNotExist:
            return Response({"detail": "Version introuvable."}, status=404)
        return Response({"id": v.id, "cree_le": v.cree_le, "operation": v.operation, "motif": v.motif, **v.contenu})


class RestaurerView(ContenuBase):
    permission_classes = [ContenuEcriture]

    def post(self, request, pk):
        """Remet la leçon dans l'état d'une version. L'état actuel est d'abord sauvegardé : la restauration est réversible."""
        self.action_nom = "lecon.restaurer"
        with transaction.atomic():
            try:
                lecon = self.lecon_verrouillee(pk)
                v = VersionLecon.objects.get(pk=request.data.get("version"), lecon_id=pk)
            except (Lecon.DoesNotExist, VersionLecon.DoesNotExist, ValueError, TypeError):
                return Response({"detail": "Leçon ou version introuvable."}, status=404)
            refus = self.verifier_etag(lecon, request.data.get("etag"))
            if refus:
                return refus
            avant = sauvegarder(lecon, request, "lecon.restaurer", f"avant restauration de la version {v.id}")
            for k, val in v.contenu["champs"].items():
                if k in CHAMPS_MODIFIABLES:
                    setattr(lecon, k, val)
            lecon.save()
            garde = {e["id"] for e in v.contenu["exercices"]}
            lecon.exercices.exclude(id__in=garde).delete()  # exercices ajoutés après la version restaurée
            for e in v.contenu["exercices"]:
                obj = Exercice.objects.filter(pk=e["id"], lecon=lecon).first() or Exercice(lecon=lecon)
                obj.enonce, obj.corrige, obj.difficulte, obj.ordre = e["enonce"], e["corrige"], e["difficulte"], e["ordre"]
                obj.save()
            self.detail_journal = {"version_restauree": v.id, "version_avant": avant.id}
        lecon.refresh_from_db()
        return Response({"version_sauvegardee": avant.id, **detail_lecon(lecon)})


class GlossaireView(ContenuBase):
    def get_permissions(self):
        return [ContenuEcriture()] if self.request.method == "POST" else [ContenuLecture()]

    def get(self, request):
        self.action_nom = "glossaire.lister"
        qs = TermeGlossaire.objects.select_related("lecon_liee")
        if request.query_params.get("q"):
            qs = qs.filter(terme__icontains=request.query_params["q"])
        if request.query_params.get("lecon"):
            qs = qs.filter(lecon_liee_id=request.query_params["lecon"])
        return Response({"termes": TermeGlossaireSerializer(qs[:500], many=True).data})

    def post(self, request):
        self.action_nom = "glossaire.creer"
        s = TermeGlossaireEcritureSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        terme = s.save()
        self.detail_journal = {"terme": terme.id}
        return Response(TermeGlossaireSerializer(terme).data, status=201)


class GlossaireDetailView(ContenuBase):
    def get_permissions(self):
        return [ContenuEcriture()] if self.request.method == "PATCH" else [ContenuLecture()]

    def get(self, request, pk):
        self.action_nom = "glossaire.lire"
        try:
            return Response(TermeGlossaireSerializer(TermeGlossaire.objects.get(pk=pk)).data)
        except TermeGlossaire.DoesNotExist:
            return Response({"detail": "Terme introuvable."}, status=404)

    def patch(self, request, pk):
        """Modifie un terme ; l'ancienne valeur est conservée dans le journal."""
        self.action_nom = "glossaire.modifier"
        try:
            terme = TermeGlossaire.objects.get(pk=pk)
        except TermeGlossaire.DoesNotExist:
            return Response({"detail": "Terme introuvable."}, status=404)
        avant = {"terme": terme.terme, "definition": terme.definition, "exemple": terme.exemple, "lecon_liee": terme.lecon_liee_id}
        if "slug" in request.data and request.data["slug"] != terme.slug:
            return Response({"detail": "Le slug ne peut pas changer (il est cité dans les cours : [[slug]])."}, status=400)
        s = TermeGlossaireEcritureSerializer(terme, data=request.data, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        self.detail_journal = {"terme": terme.id, "avant": avant}
        return Response(TermeGlossaireSerializer(terme).data)


class JournalView(ContenuBase):
    def get(self, request):
        self.action_nom = "journal.lire"
        n = min(int(request.query_params.get("limite", 50) or 50), 200)
        return Response({"journal": [
            {"id": j.id, "date": j.cree_le, "jeton": j.jeton_nom, "methode": j.methode, "chemin": j.chemin, "action": j.action,
             "statut": j.statut_http, "detail": j.detail} for j in JournalContenu.objects.all()[:n]]})
