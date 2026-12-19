"""Annulation d'un paiement NITA non réglé + administration financière."""
from unittest import mock

from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from comptes.models import PaiementNita, User
from comptes.nita import NitaError, ResultatAnnulation, nita_annuler_achat, nita_solde
from comptes.test_nita import REF, ParcoursTests


def _http(corps, status=200):
    r = mock.Mock(status_code=status, ok=status < 400, content=b"x", text="x")
    r.json.return_value = corps
    return r


def reponse_annul(desc="Achat annulé", code="2", **extra):
    d = {"code": code, "requestId": "FAH-1", "codeAchat": "ACH1", "description": desc}
    d.update(extra)
    return {"status": "Success", "code": 200, "data": d}


@override_settings(NITA_MOCK=False, NITA_BASE_URL="https://n.test", NITA_API_KEY="k", NITA_USERNAME="u", NITA_PASSWORD="p")
class ClientAnnulationSoldeTests(SimpleTestCase):
    def appel(self, corps, status=200):
        return mock.patch("comptes.nita.nita_auth", return_value="jwt"), mock.patch(
            "comptes.nita.requests.request", return_value=_http(corps, status))

    def test_annulation_confirmee(self):
        a, b = self.appel(reponse_annul())
        with a, b as req:
            r = nita_annuler_achat(request_id="FAH-1", reference="ACH1")
        self.assertTrue(r.ok)
        self.assertEqual(req.call_args.args[0], "PUT")
        self.assertTrue(req.call_args.args[1].endswith("/api/nitaServices/achatEnLigne/annulerAchat"))

    def test_annulation_refusee_ou_ambigue(self):
        for corps in (
            reponse_annul("annulé", code="1"),  # pas le code 2 : pas une annulation
            reponse_annul("Achat annulé", code="0"),  # la description ne compte pas
            reponse_annul(requestId="AUTRE"),
            reponse_annul(codeAchat="AUTRE"),
            {"status": "error", "code": 500, "data": None},
            {"status": "Success", "code": 200, "data": None},
        ):
            a, b = self.appel(corps)
            with a, b:
                self.assertFalse(nita_annuler_achat(request_id="FAH-1", reference="ACH1").ok, corps)
        a, b = self.appel({"status": "Success", "code": 200}, status=403)
        with a, b:
            self.assertFalse(nita_annuler_achat(request_id="FAH-1", reference="ACH1").ok)

    def test_reponse_reelle_d_annulation_et_corps_unique(self):
        # Réponse réelle observée le 19/12/2026 (v1).
        reelle = {"status": "Success", "code": 200, "message": "Achat annulé avec succès",
                  "data": {"code": "2", "requestId": "FAH-1", "codeAchat": "ACH1",
                           "description": "L'achat a été annulé par l'utilisateur ou le système. "}}
        a, b = self.appel(reelle)
        with a, b as req:
            self.assertTrue(nita_annuler_achat(request_id="FAH-1", reference="ACH1").ok)
            nita_annuler_achat(request_id="FAH-1", reference="ACH1")
        c1, c2 = (c.kwargs["json"] for c in req.call_args_list)
        self.assertEqual((c1["codeAchat"], c1["requestId"]), ("ACH1", "FAH-1"))
        self.assertNotEqual((c1["latTransaction"], c1["longTransaction"]), (c2["latTransaction"], c2["longTransaction"]))

    def test_verification_au_corps_toujours_different(self):
        from comptes.nita import nita_check_status
        rep = _http({"status": "Success", "code": 200, "data": {"code": "0", "requestId": "FAH-1", "codeAchat": "ACH1"}})
        with mock.patch("comptes.nita.nita_auth", return_value="jwt"), mock.patch(
                "comptes.nita.requests.post", return_value=rep) as post:
            for _ in range(2):
                nita_check_status(request_id="FAH-1", reference="ACH1", telephone_nita="0022790000001", montant=2000)
        p1, p2 = (c.kwargs["json"] for c in post.call_args_list)
        self.assertNotEqual(p1, p2)  # NITA rejette un corps identique à un précédent
        self.assertEqual((p1["codeAchat"], p1["requestId"]), (p2["codeAchat"], p2["requestId"]))

    def test_solde_lu_en_get(self):
        a, b = self.appel({"status": "Success", "code": 200, "data": 12500.5})
        with a, b as req:
            r = nita_solde()
        self.assertEqual(r["solde"], 12500.5)
        self.assertEqual(req.call_args.args[0], "GET")

    def test_solde_en_erreur(self):
        a, b = self.appel({"status": "error", "code": 401, "message": "non autorisé"}, status=401)
        with a, b, self.assertRaises(NitaError):
            nita_solde()


class AnnulationParcoursTests(ParcoursTests):
    # On réutilise l'outillage de ParcoursTests (sans rejouer ses tests).
    def annuler(self, rid):
        return self.c.post("/api/eleve/nita/annuler/", {"requestId": rid}, format="json")

    def annul_patch(self, ok=True):
        return mock.patch("comptes.nita_views.nita_annuler_achat",
                          return_value=ResultatAnnulation(ok, "t", "resume"))

    def test_annulation_puis_nouvelle_reference(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "0", "pas encore réglé")), self.annul_patch() as an:
            r = self.annuler(rid)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data["annule"])
        an.assert_called_once()
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "annule")  # historique conservé
        self.assertIsNone(self.abo())
        self.sms.assert_not_called()
        r2 = self.initier()
        self.assertEqual(r2.status_code, 201)
        self.assertNotEqual(r2.data["requestId"], rid)
        self.assertEqual(PaiementNita.objects.count(), 2)

    def test_deja_paye_credite_et_n_annule_pas(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "1", "réglé")), self.annul_patch() as an:
            r = self.annuler(rid)
        self.assertEqual(r.status_code, 409)
        an.assert_not_called()
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "confirme")
        self.assertIsNotNone(self.abo())
        self.assertEqual(self.sms.call_count, 1)

    def test_etat_non_reconnu_bloque_l_annulation(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "7", "?")), self.annul_patch() as an:
            r = self.annuler(rid)
        self.assertEqual(r.status_code, 409)
        an.assert_not_called()
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "en_attente")

    def test_annulation_non_confirmee_par_nita_ne_change_rien(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "0", "pas encore réglé")), self.annul_patch(ok=False):
            r = self.annuler(rid)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "en_attente")

    def test_nita_injoignable(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "0", "pas encore réglé")), mock.patch(
                "comptes.nita_views.nita_annuler_achat", side_effect=NitaError("x")):
            # Erreur d'annulation : le statut réel est relu (non payé) et rien ne change.
            self.assertEqual(self.annuler(rid).status_code, 409)
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "en_attente")

    def test_erreur_d_annulation_mais_nita_dit_annule(self):
        rid = self.initier().data["requestId"]
        etats = iter([self.donnees_pour(rid, "0"), self.donnees_pour(rid, "2")])
        def faux(**kw):
            from comptes.nita import ResultatStatut, interpreter_statut_achat as it
            e, r = it(next(etats), request_id=kw["request_id"], reference=kw["reference"], montant=kw["montant"])
            return ResultatStatut(e, r, "resume")
        with mock.patch("comptes.nita_views.nita_check_status", side_effect=faux), mock.patch(
                "comptes.nita_views.nita_annuler_achat", side_effect=NitaError("timeout")):
            self.assertEqual(self.annuler(rid).status_code, 200)
        self.assertEqual(PaiementNita.objects.get(request_id=rid).statut, "annule")

    def test_erreur_d_annulation_mais_paiement_arrive(self):
        rid = self.initier().data["requestId"]
        etats = iter([self.donnees_pour(rid, "0"), self.donnees_pour(rid, "1", "", phonePayeur="22796648383")])
        def faux(**kw):
            from comptes.nita import ResultatStatut, interpreter_statut_achat as it
            e, r = it(next(etats), request_id=kw["request_id"], reference=kw["reference"], montant=kw["montant"])
            return ResultatStatut(e, r, "resume", "+227****83")
        with mock.patch("comptes.nita_views.nita_check_status", side_effect=faux), mock.patch(
                "comptes.nita_views.nita_annuler_achat", side_effect=NitaError("500")):
            self.assertEqual(self.annuler(rid).status_code, 409)
        p = PaiementNita.objects.get(request_id=rid)
        self.assertEqual((p.statut, p.payeur_masque), ("confirme", "+227****83"))
        self.assertEqual(self.sms.call_count, 1)

    def test_callback_get_transaction_id_est_le_code_achat(self):
        rid = self.initier().data["requestId"]
        c = APIClient()  # PUBLIC : aucune authentification
        with self.check(self.donnees_pour(rid, "0")):
            r = c.get(f"/api/nita/callback/?status=1&transaction_id={REF}")
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(self.abo())  # status=1 dans l'URL ne prouve rien
        self.sms.assert_not_called()
        with self.check(self.donnees_pour(rid, "1")):
            c.get(f"/api/nita/callback/?status=1&transaction_id={REF}")
            c.get(f"/api/nita/callback/?status=1&transaction_id={REF}")
        self.assertIsNotNone(self.abo())
        self.assertEqual(self.sms.call_count, 1)
        self.assertEqual(c.get("/api/nita/callback/?transaction_id=INCONNU").status_code, 200)

    def test_code_bloque_conserve_sans_credit(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "3")):
            r = self.verifier(rid)
        self.assertEqual(r.data["etat"], "bloque")
        self.assertIsNone(self.abo())

    def test_rapprochement_ne_credite_que_le_paye(self):
        from django.core.management import call_command
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "0")), mock.patch("comptes.management.commands.nita_rapprocher.time.sleep"):
            call_command("nita_rapprocher", stdout=mock.Mock())
        self.assertIsNone(self.abo())
        PaiementNita.objects.update(derniere_verification=None)
        with self.check(self.donnees_pour(rid, "1")), mock.patch("comptes.management.commands.nita_rapprocher.time.sleep"):
            call_command("nita_rapprocher", stdout=mock.Mock())
            call_command("nita_rapprocher", stdout=mock.Mock())
        self.assertIsNotNone(self.abo())
        self.assertEqual(self.sms.call_count, 1)

    def test_paiement_d_un_autre_eleve_et_double_annulation(self):
        rid = self.initier().data["requestId"]
        autre = User.objects.create_user("+22790000002", "x", statut=User.Statut.ACTIF, nom="A", prenom="B")
        c2 = APIClient(); c2.force_authenticate(autre)
        self.assertEqual(c2.post("/api/eleve/nita/annuler/", {"requestId": rid}, format="json").status_code, 404)
        with self.check(self.donnees_pour(rid, "0", "pas encore réglé")), self.annul_patch() as an:
            self.annuler(rid)
            self.assertEqual(self.annuler(rid).status_code, 200)  # idempotent
        an.assert_called_once()

    def test_etat_ne_reprend_pas_un_paiement_annule(self):
        rid = self.initier().data["requestId"]
        with self.check(self.donnees_pour(rid, "0", "x")), self.annul_patch():
            self.annuler(rid)
        self.assertIsNone(self.c.get("/api/eleve/nita/etat/").data["paiement"])

    @override_settings(NITA_ENABLED=False)
    def test_desactive(self):
        self.assertEqual(self.annuler("FAH-X").status_code, 503)


# Les tests hérités de ParcoursTests ne sont pas rejoués ici.
for _n in [n for n in dir(ParcoursTests) if n.startswith("test_")]:
    if not hasattr(AnnulationParcoursTests.__dict__.get(_n), "__call__"):
        setattr(AnnulationParcoursTests, _n, None)


class AdminNitaTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("+22790000010", "x", statut=User.Statut.ACTIF, role=User.Role.ADMIN, nom="Ad", prenom="Min")
        self.eleve = User.objects.create_user("+22790000011", "x", statut=User.Statut.ACTIF, nom="Kane", prenom="Omar")
        now = timezone.now()
        mk = lambda rid, st, **kw: PaiementNita.objects.create(
            user=self.eleve, telephone="+22790000011", montant=2000, duree_jours=30,
            request_id=rid, reference_nita="ACH" + rid, statut=st, **kw)
        mk("R1", "confirme", date_confirmation=now)
        mk("R2", "confirme", date_confirmation=now - timezone.timedelta(days=90))
        mk("R3", "en_attente"); mk("R4", "annule"); mk("R5", "echoue")
        self.c = APIClient(); self.c.force_authenticate(self.admin)

    def test_reserve_aux_admins(self):
        e = APIClient(); e.force_authenticate(self.eleve)
        for p in ("resume", "solde", "transactions", "export"):
            self.assertEqual(e.get(f"/api/admin/nita/{p}/").status_code, 403)
            self.assertIn(APIClient().get(f"/api/admin/nita/{p}/").status_code, (401, 403))

    def test_resume(self):
        d = self.c.get("/api/admin/nita/resume/").data
        self.assertEqual((d["total_confirme"], d["nombre_confirme"], d["aujourdhui"], d["ce_mois"]), (4000, 2, 2000, 2000))
        self.assertEqual(d["par_statut"]["annule"]["nombre"], 1)
        self.assertIsNone(d["commissions"])

    def test_transactions_filtre_et_masquage(self):
        d = self.c.get("/api/admin/nita/transactions/?statut=annule").data
        self.assertEqual(d["total"], 1)
        self.assertNotIn("90000011", str(d))
        self.assertEqual(self.c.get("/api/admin/nita/transactions/?q=ACHR3").data["total"], 1)
        self.assertEqual(self.c.get("/api/admin/nita/transactions/").data["total"], 5)

    def test_export_csv(self):
        r = self.c.get("/api/admin/nita/export/")
        self.assertEqual(r.status_code, 200)
        t = r.content.decode("utf-8-sig")
        self.assertEqual(len(t.strip().splitlines()), 6)
        self.assertNotIn("90000011", t)

    @override_settings(NITA_MOCK=False)
    def test_solde_reel_et_erreur(self):
        with mock.patch("comptes.admin_nita_views.nita_solde", return_value={"solde": 1500.0, "brut": "{}"}):
            d = self.c.get("/api/admin/nita/solde/").data
        self.assertEqual(d["solde"], 1500.0)
        with mock.patch("comptes.admin_nita_views.nita_solde", side_effect=NitaError("boom")):
            self.assertEqual(self.c.get("/api/admin/nita/solde/").status_code, 502)
