import json
from unittest import mock

from django.core.mail import EmailMessage
from django.test import SimpleTestCase, TestCase, override_settings


class HealthTests(TestCase):
    def test_healthz_ok_without_db(self):
        for path in ("/healthz/", "/healthz"):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200, path)
            self.assertEqual(resp.json()["status"], "ok")

    def test_healthz_deep_check(self):
        self.assertEqual(self.client.get("/healthz/?db=1").json()["db"], "ok")

    def test_healthz_head_allowed(self):
        self.assertEqual(self.client.head("/healthz/").status_code, 200)


class _Resp:
    status = 201
    def __enter__(self): return self
    def __exit__(self, *a): return False


class BrevoBackendTests(SimpleTestCase):
    @override_settings(EMAIL_BACKEND="core.brevo_backend.BrevoEmailBackend", BREVO_API_KEY="k",
                       DEFAULT_FROM_EMAIL="NZDEV <hello@example.com>")
    def test_payload(self):
        seen = {}

        def fake(req, timeout=None):
            seen["req"] = req
            return _Resp()

        with mock.patch("core.brevo_backend.urllib.request.urlopen", fake):
            sent = EmailMessage("Subj", "Body", None, ["to@example.com"], reply_to=["v@example.com"]).send()
        self.assertEqual(sent, 1)
        body = json.loads(seen["req"].data)
        self.assertEqual(body["sender"], {"email": "hello@example.com", "name": "NZDEV"})
        self.assertEqual(body["to"], [{"email": "to@example.com"}])
        self.assertEqual(body["replyTo"], {"email": "v@example.com"})
        self.assertEqual(body["textContent"], "Body")
        self.assertEqual(seen["req"].get_header("Api-key"), "k")
