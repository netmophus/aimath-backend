"""Le client local (outils/fahimta_contenu.py) contre un vrai serveur HTTP de test : export, intégration vérifiée, conflit."""
import importlib.util
import json
import os
import tempfile
from pathlib import Path

from django.conf import settings
from django.test import LiveServerTestCase

from .models import Chapitre, Cycle, Lecon, Matiere, Niveau, Notion, Programme, Serie, Theme
from .models_contenu import JetonContenu


def charger_client():
    chemin = Path(settings.BASE_DIR) / "outils" / "fahimta_contenu.py"
    spec = importlib.util.spec_from_file_location("fahimta_contenu", chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ClientLocalTests(LiveServerTestCase):
    def setUp(self):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        tle = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=7)
        serie = Serie.objects.create(niveau=tle, nom="C")
        prog = Programme.objects.create(matiere=Matiere.objects.create(nom="Mathématiques"), niveau=tle, serie=serie)
        ch = Chapitre.objects.create(theme=Theme.objects.create(programme=prog, titre="T", ordre=1), titre="Arithmétique")
        self.lecon = Lecon.objects.create(notion=Notion.objects.create(chapitre=ch, titre="Congruences"), titre="Congruences")
        _, clair = JetonContenu.generer("client", "ecriture")
        self.dossier = tempfile.TemporaryDirectory()
        Path(self.dossier.name, "contenu-ecriture.env").write_text(f"FAHIMTA_API={self.live_server_url}\nFAHIMTA_TOKEN={clair}\n", encoding="utf-8")
        os.environ["FAHIMTA_CONTENU_DIR"] = self.dossier.name
        self.addCleanup(lambda: os.environ.pop("FAHIMTA_CONTENU_DIR", None))
        self.addCleanup(self.dossier.cleanup)
        self.mod = charger_client()

    def test_integrer_exporter_et_verifier(self):
        c = self.mod.Client(ecriture=True)
        texte = "## Division euclidienne\n\n$a = bq + r$\n\n```horloge\nmodulo: 12\n```\n"
        r, identique, relu = c.integrer(self.lecon.id, "cours_redige", texte, "test client")
        self.assertTrue(identique)
        self.assertEqual(Lecon.objects.get(pk=self.lecon.id).cours_redige, texte)
        self.assertIn("horloge", relu["etat"]["rubriques"]["4. Cours"]["blocs"])
        out = Path(self.dossier.name, "export")
        self.mod.main(["exporter", str(self.lecon.id), "--dossier", str(out)])
        self.assertEqual((out / f"lecon_{self.lecon.id}" / "cours.md").read_text(encoding="utf-8"), texte)

    def test_conflit_signale_par_le_client(self):
        c = self.mod.Client(ecriture=True)
        lecture = c.lecon(self.lecon.id)
        Lecon.objects.filter(pk=self.lecon.id).update(histoire="modifiée ailleurs")
        with self.assertRaises(self.mod.ErreurApi) as cm:
            c.appel("PATCH", f"lecons/{self.lecon.id}/", {"champs": {"histoire": "x"}, "etag": lecture["etag"]})
        self.assertEqual(cm.exception.statut, 409)

    def test_exercices_depuis_un_fichier_json(self):
        c = self.mod.Client(ecriture=True)
        r = c.exercices(self.lecon.id, [{"enonce": "Montrer que 7 ≡ 2 [5]", "corrige": "7 − 2 = 5", "difficulte": "facile"}], "ex")
        self.assertEqual(r["etat"]["exercices"]["nombre"], 1)
        self.assertEqual(json.loads(json.dumps(r))["exercices"][0]["corrige"], "7 − 2 = 5")
