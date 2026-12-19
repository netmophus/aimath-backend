"""API de service « contenus pédagogiques » : isolation, niveaux, sauvegardes, écrasements, restauration, révocation."""
from rest_framework.test import APIClient

from django.test import TestCase

from comptes.models import User

from .models import Chapitre, Cycle, Exercice, Lecon, Matiere, Niveau, Notion, Programme, Serie, TermeGlossaire, Theme
from .models_contenu import JetonContenu, JournalContenu, VersionLecon


def client(jeton: str | None = None) -> APIClient:
    c = APIClient()
    if jeton:
        c.credentials(HTTP_X_CONTENU_TOKEN=jeton)
    return c


class ContenuApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        tle = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=7)
        serie = Serie.objects.create(niveau=tle, nom="C")
        cls.programme = Programme.objects.create(matiere=Matiere.objects.create(nom="Mathématiques"), niveau=tle, serie=serie)
        theme = Theme.objects.create(programme=cls.programme, titre="Calculs", ordre=1)
        chapitre = Chapitre.objects.create(theme=theme, titre="Arithmétique")
        cls.notion = Notion.objects.create(chapitre=chapitre, titre="Entiers relatifs et congruences", contenus_officiels="ℤ, congruences")
        cls.notion2 = Notion.objects.create(chapitre=chapitre, titre="PGCD et PPCM")
        cls.lecon = Lecon.objects.create(
            notion=cls.notion, titre="Entiers relatifs", statut=Lecon.Statut.PUBLIE, cours_redige="Cours initial " * 30,
            sujet_examen="Énoncé\n\n## Corrigé\nSolution",
        )
        Exercice.objects.create(lecon=cls.lecon, enonce="Ex 1", corrige="", ordre=1)
        cls.admin = User.objects.create_user("+22790000071", password="Motdepasse-2026", prenom="A", nom="D", role=User.Role.ADMIN, statut=User.Statut.ACTIF)
        cls.eleve = User.objects.create_user("+22790000072", password="Motdepasse-2026", prenom="E", nom="L", role=User.Role.ELEVE, statut=User.Statut.ACTIF)
        cls.jeton_l, cls.clair_l = JetonContenu.generer("lecteur", "lecture")
        cls.jeton_e, cls.clair_e = JetonContenu.generer("rédacteur", "ecriture")

    def ecrivain(self):
        return client(self.clair_e)

    def etag(self):
        return client(self.clair_e).get(f"/api/contenu/lecons/{self.lecon.id}/").json()["etag"]

    # --- jetons ---
    def test_jeton_jamais_stocke_en_clair(self):
        self.assertNotIn(self.clair_e, JetonContenu.objects.get(pk=self.jeton_e.pk).empreinte)
        self.assertEqual(len(self.jeton_e.empreinte), 64)
        self.assertTrue(self.clair_e.startswith(self.jeton_e.prefixe))

    def test_sans_jeton_ou_jeton_faux_refuse(self):
        self.assertEqual(client().get("/api/contenu/moi/").status_code, 401)
        self.assertEqual(client("fct_faux").get("/api/contenu/moi/").status_code, 401)

    def test_deux_niveaux(self):
        self.assertEqual(client(self.clair_l).get(f"/api/contenu/lecons/{self.lecon.id}/").status_code, 200)
        r = client(self.clair_l).patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "x"}, "etag": "z"}, format="json")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(client(self.clair_l).post("/api/contenu/glossaire/", {"terme": "a", "definition": "b"}, format="json").status_code, 403)
        self.assertEqual(client(self.clair_l).post(f"/api/contenu/notions/{self.notion2.id}/lecon/", {}, format="json").status_code, 403)

    def test_revocation_immediate(self):
        c = client(self.clair_e)
        self.assertEqual(c.get("/api/contenu/moi/").status_code, 200)
        a = client(); a.force_authenticate(self.admin)
        self.assertEqual(a.post(f"/api/admin/jetons-contenu/{self.jeton_e.id}/revoquer/").status_code, 200)
        self.assertEqual(c.get("/api/contenu/moi/").status_code, 401)

    def test_jeton_expire_refuse(self):
        from datetime import timedelta
        from django.utils import timezone
        j, clair = JetonContenu.generer("temp", "lecture", expire_le=timezone.now() - timedelta(minutes=1))
        self.assertEqual(client(clair).get("/api/contenu/moi/").status_code, 401)

    # --- isolation : le jeton n'ouvre rien d'autre ---
    def test_jeton_inutilisable_hors_api_contenu(self):
        c = client(self.clair_e)
        for url in ("/api/admin/lecons/", "/api/admin/nita/resume/", "/api/auth/me/", "/api/admin/acces/rubriques/",
                    "/api/admin/jetons-contenu/", "/api/eleve/mes-lecons/", "/api/vendeur/"):
            self.assertIn(c.get(url).status_code, (401, 403, 404), url)
        self.assertIn(c.post("/api/admin/acces/appliquer/", {}, format="json").status_code, (401, 403))
        self.assertIn(c.post("/api/nita/callback/", {}, format="json").status_code, (200, 401, 403, 404, 405))

    def test_api_contenu_n_expose_aucune_donnee_personnelle(self):
        textes = str(client(self.clair_e).get("/api/contenu/arbre/").json()) + str(client(self.clair_e).get(f"/api/contenu/lecons/{self.lecon.id}/").json())
        self.assertNotIn("+2279000007", textes)
        self.assertNotIn("Motdepasse", textes)

    def test_un_compte_utilisateur_ne_passe_pas_par_la_porte_des_jetons(self):
        c = APIClient(); c.force_authenticate(self.admin)
        self.assertEqual(c.get("/api/contenu/moi/").status_code, 403)  # un admin n'est pas un jeton

    def test_gestion_des_jetons_reservee_a_l_admin(self):
        e = client(); e.force_authenticate(self.eleve)
        self.assertEqual(e.get("/api/admin/jetons-contenu/").status_code, 403)
        a = client(); a.force_authenticate(self.admin)
        r = a.post("/api/admin/jetons-contenu/", {"nom": "poste", "niveau": "lecture"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertTrue(r.json()["jeton"].startswith("fct_"))
        liste = a.get("/api/admin/jetons-contenu/").json()
        self.assertNotIn(r.json()["jeton"], str(liste))                   # le clair n'est jamais relisible
        self.assertEqual(client(r.json()["jeton"]).get("/api/contenu/moi/").status_code, 200)

    # --- lecture ---
    def test_arbre_et_etat_des_rubriques(self):
        arbre = client(self.clair_l).get("/api/contenu/arbre/").json()["programmes"][0]
        notions = arbre["themes"][0]["chapitres"][0]["notions"]
        assert notions[0]["lecon"]["id"] == self.lecon.id
        self.assertIsNone(notions[1]["lecon"])
        self.assertIn("1. Pourquoi cette notion ?", notions[0]["lecon"]["vides"])
        incomplets = client(self.clair_l).get("/api/contenu/arbre/?incomplets=1").json()["programmes"][0]
        self.assertTrue(incomplets["themes"])

    def test_lecture_integrale_d_une_lecon_non_publiee(self):
        brouillon = Lecon.objects.create(notion=self.notion2, titre="Brouillon", statut=Lecon.Statut.BROUILLON, cours_redige="secret pedagogique")
        d = client(self.clair_l).get(f"/api/contenu/lecons/{brouillon.id}/").json()
        self.assertEqual(d["champs"]["cours_redige"], "secret pedagogique")
        self.assertIn("droits_acces", d)
        self.assertIn("Exercices sans corrigé", " ".join(client(self.clair_l).get(f"/api/contenu/lecons/{self.lecon.id}/").json()["etat"]["alertes"]))

    # --- écriture ---
    def test_modification_sauvegarde_la_version_precedente(self):
        etag = self.etag()
        r = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "Nouvelle histoire"}, "etag": etag, "motif": "premier jet"}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.lecon.refresh_from_db()
        self.assertEqual(self.lecon.histoire, "Nouvelle histoire")
        v = VersionLecon.objects.get(pk=r.json()["version_sauvegardee"])
        self.assertEqual(v.contenu["champs"]["histoire"], "")
        self.assertEqual(v.motif, "premier jet")
        self.assertEqual(v.jeton_nom, "rédacteur")

    def test_champs_sensibles_interdits(self):
        etag = self.etag()
        for champ in ("statut", "est_gratuit", "acces_rubriques", "notion", "id"):
            r = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {champ: "publie"}, "etag": etag}, format="json")
            self.assertEqual(r.status_code, 400, champ)
        self.lecon.refresh_from_db()
        self.assertEqual(self.lecon.statut, Lecon.Statut.PUBLIE)

    def test_aucune_route_de_suppression_ni_de_publication(self):
        c = self.ecrivain()
        self.assertEqual(c.delete(f"/api/contenu/lecons/{self.lecon.id}/").status_code, 405)
        self.assertEqual(c.post(f"/api/contenu/lecons/{self.lecon.id}/publier/").status_code, 404)
        self.assertTrue(Lecon.objects.filter(pk=self.lecon.id).exists())

    def test_protection_contre_l_ecrasement_concurrent(self):
        etag = self.etag()
        ok = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "A"}, "etag": etag}, format="json")
        self.assertEqual(ok.status_code, 200)
        perime = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "B"}, "etag": etag}, format="json")
        self.assertEqual(perime.status_code, 409)
        self.assertIn("etag_courant", perime.json())
        self.lecon.refresh_from_db()
        self.assertEqual(self.lecon.histoire, "A")
        self.assertEqual(self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "C"}}, format="json").status_code, 400)

    def test_modification_faite_par_l_admin_ne_peut_pas_etre_ecrasee(self):
        etag = self.etag()
        Lecon.objects.filter(pk=self.lecon.id).update(cours_redige="Modifié dans l'admin")
        r = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "x"}, "etag": etag}, format="json")
        self.assertEqual(r.status_code, 409)

    def test_restauration_d_une_version(self):
        etag = self.etag()
        r1 = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"cours_redige": "Remplacé"}, "etag": etag}, format="json")
        avant = r1.json()["version_sauvegardee"]
        r2 = self.ecrivain().post(f"/api/contenu/lecons/{self.lecon.id}/restaurer/", {"version": avant, "etag": r1.json()["etag"]}, format="json")
        self.assertEqual(r2.status_code, 200, r2.content)
        self.lecon.refresh_from_db()
        self.assertTrue(self.lecon.cours_redige.startswith("Cours initial"))
        # la restauration est elle-même réversible
        self.assertEqual(VersionLecon.objects.get(pk=r2.json()["version_sauvegardee"]).contenu["champs"]["cours_redige"], "Remplacé")
        versions = client(self.clair_l).get(f"/api/contenu/lecons/{self.lecon.id}/versions/").json()["versions"]
        self.assertEqual(len(versions), 2)

    def test_exercices_ajout_et_modification_sans_suppression(self):
        d = client(self.clair_e).get(f"/api/contenu/lecons/{self.lecon.id}/").json()
        ex1 = d["exercices"][0]["id"]
        r = self.ecrivain().put(f"/api/contenu/lecons/{self.lecon.id}/exercices/", {"etag": d["etag"], "exercices": [
            {"id": ex1, "enonce": "Ex 1", "corrige": "Corrigé 1", "difficulte": "facile"},
            {"enonce": "Ex 2", "corrige": "Corrigé 2", "difficulte": "difficile"},
        ]}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(self.lecon.exercices.count(), 2)
        self.assertEqual(self.lecon.exercices.get(pk=ex1).corrige, "Corrigé 1")
        # une liste partielle ne supprime rien
        r2 = self.ecrivain().put(f"/api/contenu/lecons/{self.lecon.id}/exercices/", {"etag": r.json()["etag"], "exercices": [{"enonce": "Ex 3"}]}, format="json")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(self.lecon.exercices.count(), 3)

    def test_exercice_d_une_autre_lecon_refuse_et_droits_inchangeables(self):
        autre = Lecon.objects.create(notion=self.notion2, titre="Autre")
        e = Exercice.objects.create(lecon=autre, enonce="x")
        etag = self.etag()
        self.assertEqual(self.ecrivain().put(f"/api/contenu/lecons/{self.lecon.id}/exercices/", {"etag": etag, "exercices": [{"id": e.id, "enonce": "y"}]}, format="json").status_code, 400)
        self.assertEqual(self.ecrivain().put(f"/api/contenu/lecons/{self.lecon.id}/exercices/", {"etag": etag, "exercices": [{"enonce": "y", "acces_corrige": "gratuit"}]}, format="json").status_code, 400)

    def test_creation_de_lecon_toujours_en_brouillon(self):
        r = self.ecrivain().post(f"/api/contenu/notions/{self.notion2.id}/lecon/", {"titre": "PGCD"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()["statut"], "brouillon")
        self.assertEqual(self.ecrivain().post(f"/api/contenu/notions/{self.notion2.id}/lecon/", {}, format="json").status_code, 409)

    def test_glossaire_creation_modification_sans_suppression(self):
        r = self.ecrivain().post("/api/contenu/glossaire/", {"terme": "Congruence", "definition": "a ≡ b [n]", "lecon_liee": self.lecon.id}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        tid, slug = r.json()["id"], r.json()["slug"]
        r2 = self.ecrivain().patch(f"/api/contenu/glossaire/{tid}/", {"definition": "n divise a − b"}, format="json")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(self.ecrivain().patch(f"/api/contenu/glossaire/{tid}/", {"slug": "autre"}, format="json").status_code, 400)
        self.assertEqual(self.ecrivain().delete(f"/api/contenu/glossaire/{tid}/").status_code, 405)
        self.assertTrue(TermeGlossaire.objects.filter(slug=slug).exists())
        ligne = JournalContenu.objects.filter(action="glossaire.modifier", statut_http=200).first()
        self.assertEqual(ligne.detail["avant"]["definition"], "a ≡ b [n]")

    def test_journal_des_operations_sans_secret(self):
        self.ecrivain().get(f"/api/contenu/lecons/{self.lecon.id}/")
        self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"histoire": "x"}}, format="json")  # refusé (pas d'etag)
        lignes = list(JournalContenu.objects.values_list("action", "statut_http", "jeton_nom"))
        self.assertIn(("lecon.lire", 200, "rédacteur"), lignes)
        self.assertIn(("lecon.modifier", 400, "rédacteur"), lignes)
        self.assertNotIn(self.clair_e, str(list(JournalContenu.objects.values())))

    def test_les_droits_acces_sont_lisibles_mais_pas_modifiables(self):
        d = client(self.clair_e).get(f"/api/contenu/lecons/{self.lecon.id}/").json()
        self.assertIn("sujet_corrige", d["droits_acces"])
        r = self.ecrivain().patch(f"/api/contenu/lecons/{self.lecon.id}/", {"champs": {"acces_rubriques": "{}"}, "etag": d["etag"]}, format="json")
        self.assertEqual(r.status_code, 400)
