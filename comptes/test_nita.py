"""Non-régression NITA : un succès technique de l'API n'est PAS un paiement.

Les réponses simulées reprennent les réponses RÉELLES observées chez NITA
(sondage du 18/12/2026) : checkAchatStatus répond status="Success", code=200
même pour un achat non réglé ; le statut financier est data.code."""
import io
import json
from datetime import timedelta
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from comptes.models import PaiementNita, User
from comptes.nita import (
    ETAT_ECHOUE, ETAT_EN_ATTENTE, ETAT_INCONNU, ETAT_PAYE, NitaError,
    interpreter_statut_achat, nita_check_status, nita_creer_achat,
)

RID, REF = "FAH-ABC", "ACHAT123"


def reponse_check(code="0", description="", **extra):
    data = {"code": code, "requestId": RID, "codeAchat": REF, "description": description}
    data.update(extra)
    return {"status": "Success", "code": 200, "message": "Achat récupéré avec succès", "data": data}


NON_PAYE = reponse_check("0", "L'achat a été créé mais n'a pas encore été réglé.")  # réponse réelle
PAYE = reponse_check("1", "L'achat a été réglé.")


def lire(d, montant=2000):
    return interpreter_statut_achat(d, request_id=RID, reference=REF, montant=montant)[0]


@override_settings(NITA_CODES_PAYES="1")
class InterpretationTests(SimpleTestCase):
    @override_settings(NITA_CODES_PAYES="")
    def test_code_1_non_confirme_n_est_pas_une_preuve(self):
        # Tant que NITA_CODES_PAYES est vide, même data.code=1 ne crédite pas.
        self.assertEqual(lire(PAYE), ETAT_INCONNU)
        self.assertEqual(interpreter_statut_achat(PAYE, request_id=RID, reference=REF, montant=2000)[1], "état financier non reconnu (code=1)")

    def test_reponse_reelle_non_payee_n_est_pas_un_paiement(self):
        # CAS DE L'INCIDENT : HTTP 200 + status "Success" + achat non réglé.
        self.assertEqual(lire(NON_PAYE), ETAT_EN_ATTENTE)

    def test_enveloppe_success_seule_ne_prouve_rien(self):
        for brut in ("Success", "success", "ok", "1", "paid"):
            for data in ({}, None, REF, {"requestId": RID}):
                self.assertEqual(lire({"status": brut, "code": 200, "data": data}), ETAT_INCONNU)
        self.assertEqual(lire({"status": "1", "code": 1}), ETAT_INCONNU)

    def test_paiement_reellement_confirme(self):
        self.assertEqual(lire(PAYE), ETAT_PAYE)
        self.assertEqual(lire(reponse_check("1", "", montant=2000.0)), ETAT_PAYE)

    def test_paiement_annule_ou_expire(self):
        self.assertEqual(lire(reponse_check("2", "Achat annulé")), ETAT_ECHOUE)
        self.assertEqual(lire(reponse_check("0", "Référence expirée")), ETAT_ECHOUE)

    def test_montant_incorrect(self):
        self.assertEqual(lire(reponse_check("1", "", montant=500)), ETAT_INCONNU)
        self.assertEqual(lire(reponse_check("1", "", montant="abc")), ETAT_INCONNU)

    def test_reference_ou_requestid_incorrects(self):
        self.assertEqual(lire(reponse_check("1", "", codeAchat="AUTRE")), ETAT_INCONNU)
        self.assertEqual(lire(reponse_check("1", "", requestId="FAH-X")), ETAT_INCONNU)

    def test_reponses_incompletes_ou_inconnues(self):
        self.assertEqual(lire({}), ETAT_INCONNU)
        self.assertEqual(lire("texte"), ETAT_INCONNU)
        self.assertEqual(lire(reponse_check(None, "")), ETAT_INCONNU)
        self.assertEqual(lire(reponse_check("7", "?")), ETAT_INCONNU)
        self.assertEqual(lire(reponse_check("1", "pas encore réglé")), ETAT_INCONNU)

    def test_code_enveloppe_non_200_ou_erreur_nita(self):
        err = {"status": "error", "code": 500, "message": "requête en cours de traitement", "data": None}
        self.assertEqual(lire(err), ETAT_INCONNU)
        self.assertEqual(lire({"status": "alert", "code": 404, "data": RID}), ETAT_INCONNU)


def _http(json_data, ok=True, status=200):
    rep = mock.Mock(ok=ok, status_code=status, content=b"x", text="x")
    rep.json.return_value = json_data
    return rep


@override_settings(NITA_CODES_PAYES="1", NITA_MOCK=False, NITA_BASE_URL="https://x", NITA_API_KEY="k", NITA_USERNAME="u", NITA_PASSWORD="p")
class ClientReseauTests(SimpleTestCase):
    def appel(self, rep):
        with mock.patch("comptes.nita.nita_auth", return_value="jwt"), mock.patch("comptes.nita.requests.post", return_value=rep):
            return nita_check_status(request_id=RID, reference=REF, telephone_nita="0022790000000", montant=2000)

    def test_http_200_success_non_regle_ne_credite_pas(self):
        self.assertFalse(self.appel(_http(NON_PAYE)).paye)

    def test_paye(self):
        self.assertTrue(self.appel(_http(PAYE)).paye)

    def test_fournisseur_indisponible(self):
        with self.assertRaises(NitaError):
            self.appel(_http({}, ok=False, status=503))

    def test_creation_de_reference_n_est_pas_un_paiement(self):
        creation = {"status": "success", "code": 200, "data": {"codeAchat": REF, "requestId": RID, "montant": 2000.0, "statusTransaction": "Succès"}}
        with mock.patch("comptes.nita.nita_auth", return_value="jwt"), mock.patch("comptes.nita.requests.post", return_value=_http(creation)):
            ref = nita_creer_achat(request_id=RID, montant=2000, motif="m", telephone_nita="0022790000000", url_callback="u")
        self.assertEqual(ref, REF)

    def test_creation_montant_incoherent_refusee(self):
        creation = {"status": "success", "code": 200, "data": {"codeAchat": REF, "requestId": RID, "montant": 1.0}}
        with mock.patch("comptes.nita.nita_auth", return_value="jwt"), mock.patch("comptes.nita.requests.post", return_value=_http(creation)):
            with self.assertRaises(NitaError):
                nita_creer_achat(request_id=RID, montant=2000, motif="m", telephone_nita="0022790000000", url_callback="u")


@override_settings(NITA_CODES_PAYES="1", NITA_ENABLED=True, NITA_MOCK=False, NITA_VERIF_INTERVALLE_SECONDES=0, SMS_MOCK=True)
class ParcoursTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("+22790000001", "x", statut=User.Statut.ACTIF, nom="Test", prenom="Recette")
        self.c = APIClient()
        self.c.force_authenticate(self.user)
        self.sms = mock.patch("comptes.nita_views.envoyer_sms").start()
        self.addCleanup(mock.patch.stopall)
        self.creer = mock.patch("comptes.nita_views.nita_creer_achat", return_value=REF).start()

    def initier(self):
        return self.c.post("/api/eleve/nita/initier/", {"plan": "mensuel"}, format="json")

    def verifier(self, rid):
        return self.c.post("/api/eleve/nita/verifier/", {"requestId": rid}, format="json")

    def check(self, donnees):
        def faux(**kw):
            from comptes.nita import ResultatStatut, interpreter_statut_achat as it
            e, r = it(donnees, request_id=kw["request_id"], reference=kw["reference"], montant=kw["montant"])
            return ResultatStatut(e, r, "resume")
        return mock.patch("comptes.nita_views.nita_check_status", side_effect=faux)

    def donnees_pour(self, rid, code, desc=""):
        return {"status": "Success", "code": 200, "data": {"code": code, "requestId": rid, "codeAchat": REF, "description": desc}}

    def abo(self):
        return User.objects.get(pk=self.user.pk).abonnement_actif_jusqu_au

    def test_generation_de_reference_sans_paiement(self):
        r = self.initier()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["reference"], REF)
        self.assertEqual((r.data["montant"], r.data["duree_jours"]), (2000, 30))
        self.assertIsNone(self.abo())
        self.sms.assert_not_called()

    def test_reference_non_payee_aucun_credit_aucun_sms(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "0", "pas encore réglé")):
            for _ in range(3):
                r = self.verifier(rid)
                self.assertEqual(r.status_code, 200)
                self.assertFalse(r.data["confirme"])
                self.assertEqual(r.data["etat"], "en_attente")
        self.assertIsNone(self.abo())
        self.sms.assert_not_called()
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "en_attente")

    def test_paiement_confirme_credite_30_jours_une_seule_fois(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "1", "réglé")):
            r = self.verifier(rid)
            self.assertTrue(r.data["confirme"])
            attendu = timezone.localdate() + timedelta(days=30)
            self.assertEqual(self.abo(), attendu)
            self.assertEqual(self.sms.call_count, 1)
            # double confirmation + callback répété : aucun nouveau crédit ni SMS
            self.verifier(rid)
            for _ in range(3):
                cb = APIClient().post("/api/nita/callback/", {"requestId": rid}, format="json")
                self.assertEqual(cb.status_code, 200)
        self.assertEqual(self.abo(), attendu)
        self.assertEqual(self.sms.call_count, 1)
        p = PaiementNita.objects.get(request_id=rid)
        self.assertEqual((p.statut, p.montant, p.reference_nita), ("confirme", 2000, REF))

    def test_verifications_concurrentes_un_seul_credit(self):
        from comptes.nita_views import crediter_paiement_nita
        rid = self.initier().data["requestId"]
        pk = PaiementNita.objects.get(request_id=rid).pk
        resultats = [crediter_paiement_nita(pk) for _ in range(5)]
        self.assertEqual(resultats.count(True), 1)
        self.assertEqual(self.abo(), timezone.localdate() + timedelta(days=30))
        self.assertEqual(self.sms.call_count, 1)

    @override_settings(NITA_CODES_PAYES="")
    def test_code_1_non_confirme_conserve_la_reponse_sans_crediter(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "1", "réglé")):
            r = self.verifier(rid)
        self.assertFalse(r.data["confirme"])
        self.assertIsNone(self.abo())
        self.sms.assert_not_called()
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "en_attente")

    def test_paiement_annule(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "2", "Achat annulé")):
            r = self.verifier(rid)
        self.assertEqual(r.data["etat"], "echoue")
        self.assertIsNone(self.abo())
        # un paiement échoué ne peut plus être crédité, même par erreur
        from comptes.nita_views import crediter_paiement_nita
        self.assertFalse(crediter_paiement_nita(PaiementNita.objects.get(request_id=rid).pk))
        self.assertIsNone(self.abo())
        self.sms.assert_not_called()

    def test_reference_expiree(self):
        rid = self.initier().data["requestId"]
        PaiementNita.objects.filter(request_id=rid).update(date_creation=timezone.now() - timedelta(hours=25))
        with self.check(self.donnees_pour(rid, "1", "réglé")):
            r = self.verifier(rid)
        self.assertEqual(r.data["etat"], "expire")
        self.assertIsNone(self.abo())
        self.sms.assert_not_called()

    def test_montant_ou_reference_incorrects_ne_creditent_pas(self):
        rid = self.initier().data["requestId"]
        mauvais = {"status": "Success", "code": 200, "data": {"code": "1", "requestId": rid, "codeAchat": "AUTRE"}}
        with self.check(mauvais):
            self.assertFalse(self.verifier(rid).data["confirme"])
        mauvais["data"].update(codeAchat=REF, montant=10)
        with self.check(mauvais):
            self.assertFalse(self.verifier(rid).data["confirme"])
        self.assertIsNone(self.abo())

    def test_reponse_incomplete(self):
        rid = self.initier().data["requestId"]
        for d in ({}, {"status": "Success", "code": 200}, {"status": "Success", "code": 200, "data": {}}):
            with self.check(d):
                self.assertFalse(self.verifier(rid).data["confirme"])
        self.assertIsNone(self.abo())

    def test_fournisseur_indisponible(self):
        rid = self.initier().data["requestId"]
        with mock.patch("comptes.nita_views.nita_check_status", side_effect=NitaError("hs")):
            r = self.verifier(rid)
            cb = APIClient().post("/api/nita/callback/", {"requestId": rid}, format="json")
        self.assertEqual(r.status_code, 502)
        self.assertEqual(cb.status_code, 200)
        self.assertIsNone(self.abo())
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "en_attente")

    def test_indisponibilite_a_la_creation_ne_montre_aucune_reference(self):
        self.creer.side_effect = NitaError("hs")
        r = self.initier()
        self.assertEqual(r.status_code, 502)
        self.assertNotIn("reference", r.data)
        self.assertEqual(PaiementNita.objects.get().statut, "echoue")

    def test_restauration_apres_actualisation_sans_nouvelle_reference(self):
        rid = self.initier().data["requestId"]
        etat = self.c.get("/api/eleve/nita/etat/")
        self.assertTrue(etat.data["actif"])
        self.assertEqual(etat.data["paiement"]["reference"], REF)
        self.assertEqual(etat.data["paiement"]["requestId"], rid)
        # re-cliquer « Payer » reprend la même référence
        again = self.initier()
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.data["requestId"], rid)
        self.assertTrue(again.data["repris"])
        self.assertEqual(PaiementNita.objects.count(), 1)
        self.assertEqual(self.creer.call_count, 1)

    def test_paiement_d_un_autre_eleve_inaccessible(self):
        rid = self.initier().data["requestId"]
        autre = User.objects.create_user("+22790000002", "x", statut=User.Statut.ACTIF)
        c2 = APIClient(); c2.force_authenticate(autre)
        self.assertEqual(c2.post("/api/eleve/nita/verifier/", {"requestId": rid}, format="json").status_code, 404)

    @override_settings(NITA_ENABLED=False)
    def test_interrupteur_desactive_tout(self):
        self.assertEqual(self.initier().status_code, 503)
        self.assertEqual(self.verifier("FAH-X").status_code, 503)
        self.assertFalse(self.c.get("/api/eleve/nita/etat/").data["actif"])
        with mock.patch("comptes.nita_views.nita_check_status") as m:
            cb = APIClient().post("/api/nita/callback/", {"requestId": "FAH-X"}, format="json")
            self.assertEqual(cb.status_code, 200)
            m.assert_not_called()
        self.creer.assert_not_called()
        self.assertIsNone(self.abo())


@override_settings(NITA_CODES_PAYES="1", NITA_ENABLED=True, NITA_MOCK=False, SMS_MOCK=True)
class AuditTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("+22790000003", "x", statut=User.Statut.ACTIF)
        credit = timezone.localdate() + timedelta(days=30)
        self.user.abonnement_actif_jusqu_au = credit
        self.user.save()
        self.p = PaiementNita.objects.create(
            user=self.user, telephone=self.user.telephone, montant=2000, duree_jours=30,
            request_id=RID, reference_nita=REF, statut="confirme", date_confirmation=timezone.now(),
        )

    def lancer(self, donnees, *args):
        out = io.StringIO()
        with mock.patch("comptes.nita.nita_auth", return_value="j"), mock.patch("comptes.nita.requests.post", return_value=_http(donnees)):
            call_command("nita_audit", *args, stdout=out)
        return out.getvalue()

    def test_simulation_ne_modifie_rien(self):
        self.lancer(NON_PAYE, "--corriger", RID, "--ancien-abonnement", "aucun")
        self.user.refresh_from_db(); self.p.refresh_from_db()
        self.assertIsNotNone(self.user.abonnement_actif_jusqu_au)
        self.assertEqual(self.p.statut, "confirme")

    def test_correction_conserve_l_historique(self):
        self.lancer(NON_PAYE, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer")
        self.user.refresh_from_db(); self.p.refresh_from_db()
        self.assertIsNone(self.user.abonnement_actif_jusqu_au)
        self.assertEqual((self.p.statut, self.p.reference_nita, self.p.montant), ("invalide", REF, 2000))
        self.assertIn("Crédit annulé", self.p.diagnostic)

    def test_refuse_si_nita_dit_paye(self):
        with self.assertRaises(CommandError):
            self.lancer(PAYE, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer")
        self.user.refresh_from_db()
        self.assertIsNotNone(self.user.abonnement_actif_jusqu_au)

    def test_refuse_si_reponse_inconnue(self):
        with self.assertRaises(CommandError):
            self.lancer({"status": "error", "code": 500, "data": None}, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer")

    def test_attestation_humaine_accepte_inconnu_mais_jamais_paye(self):
        inconnu = {"status": "alert", "code": 404, "data": RID}
        with self.assertRaises(CommandError):
            self.lancer(PAYE, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer", "--absence-paiement-attestee")
        self.lancer(inconnu, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer", "--absence-paiement-attestee")
        self.p.refresh_from_db()
        self.assertEqual(self.p.statut, "invalide")

    @override_settings(NITA_CODES_PAYES="")
    def test_refuse_si_code_1_non_confirme(self):
        with self.assertRaises(CommandError):
            self.lancer(PAYE, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer", "--absence-paiement-attestee")
        self.p.refresh_from_db()
        self.assertEqual(self.p.statut, "confirme")

    def test_refuse_si_abonnement_modifie_depuis(self):
        self.user.abonnement_actif_jusqu_au += timedelta(days=30); self.user.save()
        with self.assertRaises(CommandError):
            self.lancer(NON_PAYE, "--corriger", RID, "--ancien-abonnement", "aucun", "--appliquer")

    def test_audit_lecture_seule(self):
        sortie = self.lancer(NON_PAYE)
        self.assertIn("en_attente", sortie)
        self.assertNotIn("90000003", sortie)
        self.p.refresh_from_db()
        self.assertEqual(self.p.statut, "confirme")
