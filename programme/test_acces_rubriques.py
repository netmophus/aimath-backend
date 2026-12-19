"""Droits d'accès Gratuit / Premium PAR RUBRIQUE : le serveur ne transmet jamais un contenu verrouillé."""
from datetime import timedelta
from unittest import mock

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from comptes.models import User

from .acces import POLITIQUE_DEFAUT
from .eleve_serializers import scinder_sujet
from .models import Chapitre, Cycle, Exercice, Lecon, Matiere, Niveau, Notion, PolitiqueAcces, Programme, Serie, Theme

SUJET = "## Exercice 1\nÉnoncé du sujet.\n\n## Corrigé\n\n### Exercice 1\nSOLUTION-SECRETE-SUJET"
CHAMPS = dict(
    histoire="H-TXT", objectifs_pedagogiques="OBJ-TXT", prerequis_texte="PRE-TXT", cours_redige="COURS-TXT " * 100,
    demonstrations="DEMO-TXT", a_retenir="RET-TXT", sujet_examen=SUJET, simuler_pour_comprendre="SIM-TXT", pour_aller_plus_loin="PLUS-TXT",
)


class DroitsParRubriqueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        cls.tle = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=7)
        cls.serie = Serie.objects.create(niveau=cls.tle, nom="C")
        cls.matiere = Matiere.objects.create(nom="Physique")
        programme = Programme.objects.create(matiere=cls.matiere, niveau=cls.tle, serie=cls.serie)
        theme = Theme.objects.create(programme=programme, titre="Mécanique")
        cls.chapitre = Chapitre.objects.create(theme=theme, titre="Oscillations")
        kw = dict(password="Motdepasse-2026", prenom="E", nom="L", role=User.Role.ELEVE, statut=User.Statut.ACTIF, niveau=cls.tle, serie=cls.serie)
        today = timezone.localdate()
        cls.libre = User.objects.create_user("+22790000061", **kw)
        cls.abonne = User.objects.create_user("+22790000062", abonnement_actif_jusqu_au=today + timedelta(days=5), **kw)
        cls.expire = User.objects.create_user("+22790000063", abonnement_actif_jusqu_au=today - timedelta(days=1), **kw)
        cls.admin = User.objects.create_user("+22790000064", password="Motdepasse-2026", prenom="A", nom="D", role=User.Role.ADMIN, statut=User.Statut.ACTIF)
        cls.n = 0

    def lecon(self, droits=None, **extra):
        type(self).n += 1
        notion = Notion.objects.create(chapitre=self.chapitre, titre=f"N{self.n}")
        params = dict(notion=notion, titre=f"L{self.n}", statut=Lecon.Statut.PUBLIE, **CHAMPS)
        if droits is not None:
            params["acces_rubriques"] = droits
        params.update(extra)
        lecon = Lecon.objects.create(**params)
        Exercice.objects.create(lecon=lecon, enonce="ENONCE-1", corrige="CORRIGE-SECRET-1", ordre=1)
        Exercice.objects.create(lecon=lecon, enonce="ENONCE-2", corrige="CORRIGE-SECRET-2", ordre=2,
                                acces_corrige="gratuit")
        return lecon

    def get(self, user, lecon):
        c = APIClient(); c.force_authenticate(user)
        return c.get(f"/api/eleve/lecons/{lecon.id}/")

    # Politique commerciale initiale : tout gratuit sauf les corrections.
    def test_politique_commerciale_initiale(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        d = self.get(self.libre, lecon).json()
        for t in ("H-TXT", "OBJ-TXT", "PRE-TXT", "DEMO-TXT", "RET-TXT", "SIM-TXT", "PLUS-TXT"):
            self.assertIn(t, str(d), t)
        self.assertFalse(d["verrouille"])
        self.assertIn("Énoncé du sujet", d["sujet_examen"])
        self.assertNotIn("SOLUTION-SECRETE", str(d))           # correction du sujet : vidée
        self.assertTrue(d["sujet_corrige_verrouille"])
        e1, e2 = d["exercices"]
        self.assertEqual((e1["enonce"], e1["corrige"], e1["corrige_verrouille"]), ("ENONCE-1", "", True))
        self.assertNotIn("CORRIGE-SECRET-1", str(d))
        self.assertEqual((e2["enonce"], e2["corrige"], e2["corrige_verrouille"]), ("ENONCE-2", "CORRIGE-SECRET-2", False))  # exercice 2 réglé gratuit
        self.assertTrue(d["acces"]["sujet_corrige"]["verrouille"])
        self.assertFalse(d["acces"]["cours"]["verrouille"])

    def test_abonne_valide_et_admin_voient_tout(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        d = self.get(self.abonne, lecon).json()
        self.assertIn("SOLUTION-SECRETE-SUJET", d["sujet_examen"])
        self.assertEqual(d["exercices"][0]["corrige"], "CORRIGE-SECRET-1")
        self.assertFalse(any(v["verrouille"] for v in d["acces"].values()))
        from .acces import rubriques_accessibles
        self.assertTrue(all(rubriques_accessibles(self.admin, lecon).values()))   # admin : jamais bridé

    def test_abonnement_expire_redevient_non_abonne(self):
        d = self.get(self.expire, self.lecon(POLITIQUE_DEFAUT)).json()
        self.assertNotIn("SOLUTION-SECRETE", str(d))
        self.assertNotIn("CORRIGE-SECRET-1", str(d))

    def test_rubrique_gratuite_dans_une_lecon_avec_rubriques_premium(self):
        droits = {k: "premium" for k in POLITIQUE_DEFAUT} | {"demonstrations": "gratuit", "exercices_enonces": "gratuit"}
        d = self.get(self.libre, self.lecon(droits)).json()
        self.assertEqual(d["demonstrations"], "DEMO-TXT")
        self.assertEqual(d["exercices"][0]["enonce"], "ENONCE-1")
        self.assertEqual(d["a_retenir"], "")
        self.assertEqual(d["simuler_pour_comprendre"], "")
        self.assertEqual(d["sujet_examen"], "")
        self.assertTrue(d["verrouille"])                         # cours premium : aperçu
        self.assertEqual(d["cours_redige"], ("COURS-TXT " * 100)[:500])
        self.assertNotIn("CORRIGE-SECRET-1", str(d))

    def test_exercice_individuel_premium_malgre_enonces_gratuits(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        Exercice.objects.filter(lecon=lecon, ordre=1).update(acces_enonce="premium")
        e1, _ = self.get(self.libre, lecon).json()["exercices"]
        self.assertEqual((e1["enonce"], e1["corrige"], e1["enonce_verrouille"]), ("", "", True))  # jamais de correction sans énoncé

    def test_correction_gratuite_enonce_gratuit_tout_ouvert(self):
        droits = POLITIQUE_DEFAUT | {"exercices_corrections": "gratuit", "sujet_corrige": "gratuit"}
        d = self.get(self.libre, self.lecon(droits)).json()
        self.assertIn("SOLUTION-SECRETE-SUJET", d["sujet_examen"])
        self.assertEqual(d["exercices"][0]["corrige"], "CORRIGE-SECRET-1")

    def test_lecon_non_publiee_inaccessible(self):
        lecon = self.lecon(POLITIQUE_DEFAUT, statut=Lecon.Statut.BROUILLON)
        self.assertEqual(self.get(self.abonne, lecon).status_code, 404)

    def test_lecon_autre_classe_inaccessible(self):
        autre = User.objects.create_user("+22790000065", password="Motdepasse-2026", prenom="E", nom="L", role=User.Role.ELEVE,
                                         statut=User.Statut.ACTIF, niveau=self.tle, serie=None)
        self.assertEqual(self.get(autre, self.lecon(POLITIQUE_DEFAUT)).status_code, 404)

    # Anciennes leçons (aucun réglage par rubrique) : droits préservés.
    def test_lecon_existante_premium_inchangee(self):
        d = self.get(self.libre, self.lecon(None, est_gratuit=False)).json()
        self.assertTrue(d["verrouille"])
        self.assertEqual((d["histoire"], d["objectifs_pedagogiques"]), ("H-TXT", "OBJ-TXT"))
        self.assertEqual((d["demonstrations"], d["a_retenir"], d["sujet_examen"], d["prerequis_texte"]), ("", "", "", ""))
        self.assertEqual(d["exercices"][0]["enonce"], "")
        self.assertNotIn("CORRIGE-SECRET", str(d))

    def test_lecon_existante_gratuite_inchangee(self):
        d = self.get(self.libre, self.lecon(None, est_gratuit=True)).json()
        self.assertFalse(d["verrouille"])
        self.assertIn("SOLUTION-SECRETE-SUJET", d["sujet_examen"])      # tout gratuit comme avant
        self.assertEqual(d["exercices"][0]["corrige"], "CORRIGE-SECRET-1")

    def test_corrige_integre_au_markdown_variantes_de_titre(self):
        for titre in ("## Corrigé", "### Correction", "## Solutions", "**Corrigé**", "## corrige"):
            enonce, corrige = scinder_sujet(f"Enoncé\n\n{titre}\nSECRET")
            self.assertEqual(enonce.strip(), "Enoncé", titre)
            self.assertIn("SECRET", corrige)
        e, c = scinder_sujet("```\n## Corrigé\n```\nTexte")        # dans un bloc de code : pas un titre
        self.assertIsNone(c)

    def test_glossaire_verrouille_rend_les_termes_non_cliquables(self):
        droits = POLITIQUE_DEFAUT | {"glossaire": "premium"}
        d = self.get(self.libre, self.lecon(droits, demonstrations="Voir [[force|la force]] et [[masse]].")).json()
        self.assertEqual(d["demonstrations"], "Voir la force et masse.")

    # Administration
    def admin_client(self):
        c = APIClient(); c.force_authenticate(self.admin); return c

    def test_admin_modifie_les_droits_d_une_lecon_sans_redeploiement(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        c = self.admin_client()
        r = c.patch(f"/api/admin/lecons/{lecon.id}/", {"acces_rubriques": {"sujet_corrige": "gratuit", "cours": "premium"}}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["acces_rubriques"]["cours"], "premium")
        d = self.get(self.libre, lecon).json()
        self.assertTrue(d["verrouille"])
        self.assertIn("SOLUTION-SECRETE-SUJET", d["sujet_examen"])

    def test_admin_refuse_rubrique_inconnue_ou_valeur_invalide(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        c = self.admin_client()
        self.assertEqual(c.patch(f"/api/admin/lecons/{lecon.id}/", {"acces_rubriques": {"inconnue": "gratuit"}}, format="json").status_code, 400)
        self.assertEqual(c.patch(f"/api/admin/lecons/{lecon.id}/", {"acces_rubriques": {"cours": "offert"}}, format="json").status_code, 400)

    def test_eleve_ne_peut_pas_modifier_les_droits(self):
        c = APIClient(); c.force_authenticate(self.libre)
        for url, m in (("/api/admin/acces/appliquer/", "post"), ("/api/admin/acces/politique/", "put")):
            self.assertEqual(getattr(c, m)(url, {}, format="json").status_code, 403)

    def test_exercice_acces_individuel_via_admin(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        ex = lecon.exercices.get(ordre=1)
        c = self.admin_client()
        r = c.patch(f"/api/admin/lecons/{lecon.id}/", {"exercices": [
            {"id": ex.id, "enonce": ex.enonce, "corrige": ex.corrige, "difficulte": "moyen", "ordre": 1, "acces_corrige": "gratuit"},
            {"id": lecon.exercices.get(ordre=2).id, "enonce": "ENONCE-2", "corrige": "CORRIGE-SECRET-2", "difficulte": "moyen", "ordre": 2, "acces_corrige": "premium"},
        ]}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        e1, e2 = self.get(self.libre, lecon).json()["exercices"]
        self.assertEqual((e1["corrige"], e2["corrige"]), ("CORRIGE-SECRET-1", ""))

    def test_application_en_masse_par_portee(self):
        a, b = self.lecon(None, est_gratuit=True), self.lecon(None, est_gratuit=False)
        c = self.admin_client()
        r = c.post("/api/admin/acces/appliquer/", {"portee": "matiere", "ids": [self.matiere.id], "politique": "defaut"}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["lecons_modifiees"], Lecon.objects.filter(notion__chapitre__theme__programme__matiere=self.matiere).count())
        for lecon in (a, b):
            lecon.refresh_from_db()
            self.assertEqual(lecon.acces_rubriques, POLITIQUE_DEFAUT)
        r = c.post("/api/admin/acces/appliquer/", {"portee": "lecon", "ids": [a.id], "politique": "tout_premium", "reinitialiser_exercices": True}, format="json")
        self.assertEqual(r.json()["lecons_modifiees"], 1)
        a.refresh_from_db(); b.refresh_from_db()
        self.assertTrue(all(v == "premium" for v in a.acces_rubriques.values()))
        self.assertFalse(a.est_gratuit)
        self.assertEqual(b.acces_rubriques, POLITIQUE_DEFAUT)
        self.assertEqual(a.exercices.get(ordre=2).acces_corrige, "herite")
        r = c.post("/api/admin/acces/appliquer/", {"portee": "classe", "niveau": self.tle.id, "serie": self.serie.id, "politique": "tout_gratuit"}, format="json")
        self.assertGreaterEqual(r.json()["lecons_modifiees"], 2)
        self.assertEqual(c.post("/api/admin/acces/appliquer/", {"portee": "matiere", "politique": "defaut"}, format="json").status_code, 400)

    def test_politique_par_defaut_modifiable_et_appliquee_aux_nouvelles_lecons(self):
        c = self.admin_client()
        r = c.put("/api/admin/acces/politique/", {"rubriques": {"sujet_corrige": "gratuit", "simuler": "premium"}}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(PolitiqueAcces.objects.count(), 1)
        notion = Notion.objects.create(chapitre=self.chapitre, titre="Nouvelle")
        r = c.post("/api/admin/lecons/", {"notion": notion.id, "titre": "Nouvelle"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        droits = r.json()["acces_rubriques"]
        self.assertEqual((droits["sujet_corrige"], droits["simuler"], droits["exercices_corrections"]), ("gratuit", "premium", "premium"))

    def test_nouvelle_lecon_suit_la_politique_commerciale_initiale(self):
        notion = Notion.objects.create(chapitre=self.chapitre, titre="Neuve")
        r = self.admin_client().post("/api/admin/lecons/", {"notion": notion.id, "titre": "Neuve"}, format="json")
        self.assertEqual(r.json()["acces_rubriques"], POLITIQUE_DEFAUT)

    def test_ancien_champ_est_gratuit_reste_compatible(self):
        lecon = self.lecon(POLITIQUE_DEFAUT)
        r = self.admin_client().patch(f"/api/admin/lecons/{lecon.id}/", {"est_gratuit": False}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(self.get(self.libre, lecon).json()["verrouille"])

    def test_liste_programme_expose_le_niveau_d_acces(self):
        self.lecon(POLITIQUE_DEFAUT)
        c = APIClient(); c.force_authenticate(self.libre)
        pid = Programme.objects.get(matiere=self.matiere).id
        notions = [n for t in c.get(f"/api/eleve/programmes/{pid}/").json()["themes"] for ch in t["chapitres"] for n in ch["notions"] if n["a_lecon_publiee"]]
        self.assertTrue(notions)
        self.assertEqual({n["lecon_acces"] for n in notions}, {"mixte"})
