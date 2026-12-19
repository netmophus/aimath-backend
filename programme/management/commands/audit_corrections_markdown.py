"""Audit en LECTURE SEULE : repère les corrections intégrées dans les textes Markdown d'une leçon
(titres « Corrigé », « Correction », « Solution », ou ligne en gras seul), hors sujet d'examen — là,
le serveur les sépare déjà (programme.eleve_serializers.scinder_sujet). À lancer après un changement
de politique pour vérifier qu'aucune correction n'est cachée dans un champ gratuit.
Ne modifie rien."""
import re

from django.core.management.base import BaseCommand

from programme.models import Lecon

MOTIF = re.compile(r"^(?:#{1,6}\s*|\*\*\s*)(?:corrig|correction|solution)", re.IGNORECASE)
CHAMPS = ("histoire", "objectifs_pedagogiques", "prerequis_texte", "cours_redige", "demonstrations",
          "a_retenir", "simuler_pour_comprendre", "pour_aller_plus_loin")


class Command(BaseCommand):
    help = "Liste les passages de type « corrigé » présents dans les champs Markdown (hors sujet d'examen)."

    def handle(self, *args, **options):
        total = 0
        for lecon in Lecon.objects.all().order_by("id").iterator():
            for champ in CHAMPS:
                for n, ligne in enumerate((getattr(lecon, champ) or "").splitlines(), 1):
                    if MOTIF.match(ligne.strip()):
                        total += 1
                        self.stdout.write(f"leçon {lecon.id} [{lecon.statut}] champ={champ} ligne {n} : {ligne.strip()[:80]}")
        self.stdout.write(f"{total} passage(s) à examiner." if total else "Aucun passage de type corrigé hors sujet d'examen.")
