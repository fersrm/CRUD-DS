from unittest.mock import patch
from django.db import OperationalError
from django.test import TestCase, override_settings

@override_settings(SECURE_SSL_REDIRECT=False)
class HealthTests(TestCase):
    def test_health_exposes_revision_without_secrets(self):
        with patch.dict("os.environ", {"RENDER_GIT_COMMIT": "a" * 40}):
            response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "revision": "a" * 40})
        self.assertIn("no-store", response["Cache-Control"])

    def test_database_failure_returns_503_without_exception_detail(self):
        with patch("core.health.connection.cursor", side_effect=OperationalError("private detail")):
            response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})
