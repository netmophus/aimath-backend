"""Chargement progressif : résumé, rubrique, énoncé et correction se plient aux MÊMES droits que l'endpoint complet."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from comptes.models import User

from .acces import POLITIQUE_DEFAUT
from .eleve_rubriques import meta_exercice
from .models import Chapitre, Cycle, Exercice, Lecon, Matiere, Niveau, Notion, Programme, Serie, TermeGlossaire, Theme

SUJET = "## Exercice 1\nÉnoncé du sujet.\n\n## Corrigé\n\n### Exercice 1\nSOLUTION-SECRETE-SUJET"
ENONCE = ("### Résoudre $15x+12y=3$\n\n**Niveau :** moyen — **Durée indicative :** 30 minutes — **Barème indicatif :** 10 points\n\n"
          "**Compétences évaluées :** Bézout ; Gauss.\n\nTexte ENONCE-1.")
CHAMPS = dict(
    histoire="H-TXT [[pgcd|PGCD]]", objectifs_pedagogiques="OBJ-TXT", prerequis_texte="PRE-TXT", cours_redige="COURS-TXT " * 100,
    demonstrations="DEMO-TXT", a_retenir="RET-TXT", sujet_examen=SUJET, simuler_pour_comprendre="SIM-TXT", pour_aller_plus_loin="PLUS-TXT",
)


class ChargementProgressifTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        cls.tle = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=7)
        cls.serie = Serie.objects.create(niveau=cls.tle, nom="C")
        cls.autre_serie = Serie.objects.create(niveau=cls.tle, nom="D")
        matiere = Matiere.objects.create(nom="Maths")
        programme = Programme.objects.create(matiere=matiere, niveau=cls.tle, serie=cls.serie)
        theme = Theme.objects.create(programme=programme, titre="Arithmétique")
        cls.chapitre = Chapitre.objects.create(theme=theme, titre="PGCD")
        kw = dict(password="Motdepasse-2026", prenom="E", nom="L", role=User.Role.ELEVE, statut=User.Statut.ACTIF, niveau=cls.tle, serie=cls.serie)
        today = timezone.localdate()
        cls.libre = User.objects.create_user("+22790000071", **kw)
        cls.abonne = User.objects.create_user("+22790000072", abonnement_actif_jusqu_au=today + timedelta(days=5), **kw)
        cls.autre = User.objects.create_user("+22790000073", **{**kw, "serie": cls.autre_serie})
        notion = Notion.objects.create(chapitre=cls.chapitre, titre="N1")
        cls.lecon = Lecon.objects.create(notion=notion, titre="L1", statut=Lecon.Statut.PUBLIE, acces_rubriques=POLITIQUE_DEFAUT, **CHAMPS)
        cls.e1 = Exercice.objects.create(lecon=cls.lecon, enonce=ENONCE, corrige="CORRIGE-SECRET-1", ordre=1, difficulte="moyen")
        cls.e2 = Exercice.objects.create(lecon=cls.lecon, enonce="ENONCE-2", corrige="CORRIGE-SECRET-2", ordre=2, acces_corrige="gratuit")

    def get(self, user, chemin):
        c = APIClient(); c.force_authenticate(user)
        return c.get(f"/api/eleve/lecons/{self.lecon.id}/{chemin}")

    def test_resume_sans_aucun_texte_de_rubrique(self):
        r = self.get(self.libre, "resume/")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        corps = str(d)
        for t in ("COURS-TXT", "DEMO-TXT", "RET-TXT", "PRE-TXT", "SIM-TXT", "PLUS-TXT", "SOLUTION-SECRETE", "CORRIGE-SECRET", "ENONCE-1"):
            self.assertNotIn(t, corps, t)
        self.assertEqual(d["objectifs_pedagogiques"], "OBJ-TXT")
        self.assertTrue(all(d["presence"][k] for k in ("pourquoi", "cours", "demonstrations", "examen")))
        self.assertEqual(d["exercices"][0]["titre"], "Résoudre $15x+12y=3$")
        self.assertEqual(d["exercices"][0]["duree"], "30 minutes")
        self.assertEqual(d["exercices"][0]["competences"], "Bézout ; Gauss.")
        self.assertTrue(d["exercices"][0]["corrige_verrouille"])
        self.assertFalse(d["exercices"][1]["corrige_verrouille"])
        self.assertEqual(r["Cache-Control"], "private, no-store")

    def test_rubrique_donne_le_texte_et_respecte_le_verrou(self):
        d = self.get(self.libre, "rubriques/demonstrations/").json()
        self.assertEqual((d["contenu"], d["verrouille"]), ("DEMO-TXT", False))
        # Sujet : l'énoncé seul tant que la correction est verrouillée (politique initiale)
        e = self.get(self.libre, "rubriques/examen/").json()
        self.assertIn("Énoncé du sujet", e["contenu"])
        self.assertNotIn("SOLUTION-SECRETE", str(e))
        self.assertTrue(e["sujet_corrige_verrouille"])
        e2 = self.get(self.abonne, "rubriques/examen/").json()
        self.assertIn("SOLUTION-SECRETE-SUJET", e2["contenu"])
        # Marqueurs de glossaire conservés quand le glossaire est accessible
        self.assertIn("[[pgcd|PGCD]]", self.get(self.libre, "rubriques/pourquoi/").json()["contenu"])

    def test_rubrique_premium_non_transmise_a_un_eleve_non_abonne(self):
        Lecon.objects.filter(pk=self.lecon.pk).update(acces_rubriques={**POLITIQUE_DEFAUT, "demonstrations": "premium", "cours": "premium", "glossaire": "premium"})
        d = self.get(self.libre, "rubriques/demonstrations/").json()
        self.assertEqual((d["contenu"], d["verrouille"]), ("", True))
        c = self.get(self.libre, "rubriques/cours/").json()
        self.assertTrue(c["verrouille"])
        self.assertLessEqual(len(c["contenu"]), 500)          # aperçu seulement
        self.assertEqual(self.get(self.libre, "rubriques/pourquoi/").json()["contenu"], "H-TXT PGCD")  # glossaire verrouillé
        self.assertNotIn("DEMO-TXT", str(self.get(self.libre, "resume/").json()))
        self.assertEqual(self.get(self.abonne, "rubriques/demonstrations/").json()["contenu"], "DEMO-TXT")

    def test_enonce_et_correction_par_exercice(self):
        e = self.get(self.libre, f"exercices/{self.e1.id}/").json()
        self.assertIn("ENONCE-1", e["enonce"])
        self.assertNotIn("CORRIGE-SECRET", str(e))
        refus = self.get(self.libre, f"exercices/{self.e1.id}/corrige/")
        self.assertEqual(refus.status_code, 403)
        self.assertNotIn("CORRIGE-SECRET", refus.content.decode())
        self.assertEqual(self.get(self.libre, f"exercices/{self.e2.id}/corrige/").json()["corrige"], "CORRIGE-SECRET-2")  # réglage individuel gratuit
        self.assertEqual(self.get(self.abonne, f"exercices/{self.e1.id}/corrige/").json()["corrige"], "CORRIGE-SECRET-1")

    def test_exercices_premium_non_transmis(self):
        Lecon.objects.filter(pk=self.lecon.pk).update(acces_rubriques={**POLITIQUE_DEFAUT, "exercices_enonces": "premium"})
        d = self.get(self.libre, "resume/").json()
        self.assertTrue(all(x["enonce_verrouille"] and x["titre"] == "" for x in d["exercices"]))
        self.assertEqual(self.get(self.libre, f"exercices/{self.e1.id}/").json()["enonce"], "")
        self.assertEqual(self.get(self.libre, f"exercices/{self.e1.id}/corrige/").status_code, 403)

    def test_perimetre_classe_et_publication(self):
        self.assertEqual(self.get(self.autre, "resume/").status_code, 404)        # autre série
        self.assertEqual(self.get(self.autre, "rubriques/cours/").status_code, 404)
        self.assertEqual(self.get(self.libre, "rubriques/inconnue/").status_code, 404)
        self.assertEqual(self.get(self.libre, "exercices/999999/").status_code, 404)
        Lecon.objects.filter(pk=self.lecon.pk).update(statut=Lecon.Statut.BROUILLON)
        self.assertEqual(self.get(self.libre, "resume/").status_code, 404)
        self.assertEqual(APIClient().get(f"/api/eleve/lecons/{self.lecon.id}/resume/").status_code, 401)

    def test_meta_exercice_sans_format_riche(self):
        self.assertEqual(meta_exercice("### Exercice : Calcul du PGCD\n\nOn considère."), {"titre": "Calcul du PGCD", "duree": "", "competences": ""})
        self.assertEqual(meta_exercice("Pas de titre")["titre"], "")

    def test_catalogue_glossaire_termes_lies_et_cites_sans_definition_complete(self):
        TermeGlossaire.objects.create(
            terme="PGCD", slug="pgcd", definition="**Définition.** DEFINITION-LONGUE-SECRETE-PAS-TRANSMISE.\n\n**En clair.** Le plus grand diviseur commun, une phrase.\n\n**Notation.** autre")
        TermeGlossaire.objects.create(terme="Lié", slug="lie", definition="Définition liée.", lecon_liee=self.lecon)
        TermeGlossaire.objects.create(terme="Étranger", slug="etranger", definition="Non cité, non lié.")
        r = self.get(self.libre, "glossaire/")
        self.assertEqual(r.status_code, 200)
        termes = {t["slug"]: t for t in r.json()["termes"]}
        self.assertEqual(set(termes), {"pgcd", "lie"})  # pgcd cité dans l'histoire, lie rattaché, étranger absent
        self.assertEqual(termes["pgcd"]["court"], "Le plus grand diviseur commun, une phrase.")
        self.assertFalse(termes["pgcd"]["propre"])
        self.assertTrue(termes["lie"]["propre"])
        self.assertNotIn("DEFINITION-LONGUE", str(r.json()))
        self.assertEqual(self.get(self.libre, "resume/").json()["glossaire_nb"], 2)

    def test_catalogue_glossaire_perimetre_de_classe(self):
        self.assertEqual(self.get(self.autre, "glossaire/").status_code, 404)
