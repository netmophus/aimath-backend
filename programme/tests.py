from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from programme.models import Chapitre, Cycle, Matiere, Niveau, Notion, Programme, Serie, Theme


class _ImportTdMixin:
    """Cas communs aux commandes importer_*_td (programme Terminale D, 1 chapitre = 1 notion).

    Les sous-classes renseignent : commande, matiere, themes_attendus (liste de volumes), n_chapitres, total_heures
    et, si besoin, chapitres_par_theme.
    """

    commande = ""
    matiere = ""
    volumes = []
    chapitres_par_theme = []
    total_heures = 0

    def _creer_programme(self):
        cycle = Cycle.objects.create(nom="Second cycle", ordre=2)
        niveau = Niveau.objects.create(cycle=cycle, nom="Terminale", ordre=3)
        serie = Serie.objects.create(niveau=niveau, nom="D")
        matiere = Matiere.objects.create(nom=self.matiere)
        return Programme.objects.create(matiere=matiere, niveau=niveau, serie=serie)

    def _importer(self, *args):
        sortie = StringIO()
        call_command(self.commande, *args, stdout=sortie)
        return sortie.getvalue()

    @property
    def n_chapitres(self):
        return sum(self.chapitres_par_theme)

    def test_programme_absent_echoue_proprement_sans_rien_creer(self):
        with self.assertRaises(CommandError) as ctx:
            self._importer()
        self.assertIn(f"{self.matiere} × Terminale × D", str(ctx.exception))
        self.assertEqual(Programme.objects.count(), 0)
        self.assertEqual(Theme.objects.count(), 0)

    def test_import_complet(self):
        programme = self._creer_programme()
        self._importer()
        themes = list(programme.themes.order_by("ordre"))
        self.assertEqual([t.ordre for t in themes], list(range(1, len(self.volumes) + 1)))
        self.assertEqual([t.volume_horaire for t in themes], self.volumes)
        self.assertEqual(sum(t.volume_horaire for t in themes), self.total_heures)
        self.assertEqual([t.chapitres.count() for t in themes], self.chapitres_par_theme)
        self.assertEqual(Chapitre.objects.filter(theme__programme=programme).count(), self.n_chapitres)
        self.assertEqual(Notion.objects.filter(chapitre__theme__programme=programme).count(), self.n_chapitres)
        # 1 chapitre = 1 notion, de même titre.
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
        self.assertEqual(programme.themes.count(), len(self.volumes))
        self.assertEqual(Chapitre.objects.filter(theme__programme=programme).count(), self.n_chapitres)
        self.assertEqual(Notion.objects.filter(chapitre__theme__programme=programme).count(), self.n_chapitres)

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

    def test_maj_ne_renomme_pas_un_theme_existant(self):
        programme = self._creer_programme()
        theme = Theme.objects.create(programme=programme, ordre=1, titre="Titre local", volume_horaire=1)
        self._importer("--maj")
        theme.refresh_from_db()
        self.assertEqual(theme.titre, "Titre local")
        self.assertEqual(programme.themes.count(), len(self.volumes))


class ImporterPhysiqueTdTests(_ImportTdMixin, TestCase):
    """Commande importer_physique_td : programme Physique × Terminale × D."""

    commande = "importer_physique_td"
    matiere = "Physique"
    volumes = [28, 23, 25, 9, 10]
    chapitres_par_theme = [5, 4, 5, 2, 1]
    total_heures = 95


class ImporterChimieTdTests(_ImportTdMixin, TestCase):
    """Commande importer_chimie_td : programme Chimie × Terminale × D (2 thèmes, 9 chapitres, 40 h)."""

    commande = "importer_chimie_td"
    matiere = "Chimie"
    volumes = [16, 24]
    chapitres_par_theme = [5, 4]
    total_heures = 40


class ImporterSvtTdTests(_ImportTdMixin, TestCase):
    """Commande importer_svt_td : programme SVT × Terminale × D (9 thèmes, 20 chapitres, 125 h)."""

    commande = "importer_svt_td"
    matiere = "SVT"
    volumes = [10, 10, 10, 24, 10, 30, 15, 4, 12]
    chapitres_par_theme = [2, 2, 2, 2, 2, 3, 3, 1, 3]
    total_heures = 125
