from unittest import mock

from django.db.utils import OperationalError
from django.test import TestCase, override_settings

CLE = "x" * 40


class SondeSanteTests(TestCase):
    def test_ok_sans_authentification(self):
        r = self.client.get("/api/sante/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"statut": "ok"})

    def test_base_injoignable_donne_503_sans_detail(self):
        with mock.patch("config.sante.connection") as conn:
            conn.cursor.side_effect = OperationalError("secret-host: connexion refusee")
            r = self.client.get("/api/sante/")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.json(), {"statut": "indisponible"})
        self.assertNotIn("secret-host", r.content.decode())

    def test_post_refuse(self):
        self.assertEqual(self.client.post("/api/sante/").status_code, 405)

    @override_settings(DEBUG=False, SECURE_SSL_REDIRECT=True, SECURE_REDIRECT_EXEMPT=[r"^api/sante/$"], ALLOWED_HOSTS=["localhost"])
    def test_sonde_http_sans_redirection_https(self):
        self.assertEqual(self.client.get("/api/sante/", HTTP_HOST="localhost").status_code, 200)
        self.assertEqual(self.client.get("/api/eleve/aide/demandes/", HTTP_HOST="localhost").status_code, 301)


class VerrouRecetteTests(TestCase):
    def test_inactif_sans_cle(self):
        with override_settings(RECETTE_CLE_ACCES=""):
            self.assertNotEqual(self.client.get("/api/eleve/aide/demandes/").status_code, 403)

    @override_settings(RECETTE_CLE_ACCES=CLE)
    def test_refuse_sans_en_tete(self):
        r = self.client.get("/api/eleve/aide/demandes/")
        self.assertEqual(r.status_code, 403)

    @override_settings(RECETTE_CLE_ACCES=CLE)
    def test_refuse_mauvaise_cle_et_admin_et_statiques(self):
        for chemin in ("/api/eleve/aide/demandes/", "/admin/login/", "/api/auth/login/"):
            r = self.client.get(chemin, HTTP_X_FAHIMTA_ACCES="y" * 40)
            self.assertEqual(r.status_code, 403, chemin)

    @override_settings(RECETTE_CLE_ACCES=CLE)
    def test_accepte_bonne_cle(self):
        r = self.client.get("/api/eleve/aide/demandes/", HTTP_X_FAHIMTA_ACCES=CLE)
        self.assertEqual(r.status_code, 401)   # passe le verrou, puis refus d'authentification normal

    @override_settings(RECETTE_CLE_ACCES=CLE, NITA_ENABLED=True)
    def test_callback_nita_atteint_sans_en_tete_mais_rien_d_autre_nita(self):
        r = self.client.post("/api/nita/callback/", {"requestId": "inconnu"}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"detail": "requestId inconnu."})   # a passé le verrou ; aucun crédit possible
        for chemin in ("/api/nita/callback", "/api/nita/callback/x/", "/api/nita/mock/confirmer/", "/api/eleve/nita/verifier/"):
            self.assertEqual(self.client.post(chemin).status_code, 403, chemin)

    @override_settings(RECETTE_CLE_ACCES=CLE)
    def test_sonde_toujours_libre(self):
        self.assertEqual(self.client.get("/api/sante/").status_code, 200)


def _routes(patterns, prefix=""):
    """Tous les chemins déclarés (converters remplacés par des valeurs plausibles)."""
    import re
    from django.urls import URLPattern, URLResolver
    for p in patterns:
        brut = prefix + str(p.pattern)
        if isinstance(p, URLResolver):
            yield from _routes(p.url_patterns, brut)
        elif isinstance(p, URLPattern):
            chemin = re.sub(r"<int:[^>]+>", "1", brut)
            chemin = re.sub(r"<[a-z]+:[^>]+>", "x", chemin)
            chemin = re.sub(r"<[^>]+>", "x", chemin)
            if "(?P" in chemin or "^" in chemin:
                continue
            yield "/" + chemin


@override_settings(RECETTE_CLE_ACCES=CLE)
class VerrouCouvreToutesLesRoutesTests(TestCase):
    def test_aucune_route_ne_repond_sans_la_cle(self):
        from config.urls import urlpatterns
        chemins = sorted(set(_routes(urlpatterns)) - {"/api/sante/", "/api/nita/callback/"})   # seules routes libres (voir CHEMINS_LIBRES)
        self.assertGreater(len(chemins), 100)          # on couvre bien l'ensemble de l'API
        for chemin in chemins:
            for methode in ("get", "post", "put", "patch", "delete", "options"):
                r = getattr(self.client, methode)(chemin)
                self.assertEqual(r.status_code, 403, f"{methode.upper()} {chemin}")
                self.assertEqual(r.json(), {"detail": "Accès restreint."})   # aucune donnée, message unique

    def test_contournements_courants_refuses(self):
        for kw in ({"HTTP_X_FORWARDED_FOR": "127.0.0.1"}, {"HTTP_HOST": "localhost"}, {"HTTP_X_FAHIMTA_ACCES": ""},
                   {"HTTP_AUTHORIZATION": "Bearer eyJ"}, {"HTTP_X_FAHIMTA_ACCES": CLE + "x"}, {"HTTP_X_FAHIMTA_ACCES": CLE[:-1]}):
            self.assertEqual(self.client.get("/api/auth/me/", **kw).status_code, 403, kw)
        self.assertEqual(self.client.get("/api/auth/me/?X-Fahimta-Acces=" + CLE).status_code, 403)
        self.assertEqual(self.client.get("/api/sante//").status_code, 403)       # variante de chemin
        self.assertEqual(self.client.get("/api/SANTE/").status_code, 403)
