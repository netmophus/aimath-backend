"""
Contrôle d'abonnement de FAHIMTA IA : seuls les élèves actifs disposant d'un abonnement valide peuvent déclencher une
opération IA payante (lecture, correction, professeur, tâches asynchrones), en mode pilote comme à l'ouverture générale.
Fournisseurs SIMULÉS (faux SDK qui compte ses appels) : aucun appel Anthropic payant.
"""

from datetime import timedelta
from unittest import mock

from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from budget_ia import acces
from budget_ia import service as budget
from budget_ia.models import BudgetMensuel, OperationIA
from budget_ia.tests.outils import creer_eleve
from comptes.models import User
from programme import lecture_exercice as lecture
from programme.correction.service import correction_abonnement_requis, correction_activee
from programme.ia.exceptions import MESSAGE_ABONNEMENT_REQUIS, AbonnementRequis
from programme.professeur.seance import professeur_abonnement_requis, professeur_actif
from programme.test_correction_exercice import CORRECTION_EX1
from traitement_ia.models import TacheIA
from traitement_ia.tests.test_taches import ANALYSE, REGLAGES, BaseAsync, faux_sdk, traiter_tout

TEL = "+22790000055"      # l'élève créé par BaseAsync
MESSAGE = (
    "FAHIMTA IA est réservée aux élèves disposant d'un abonnement actif. Active ou renouvelle ton abonnement "
    "pour bénéficier de la correction intelligente et de ton professeur IA."
)


def abonnement(eleve, jusqu_au):
    User.objects.filter(pk=eleve.pk).update(abonnement_actif_jusqu_au=jusqu_au)


def aujourdhui():
    return timezone.localdate()


@override_settings(**REGLAGES)
class BaseAbonnement(BaseAsync):
    def correction(self):
        return self.api.post("/api/eleve/correction/", {"programme": self.programme.id, "analyse": ANALYSE}, format="json")

    def seance(self):
        return self.api.post("/api/eleve/professeur/seances/", {"programme": self.programme.id, "analyse": ANALYSE}, format="json")

    def verifier_refus_abonnement(self, reponse):
        self.assertEqual(reponse.status_code, 403, reponse.content)
        corps = reponse.json()
        self.assertEqual(corps["code"], "abonnement_requis")
        self.assertEqual(corps["detail"], MESSAGE)

    def rien_n_est_parti(self, client):
        self.assertEqual(client.messages.create.call_count, 0)
        self.assertEqual(OperationIA.objects.count(), 0)
        self.assertEqual(TacheIA.objects.count(), 0)
        self.assertFalse(BudgetMensuel.objects.filter(reserve_fcfa__gt=0).exists())


class MessageTests(BaseAbonnement):
    def test_le_message_est_celui_de_la_regle_de_gestion(self):
        self.assertEqual(MESSAGE_ABONNEMENT_REQUIS, MESSAGE)


class AbonnementValideTests(BaseAbonnement):
    def test_abonnement_valide_les_trois_fonctions_et_les_taches_fonctionnent(self):
        abonnement(self.eleve, aujourdhui() + timedelta(days=30))
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with mock.patch("anthropic.Anthropic", return_value=client):
            lect = self.tache(self.deposer())
            corr = self.tache(self.correction())
            sea = self.tache(self.seance())
            self.assertEqual(traiter_tout(), 3)
        for t in (lect, corr, sea):
            e = self.etat(t)
            self.assertEqual(e["statut"], "terminee", e)
            self.assertIn(e["http"], (200, 201), e)
        self.assertGreaterEqual(client.messages.create.call_count, 3)

    def test_le_dernier_jour_compte(self):
        abonnement(self.eleve, aujourdhui())
        self.assertTrue(acces.abonnement_valide(self.eleve.id))
        self.assertTrue(lecture.lecture_activee(self.eleve.id))
        abonnement(self.eleve, aujourdhui() - timedelta(days=1))
        self.assertFalse(acces.abonnement_valide(self.eleve.id))
        self.assertFalse(lecture.lecture_activee(self.eleve.id))


class AbonnementExpireOuAbsentTests(BaseAbonnement):
    def refuse(self, jusqu_au):
        abonnement(self.eleve, jusqu_au)
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with mock.patch("anthropic.Anthropic", return_value=client):
            self.verifier_refus_abonnement(self.deposer())
            self.verifier_refus_abonnement(self.correction())
            self.verifier_refus_abonnement(self.seance())
            self.assertEqual(traiter_tout(), 0)
        self.rien_n_est_parti(client)

    def test_abonnement_expire_aucune_tache_aucun_appel_aucune_operation(self):
        self.refuse(aujourdhui() - timedelta(days=1))

    def test_absence_d_abonnement_aucune_tache_aucun_appel_aucune_operation(self):
        self.refuse(None)

    def test_depot_sans_analyse_reste_possible_et_signale_l_abonnement(self):
        abonnement(self.eleve, aujourdhui() - timedelta(days=3))
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            r = self.api.post("/api/eleve/resoudre/", {"programme": self.programme.id, "mode": "correction", "enonce": "Résoudre x^2 = 4", "analyser": "false"}, format="multipart")
        self.assertEqual(r.status_code, 200, r.content)
        corps = r.json()
        self.assertEqual((corps["analysee"], corps["analyse_disponible"], corps["abonnement_requis"]), (False, False, True))
        self.rien_n_est_parti(client)

    def test_photo_et_pdf_aussi_refuses_sans_abonnement(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        abonnement(self.eleve, aujourdhui() - timedelta(days=1))
        png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            r = self.api.post("/api/eleve/resoudre/", {"programme": self.programme.id, "mode": "correction", "analyser": "true",
                                                       "fichiers": SimpleUploadedFile("e.png", png, content_type="image/png")}, format="multipart")
            if r.status_code == 400:      # signature d'image jugée invalide par la validation : repli sur un vrai PNG minimal
                import base64
                vrai = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
                r = self.api.post("/api/eleve/resoudre/", {"programme": self.programme.id, "mode": "correction", "analyser": "true",
                                                           "fichiers": SimpleUploadedFile("e.png", vrai, content_type="image/png")}, format="multipart")
        self.verifier_refus_abonnement(r)
        self.rien_n_est_parti(client)

    def test_mode_synchrone_la_meme_regle_s_applique(self):
        abonnement(self.eleve, None)
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with override_settings(IA_TRAITEMENT_ASYNCHRONE=False), mock.patch("anthropic.Anthropic", return_value=client):
            self.verifier_refus_abonnement(self.deposer())
            self.verifier_refus_abonnement(self.correction())
            self.verifier_refus_abonnement(self.seance())
        self.rien_n_est_parti(client)

    def test_le_message_n_est_pas_celui_d_un_autre_refus(self):
        abonnement(self.eleve, None)
        with mock.patch("anthropic.Anthropic", return_value=faux_sdk(analyse=ANALYSE)):
            r = self.correction()
        self.assertNotIn("correction_desactivee", r.content.decode())


class CompteDesactiveTests(BaseAbonnement):
    def test_compte_desactive_refuse_partout_meme_avec_abonnement(self):
        abonnement(self.eleve, aujourdhui() + timedelta(days=30))
        User.objects.filter(pk=self.eleve.pk).update(is_active=False)
        self.assertFalse(acces.abonnement_valide(self.eleve.id))
        for porte in (lecture.lecture_activee, correction_activee, professeur_actif):
            self.assertFalse(porte(self.eleve.id), porte.__name__)
        with self.assertRaises(AbonnementRequis), budget.contexte(utilisateur_id=self.eleve.id, exercice_cle="ex"):
            budget.ouvrir(fonctionnalite="lecture", modele="m", tokens_entree=100, tokens_sortie_max=100)
        self.assertEqual(OperationIA.objects.count(), 0)

    def test_compte_suspendu_ou_non_eleve_n_a_pas_d_acces(self):
        abonnement(self.eleve, aujourdhui() + timedelta(days=30))
        client = faux_sdk(analyse=ANALYSE)
        User.objects.filter(pk=self.eleve.pk).update(statut=User.Statut.SUSPENDU)
        with mock.patch("anthropic.Anthropic", return_value=client):
            self.assertEqual(self.deposer().status_code, 403)
            self.assertEqual(self.correction().status_code, 403)
            self.assertEqual(self.seance().status_code, 403)
        User.objects.filter(pk=self.eleve.pk).update(statut=User.Statut.ACTIF, role=User.Role.ADMIN)
        self.assertFalse(acces.abonnement_valide(self.eleve.id))
        self.rien_n_est_parti(client)

    def test_sans_identite_rien_n_est_ouvert(self):
        self.assertFalse(acces.abonnement_valide(None))
        self.assertFalse(acces.abonnement_valide(0))
        self.assertFalse(acces.abonnement_valide(10**9))
        self.assertFalse(lecture.lecture_activee())


class ModePiloteEtAbonnementTests(BaseAbonnement):
    def setUp(self):
        super().setUp()
        self.autre = creer_eleve("+22790000077", niveau=self.programme.niveau, serie=self.programme.serie)   # abonné, hors liste
        self.api_autre = APIClient()
        self.api_autre.force_authenticate(self.autre)

    def test_eleve_abonne_hors_liste_blanche_reste_ferme_sans_tache_ni_appel(self):
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with override_settings(IA_COMPTES_AUTORISES=[TEL]), mock.patch("anthropic.Anthropic", return_value=client):
            self.assertTrue(acces.abonnement_valide(self.autre.id))
            for porte in (lecture.lecture_activee, correction_activee, professeur_actif):
                self.assertFalse(porte(self.autre.id), porte.__name__)
            for porte in (lecture.lecture_abonnement_requis, correction_abonnement_requis, professeur_abonnement_requis):
                self.assertFalse(porte(self.autre.id), porte.__name__)      # pas de message d'abonnement : le pilote n'est pas révélé
            r = self.api_autre.post("/api/eleve/resoudre/", {"programme": self.programme.id, "mode": "correction", "enonce": "x", "analyser": "true"}, format="multipart")
            self.assertEqual(r.status_code, 200, r.content)
            self.assertFalse(r.json()["analysee"])
            self.assertEqual(self.api_autre.post("/api/eleve/correction/", {"programme": self.programme.id, "analyse": ANALYSE}, format="json").status_code, 503)
            self.assertEqual(self.api_autre.post("/api/eleve/professeur/seances/", {"programme": self.programme.id, "analyse": ANALYSE}, format="json").status_code, 503)
        self.rien_n_est_parti(client)

    def test_dans_la_liste_il_faut_aussi_l_abonnement(self):
        abonnement(self.eleve, aujourdhui() - timedelta(days=1))
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with override_settings(IA_COMPTES_AUTORISES=[TEL]), mock.patch("anthropic.Anthropic", return_value=client):
            for porte in (lecture.lecture_activee, correction_activee, professeur_actif):
                self.assertFalse(porte(self.eleve.id), porte.__name__)
            for porte in (lecture.lecture_abonnement_requis, correction_abonnement_requis, professeur_abonnement_requis):
                self.assertTrue(porte(self.eleve.id), porte.__name__)
            self.verifier_refus_abonnement(self.deposer())
        self.rien_n_est_parti(client)

    def test_liste_et_abonnement_valides_tout_fonctionne(self):
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with override_settings(IA_COMPTES_AUTORISES=[TEL]), mock.patch("anthropic.Anthropic", return_value=client):
            t = self.tache(self.deposer())
            traiter_tout()
        self.assertEqual(self.etat(t)["http"], 200)

    def test_ouverture_generale_liste_vide_l_abonnement_reste_obligatoire(self):
        non_abonne = creer_eleve("+22790000088", niveau=self.programme.niveau, serie=self.programme.serie, abonnement_actif_jusqu_au=None)
        with override_settings(IA_COMPTES_AUTORISES=[]):
            self.assertFalse(acces.mode_pilote())
            for porte in (lecture.lecture_activee, correction_activee, professeur_actif):
                self.assertTrue(porte(self.autre.id), porte.__name__)          # abonné : ouvert sans liste blanche
                self.assertFalse(porte(non_abonne.id), porte.__name__)         # non abonné : fermé
            self.assertTrue(lecture.lecture_abonnement_requis(non_abonne.id))

    def test_drapeaux_et_interrupteur_priment_sur_le_message_d_abonnement(self):
        abonnement(self.eleve, None)
        with override_settings(IA_INTERRUPTEUR_GLOBAL=False):
            self.assertFalse(lecture.lecture_abonnement_requis(self.eleve.id))
        with override_settings(IA_CORRECTION_ACTIVE=False):
            self.assertFalse(correction_abonnement_requis(self.eleve.id))


class ExpirationEntreCreationEtExecutionTests(BaseAbonnement):
    def test_lecture_correction_et_seance_refusees_par_le_worker_sans_appel_ni_operation(self):
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with mock.patch("anthropic.Anthropic", return_value=client):
            lect = self.tache(self.deposer())
            corr = self.tache(self.correction())
            sea = self.tache(self.seance())
            abonnement(self.eleve, aujourdhui() - timedelta(days=1))       # expire entre la mise en file et l'exécution
            self.assertEqual(traiter_tout(), 3)
        for t in (lect, corr, sea):
            e = self.etat(t)
            self.assertEqual((e["statut"], e["http"]), ("terminee", 403), e)
            self.assertEqual((e["corps"]["code"], e["corps"]["detail"]), ("abonnement_requis", MESSAGE))
        self.assertEqual(client.messages.create.call_count, 0)
        self.assertEqual(OperationIA.objects.count(), 0)
        self.assertFalse(TacheIA.objects.filter(statut__in=("en_attente", "en_cours")).exists())   # aucune tâche bloquée

    def test_action_de_seance_refusee_apres_expiration(self):
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            sea = self.tache(self.seance())
            traiter_tout()
            vue = self.etat(sea)["corps"]["seance"]
            appels = len(client.appels)
            exp = self.tache(self.api.post(f"/api/eleve/professeur/seances/{vue['seance']}/explication/",
                                           {"version": vue["version"], "type": "exemple"}, format="json"))
            abonnement(self.eleve, aujourdhui() - timedelta(days=1))
            traiter_tout()
        e = self.etat(exp)
        self.assertEqual((e["http"], e["corps"]["code"]), (403, "abonnement_requis"))
        self.assertEqual(len(client.appels), appels)

    def test_une_requete_directe_apres_expiration_est_refusee_pour_chaque_action_de_seance(self):
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            sea = self.tache(self.seance())
            traiter_tout()
            vue = self.etat(sea)["corps"]["seance"]
            appels = len(client.appels)
            operations = OperationIA.objects.count()
            abonnement(self.eleve, aujourdhui() - timedelta(days=1))
            base = f"/api/eleve/professeur/seances/{vue['seance']}"
            charge = {"version": vue["version"]}
            for suffixe, corps in (("indice", charge), ("solution", charge), ("suivante", charge),
                                   ("reponse", {**charge, "texte": "x = 2"}), ("explication", {**charge, "type": "exemple"})):
                self.verifier_refus_abonnement(self.api.post(f"{base}/{suffixe}/", corps, format="json"))
        self.assertEqual(len(client.appels), appels)
        self.assertEqual(OperationIA.objects.count(), operations)

    def test_reabonnement_avant_l_execution_la_tache_aboutit(self):
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            t = self.tache(self.deposer())
            abonnement(self.eleve, aujourdhui() + timedelta(days=30))
            traiter_tout()
        self.assertEqual(self.etat(t)["http"], 200)


class ContournementEtVerrouFinalTests(BaseAbonnement):
    def test_ouvrir_refuse_avant_toute_reservation_meme_sans_passer_par_les_vues(self):
        for jusqu_au in (None, aujourdhui() - timedelta(days=1)):
            abonnement(self.eleve, jusqu_au)
            with self.assertRaises(AbonnementRequis):
                with budget.contexte(utilisateur_id=self.eleve.id, exercice_cle="ex"):
                    budget.ouvrir(fonctionnalite="correction", modele="m", tokens_entree=100, tokens_sortie_max=100)
        self.assertEqual(OperationIA.objects.count(), 0)
        self.assertFalse(BudgetMensuel.objects.filter(reserve_fcfa__gt=0).exists())

    def test_appel_direct_avec_ou_sans_abonnement_via_le_sdk_n_atteint_pas_le_fournisseur(self):
        abonnement(self.eleve, None)
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            with self.assertRaises(AbonnementRequis):
                lecture.lire_exercice(
                    utilisateur_id=self.eleve.id, programme_id=self.programme.id,
                    contexte=lecture.ContexteProgramme(matiere="Mathématiques", classe="Terminale C"), pages=[], enonce="x^2 = 4",
                )
        self.assertEqual(client.messages.create.call_count, 0)
        self.assertEqual(OperationIA.objects.count(), 0)

    def test_consultation_des_taches_deja_terminees_reste_possible(self):
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            t = self.tache(self.deposer())
            traiter_tout()
            abonnement(self.eleve, aujourdhui() - timedelta(days=1))
            self.assertEqual(self.api.get(f"/api/eleve/taches/{t.id}/").status_code, 200)       # lecture seule, sans coût
            self.assertEqual(self.api.get(f"/api/eleve/reprise/?programme={self.programme.id}").status_code, 200)

    def test_quotas_et_budget_inchanges_pour_un_abonne(self):
        client = faux_sdk(analyse=ANALYSE)
        with override_settings(IA_EXERCICES_PAR_JOUR=1), mock.patch("anthropic.Anthropic", return_value=client):
            self.tache(self.deposer("Résoudre x^2 = 4"))
            traiter_tout()
            r = self.deposer("Un autre exercice : résoudre x^2 = 9")
            t2 = self.tache(r)
            traiter_tout()
        e = self.etat(t2)
        self.assertEqual(e["http"], 429, e)       # le quota du jour s'applique toujours


class AnciensResultatsAccessiblesTests(BaseAbonnement):
    """Règles existantes : consulter ce qui a déjà été produit reste possible (lecture seule, aucun coût)."""

    def test_correction_et_seance_deja_produites_restent_consultables_apres_expiration(self):
        client = faux_sdk(analyse=ANALYSE, correction=CORRECTION_EX1)
        with mock.patch("anthropic.Anthropic", return_value=client):
            corr = self.tache(self.correction())
            sea = self.tache(self.seance())
            traiter_tout()
            vue = self.etat(sea)["corps"]["seance"]
            appels, operations = client.messages.create.call_count, OperationIA.objects.count()
            abonnement(self.eleve, aujourdhui() - timedelta(days=5))
            e = self.etat(corr)
            self.assertEqual((e["statut"], e["http"]), ("terminee", 200))
            self.assertIn("correction", e["corps"])
            self.assertEqual(self.api.get(f"/api/eleve/taches/{corr.id}/").status_code, 200)
            self.assertEqual(len(self.api.get("/api/eleve/taches/").json()["taches"]), 2)
            self.assertEqual(self.api.get(f"/api/eleve/reprise/?programme={self.programme.id}").status_code, 200)
            detail = self.api.get(f"/api/eleve/professeur/seances/{vue['seance']}/")
            self.assertEqual(detail.status_code, 200, detail.content)
        self.assertEqual((client.messages.create.call_count, OperationIA.objects.count()), (appels, operations))

    def test_consultation_de_seance_toujours_fermee_hors_liste_blanche(self):
        client = faux_sdk(analyse=ANALYSE)
        with mock.patch("anthropic.Anthropic", return_value=client):
            sea = self.tache(self.seance())
            traiter_tout()
            vue = self.etat(sea)["corps"]["seance"]
            with override_settings(IA_COMPTES_AUTORISES=["+22790000077"]):
                r = self.api.get(f"/api/eleve/professeur/seances/{vue['seance']}/")
        self.assertEqual((r.status_code, r.json()["code"]), (503, "professeur_desactive"))
