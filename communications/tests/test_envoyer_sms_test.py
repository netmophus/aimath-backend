from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

NUM = "22790000000"
CONF = "ENVOYER-90000000"
LAM = dict(LAM_SMS_URL="https://lam.invalide/api", LAM_ACCOUNTID="ACC-SECRET", LAM_PASSWORD="PWD-SECRET", LAM_DEFAULT_SENDER="softlink")


def lancer(**kw):
    out = StringIO()
    call_command("envoyer_sms_test", stdout=out, **kw)
    return out.getvalue()


@override_settings(SMS_MOCK=False, SMS_TEST_NUMERO_AUTORISE="+22790000000", **LAM)
class EnvoyerSmsTestTests(TestCase):
    def test_essai_a_blanc_n_envoie_rien(self):
        with mock.patch("requests.post") as post:
            sortie = lancer(numero=NUM)
        post.assert_not_called()
        self.assertIn("Essai à blanc", sortie)
        self.assertNotIn("90000000", sortie)
        self.assertNotIn("SECRET", sortie)

    def test_plusieurs_numeros_refuses(self):
        with mock.patch("requests.post") as post, self.assertRaises(CommandError):
            lancer(numero="22790000000,22791111111", envoi_reel=True, confirmer=CONF)
        post.assert_not_called()

    def test_numero_non_autorise_refuse(self):
        with mock.patch("requests.post") as post, self.assertRaises(CommandError):
            lancer(numero="22791111111", envoi_reel=True, confirmer="ENVOYER-91111111")
        post.assert_not_called()

    @override_settings(SMS_TEST_NUMERO_AUTORISE="")
    def test_aucune_autorisation_configuree(self):
        with mock.patch("requests.post") as post, self.assertRaises(CommandError):
            lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        post.assert_not_called()

    def test_confirmation_absente_ou_fausse(self):
        for conf in ("", "ENVOYER-91111111", "oui"):
            with mock.patch("requests.post") as post, self.assertRaises(CommandError):
                lancer(numero=NUM, envoi_reel=True, confirmer=conf)
            post.assert_not_called()

    @override_settings(SMS_MOCK=True)
    def test_refuse_si_mock_actif(self):
        with mock.patch("requests.post") as post, self.assertRaises(CommandError):
            lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        post.assert_not_called()

    @override_settings(LAM_PASSWORD="")
    def test_refuse_si_configuration_incomplete(self):
        with mock.patch("requests.post") as post, self.assertRaises(CommandError):
            lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        post.assert_not_called()

    def test_envoi_reel_une_seule_requete_masque_numero_et_secrets(self):
        rep = mock.Mock(ok=True, status_code=200, text='{"messageid":"REF-1","echo":"ACC-SECRET"}')
        rep.json.return_value = {"messageid": "REF-1", "echo": "ACC-SECRET"}
        with mock.patch("requests.post", return_value=rep) as post:
            sortie = lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        self.assertEqual(post.call_count, 1)
        self.assertEqual(post.call_args.kwargs["json"]["to"], NUM)
        self.assertIn("accepte", sortie)
        self.assertIn("REF-1", sortie)
        self.assertNotIn("SECRET", sortie)
        self.assertNotIn("90000000", sortie)

    def test_refus_lam(self):
        rep = mock.Mock(ok=False, status_code=401, text="refus")
        rep.json.side_effect = ValueError
        with mock.patch("requests.post", return_value=rep) as post, self.assertRaises(CommandError):
            lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        self.assertEqual(post.call_count, 1)

    def test_delai_depasse_est_incertain_sans_relance(self):
        import requests
        with mock.patch("requests.post", side_effect=requests.ReadTimeout()) as post:
            with self.assertRaises(CommandError) as ctx:
                lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        self.assertEqual(post.call_count, 1)
        self.assertIn("INCERTAIN", str(ctx.exception))

    def test_injoignable_non_envoye_sans_relance(self):
        import requests
        with mock.patch("requests.post", side_effect=requests.ConnectionError()) as post:
            with self.assertRaises(CommandError) as ctx:
                lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        self.assertEqual(post.call_count, 1)
        self.assertIn("non_envoye", str(ctx.exception))

    def test_aucune_file_touchee(self):
        from communications.models import MessageSms, TentativeSms
        from recuperation.models import EnvoiCodeSms
        rep = mock.Mock(ok=True, status_code=200, text="{}")
        rep.json.return_value = {}
        with mock.patch("requests.post", return_value=rep):
            lancer(numero=NUM, envoi_reel=True, confirmer=CONF)
        self.assertEqual((MessageSms.objects.count(), TentativeSms.objects.count(), EnvoiCodeSms.objects.count()), (0, 0, 0))
