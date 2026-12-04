import json
import time
from unittest import mock

from django.core import mail
from django.core.management import call_command
from django.core.signing import TimestampSigner
from django.test import TestCase, override_settings
from django.urls import reverse

from .mailer import deliver
from .models import Lead, Service, SiteSettings


def signed_old():
    return TimestampSigner(salt="nz-forms").sign(str(int(time.time()) - 60))


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", LEAD_NOTIFY_EMAIL="team@example.com")
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content")

    def test_public_pages_load(self):
        for name in ["home", "group", "services", "work", "newsroom", "careers", "apply", "global",
                     "contact", "partners", "investors", "thanks"]:
            self.assertEqual(self.client.get(reverse(f"core:{name}")).status_code, 200, name)
        self.assertEqual(self.client.get(reverse("core:legal", args=["privacy"])).status_code, 200)
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)
        self.assertEqual(self.client.get("/robots.txt").status_code, 200)

    def test_services_seeded_and_detail(self):
        s = Service.objects.first()
        self.assertEqual(self.client.get(s.get_absolute_url()).status_code, 200)

    def test_no_contact_details_published_by_default(self):
        site = SiteSettings.load()
        self.assertEqual((site.public_email, site.phone, site.whatsapp), ("", "", ""))

    def _post(self, **extra):
        data = {"name": "Ada", "email": "ada@example.com", "topic": "client", "message": "Hello", "ts": signed_old(), "website": ""}
        data.update(extra)
        return self.client.post(reverse("core:contact"), data)

    def test_valid_enquiry_saves_and_emails(self):
        # The patch must stay active while the on-commit callbacks run, so the worker runs in this thread.
        with mock.patch("threading.Thread.start", lambda self: self.run()), self.captureOnCommitCallbacks(execute=True):
            resp = self._post()
        self.assertRedirects(resp, reverse("core:thanks"))
        lead = Lead.objects.get()
        lead.refresh_from_db()
        self.assertEqual(lead.email_status, "sent")
        self.assertEqual(len(mail.outbox), 1)

    def test_honeypot_blocks_bots(self):
        self._post(website="http://spam.example")
        self.assertEqual(Lead.objects.count(), 0)

    def test_instant_submit_blocked(self):
        fresh = TimestampSigner(salt="nz-forms").sign(str(int(time.time())))
        self._post(ts=fresh)
        self.assertEqual(Lead.objects.count(), 0)

    @override_settings(WHATSAPP_TOKEN="t", WHATSAPP_PHONE_NUMBER_ID="123", WHATSAPP_TO="919915602951",
                       WHATSAPP_TEMPLATE_NAME="lead_alert", NZCHAT_WEBHOOK_URL="https://nzchat.example/hook", NZCHAT_SECRET="s")
    def test_whatsapp_and_nzchat_payloads(self):
        lead = Lead.objects.create(name="Ada", email="ada@example.com", message="Line1\n\nLine2")
        with mock.patch("core.mailer._post") as post:
            deliver(lead)
        lead.refresh_from_db()
        self.assertEqual((lead.email_status, lead.whatsapp_status, lead.nzchat_status), ("sent", "sent", "sent"))
        calls = [c.args for c in post.call_args_list]
        self.assertIn("/123/messages", calls[0][0])
        wa = json.loads(calls[0][1])
        self.assertEqual(wa["template"]["name"], "lead_alert")
        self.assertEqual(wa["template"]["components"][0]["parameters"][3]["text"], "Line1 Line2")
        self.assertTrue(calls[1][2]["X-NZDEV-Signature"].startswith("sha256="))

    def test_unconfigured_channels_are_skipped(self):
        lead = Lead.objects.create(name="A", email="a@example.com", message="m")
        deliver(lead)
        lead.refresh_from_db()
        self.assertEqual((lead.whatsapp_status, lead.nzchat_status), ("skipped", "skipped"))
