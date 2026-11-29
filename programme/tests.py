from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from programme.models import Chapitre, Cycle, Matiere, Niveau, Notion, Programme, Serie, Theme


class ImporterPhysiqueTdTests(TestCase):
    """Commande importer_physique_td : programme Physique × Terminale × D."""

    def _creer_programme(self):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        niveau = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=3)
        serie = Serie.objects.create(niveau=niveau, nom="D")
        matiere = Matiere.objects.create(nom="Physique")
        return Programme.objects.create(matiere=matiere, niveau=niveau, serie=serie)

    def _importer(self, *args):
        sortie = StringIO()
        call_command("importer_physique_td", *args, stdout=sortie)
        return sortie.getvalue()

    def test_programme_absent_echoue_proprement_sans_rien_creer(self):
        with self.assertRaises(CommandError) as ctx:
            self._importer()
        self.assertIn("Physique × Terminale × D", str(ctx.exception))
        self.assertEqual(Programme.objects.count(), 0)
        self.assertEqual(Theme.objects.count(), 0)

    def test_import_complet(self):
        programme = self._creer_programme()
        self._importer()
        themes = list(programme.themes.order_by("ordre"))
        self.assertEqual([t.ordre for t in themes], [1, 2, 3, 4, 5])
        self.assertEqual([t.volume_horaire for t in themes], [28, 23, 25, 9, 10])
        self.assertEqual(sum(t.volume_horaire for t in themes), 95)
        self.assertEqual(Chapitre.objects.filter(theme__programme=programme).count(), 17)
        self.assertEqual(Notion.objects.filter(chapitre__theme__programme=programme).count(), 17)
        # En physique, 1 chapitre = 1 notion, de même titre.
        for chap in Chapitre.objects.filter(theme__programme=programme):
            notions = list(chap.notions.all())
            self.assertEqual(len(notions), 1)
            self.assertEqual(notions[0].titre, chap.titre)
            self.assertEqual(notions[0].ordre, 1)
            self.assertTrue(notions[0].contenus_officiels)

    def test_la_commande_ne_cree_jamais_le_programme(self):
        self._creer_programme()
        self._importer()
        self.assertEqual(Programme.objects.count(), 1)

    def test_relance_sans_doublon(self):
        programme = self._creer_programme()
        self._importer()
        self._importer()
        self._importer("--maj")
        self.assertEqual(programme.themes.count(), 5)
        self.assertEqual(Chapitre.objects.filter(theme__programme=programme).count(), 17)
        self.assertEqual(Notion.objects.filter(chapitre__theme__programme=programme).count(), 17)

    def test_sans_maj_une_notion_existante_n_est_pas_modifiee(self):
        programme = self._creer_programme()
        self._importer()
        notion = Notion.objects.filter(chapitre__theme__programme=programme).first()
        notion.contenus_officiels = "MODIFIÉ À LA MAIN"
        notion.save()
        self._importer()
        notion.refresh_from_db()
        self.assertEqual(notion.contenus_officiels, "MODIFIÉ À LA MAIN")

    def test_maj_met_a_jour_les_3_colonnes_sans_toucher_titre_ni_ordre(self):
        programme = self._creer_programme()
        self._importer()
        notion = Notion.objects.filter(chapitre__theme__programme=programme).first()
        original = (notion.contenus_officiels, notion.objectifs_officiels, notion.commentaires_officiels)
        titre, ordre = notion.titre, notion.ordre
        notion.contenus_officiels = notion.objectifs_officiels = notion.commentaires_officiels = "x"
        notion.save()
        self._importer("--maj")
        notion.refresh_from_db()
        self.assertEqual(
            (notion.contenus_officiels, notion.objectifs_officiels, notion.commentaires_officiels), original
        )
        self.assertEqual((notion.titre, notion.ordre), (titre, ordre))

    def test_maj_ne_renomme_pas_un_theme_ni_un_chapitre_existants(self):
        programme = self._creer_programme()
        theme = Theme.objects.create(programme=programme, ordre=1, titre="Titre local", volume_horaire=1)
        self._importer("--maj")
        theme.refresh_from_db()
        self.assertEqual(theme.titre, "Titre local")
        self.assertEqual(programme.themes.count(), 5)
