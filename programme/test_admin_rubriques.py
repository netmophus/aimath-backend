"""Administration pédagogique : chargement progressif, sauvegarde ciblée, contrôle d'écrasement, historique."""
from django.test import TestCase
from rest_framework.test import APIClient

from comptes.models import User

from .models import Chapitre, Cycle, Exercice, Lecon, Matiere, Niveau, Notion, Programme, Serie, Theme
from .models_contenu import VersionLecon

COURS = "## A\nTexte $x^2$\n\n## B\nSuite\n" * 50


class AdminRubriquesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        tle = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=7)
        serie = Serie.objects.create(niveau=tle, nom="C")
        prog = Programme.objects.create(matiere=Matiere.objects.create(nom="Maths"), niveau=tle, serie=serie)
        chap = Chapitre.objects.create(theme=Theme.objects.create(programme=prog, titre="T"), titre="C")
        notion = Notion.objects.create(chapitre=chap, titre="N")
        cls.lecon = Lecon.objects.create(notion=notion, titre="Leçon", cours_redige=COURS, histoire="H", statut="publie")
        cls.e1 = Exercice.objects.create(lecon=cls.lecon, enonce="## Exercice 1 — $x$\nCalcule.", corrige="Corr1", difficulte="facile", ordre=1)
        cls.e2 = Exercice.objects.create(lecon=cls.lecon, enonce="Deuxième", corrige="Corr2", difficulte="difficile", ordre=2, acces_corrige="premium")
        cls.admin = User.objects.create_user("+22790000071", password="Motdepasse-2026", prenom="A", nom="D", role=User.Role.ADMIN, statut=User.Statut.ACTIF)
        cls.eleve = User.objects.create_user("+22790000072", password="Motdepasse-2026", prenom="E", nom="L", role=User.Role.ELEVE, statut=User.Statut.ACTIF)

    def setUp(self):
        self.c = APIClient()
        self.c.force_authenticate(self.admin)
        self.base = f"/api/admin/lecons/{self.lecon.id}"

    def test_reserve_aux_admins(self):
        e = APIClient()
        self.assertEqual(e.get(f"{self.base}/resume/").status_code, 401)
        e.force_authenticate(self.eleve)
        self.assertEqual(e.get(f"{self.base}/resume/").status_code, 403)
        self.assertEqual(e.put(f"{self.base}/rubriques/histoire/", {"contenu": "x", "etag": "y"}, format="json").status_code, 403)

    def test_resume_leger_sans_texte(self):
        r = self.c.get(f"{self.base}/resume/")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertNotIn("cours_redige", d)
        self.assertLess(len(r.content), 5000)
        cours = next(x for x in d["rubriques"] if x["champ"] == "cours_redige")
        self.assertEqual(cours["caracteres"], len(COURS))
        self.assertEqual([x["difficulte"] for x in d["exercices"]], ["facile", "difficile"])
        self.assertEqual(d["exercices"][0]["titre"], "Exercice 1 — x")
        self.assertNotIn("enonce", d["exercices"][0])
        self.assertIn("etag", d["meta"])

    def test_lecture_rubrique_et_inconnue(self):
        d = self.c.get(f"{self.base}/rubriques/cours_redige/").json()
        self.assertEqual(d["contenu"], COURS)
        self.assertEqual(self.c.get(f"{self.base}/rubriques/titre/").status_code, 404)
        self.assertEqual(self.c.get(f"{self.base}/rubriques/est_gratuit/").status_code, 404)

    def test_enregistrement_rubrique_avec_historique(self):
        etag = self.c.get(f"{self.base}/rubriques/histoire/").json()["etag"]
        r = self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": "H nouveau", "etag": etag}, format="json")
        self.assertEqual(r.status_code, 200)
        self.lecon.refresh_from_db()
        self.assertEqual(self.lecon.histoire, "H nouveau")
        self.assertEqual(self.lecon.cours_redige, COURS)  # les autres rubriques sont intactes
        v = VersionLecon.objects.get(lecon=self.lecon)
        self.assertEqual(v.contenu["champs"]["histoire"], "H")  # copie AVANT modification
        self.assertTrue(v.jeton_nom.startswith("admin"))
        self.assertNotEqual(r.json()["etag"], etag)

    def test_ecrasement_concurrent_refuse(self):
        etag = self.c.get(f"{self.base}/rubriques/histoire/").json()["etag"]
        self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": "Version A", "etag": etag}, format="json")
        r = self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": "Version B", "etag": etag}, format="json")
        self.assertEqual(r.status_code, 409)
        self.assertIn("etag_courant", r.json())
        self.lecon.refresh_from_db()
        self.assertEqual(self.lecon.histoire, "Version A")
        # avec l'etag courant (choix explicite d'écraser), l'écriture passe
        r = self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": "Version B", "etag": r.json()["etag_courant"]}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_validations(self):
        self.assertEqual(self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": "x"}, format="json").status_code, 400)
        self.assertEqual(self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": 3, "etag": "a"}, format="json").status_code, 400)

    def test_contenu_inchange_ne_cree_pas_de_version(self):
        etag = self.c.get(f"{self.base}/rubriques/histoire/").json()["etag"]
        self.assertEqual(self.c.put(f"{self.base}/rubriques/histoire/", {"contenu": "H", "etag": etag}, format="json").status_code, 200)
        self.assertEqual(VersionLecon.objects.count(), 0)

    def test_exercice_lecture_modification_conflit(self):
        d = self.c.get(f"{self.base}/exercices/{self.e1.id}/").json()
        self.assertEqual(d["corrige"], "Corr1")
        corps = {"enonce": "Nouvel énoncé", "corrige": "Nouveau", "difficulte": "moyen", "acces_enonce": "herite", "acces_corrige": "herite", "etag": d["etag"]}
        self.assertEqual(self.c.put(f"{self.base}/exercices/{self.e1.id}/", corps, format="json").status_code, 200)
        self.e1.refresh_from_db()
        self.assertEqual((self.e1.enonce, self.e1.corrige, self.e1.difficulte), ("Nouvel énoncé", "Nouveau", "moyen"))
        self.assertEqual(self.c.put(f"{self.base}/exercices/{self.e1.id}/", corps, format="json").status_code, 409)
        # un exercice d'une autre leçon est introuvable par cette route
        self.assertEqual(self.c.get(f"/api/admin/lecons/999999/exercices/{self.e1.id}/").status_code, 404)

    def test_exercice_creation_suppression_ordre(self):
        r = self.c.post(f"{self.base}/exercices/", {"enonce": "Trois", "corrige": "", "difficulte": "facile"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["ordre"], 3)
        ids = [self.e2.id, r.json()["id"], self.e1.id]
        r2 = self.c.post(f"{self.base}/exercices/ordre/", {"ids": ids}, format="json")
        self.assertEqual([x["id"] for x in r2.json()], ids)
        self.assertEqual(self.c.post(f"{self.base}/exercices/ordre/", {"ids": ids[:2]}, format="json").status_code, 400)
        e = self.c.get(f"{self.base}/exercices/{self.e2.id}/").json()
        self.assertEqual(self.c.delete(f"{self.base}/exercices/{self.e2.id}/?etag=faux").status_code, 409)
        self.assertEqual(self.c.delete(f"{self.base}/exercices/{self.e2.id}/?etag={e['etag']}").status_code, 204)
        self.assertEqual(Exercice.objects.filter(lecon=self.lecon).count(), 2)
        # l'exercice supprimé reste dans l'historique
        self.assertTrue(any(any(x["id"] == self.e2.id for x in v.contenu["exercices"]) for v in VersionLecon.objects.filter(operation="admin:exercice-suppression")))

    def test_meta_titre_droits_sans_toucher_au_texte(self):
        meta = self.c.get(f"{self.base}/resume/").json()["meta"]
        r = self.c.put(f"{self.base}/meta/", {"titre": "Nouveau titre", "etag": meta["etag"]}, format="json")
        self.assertEqual(r.status_code, 200)
        self.lecon.refresh_from_db()
        self.assertEqual(self.lecon.titre, "Nouveau titre")
        self.assertEqual(self.lecon.cours_redige, COURS)
        self.assertEqual(Exercice.objects.filter(lecon=self.lecon).count(), 2)  # une mise à jour partielle ne supprime rien
        self.assertEqual(self.c.put(f"{self.base}/meta/", {"titre": "X", "etag": meta["etag"]}, format="json").status_code, 409)

    def test_droits_inchanges_si_non_fournis(self):
        avant = self.c.get(f"{self.base}/resume/").json()["acces_rubriques"]
        etag = self.c.get(f"{self.base}/resume/").json()["meta"]["etag"]
        self.c.put(f"{self.base}/meta/", {"titre": "Autre", "etag": etag}, format="json")
        self.assertEqual(self.c.get(f"{self.base}/resume/").json()["acces_rubriques"], avant)
