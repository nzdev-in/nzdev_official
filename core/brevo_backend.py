"""Django email backend that sends through Brevo's HTTPS API (port 443).
Needed because Render's free plan blocks SMTP ports 25/465/587."""
import json
import urllib.error
import urllib.request
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

API_URL = "https://api.brevo.com/v3/smtp/email"


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        if not settings.BREVO_API_KEY:
            if self.fail_silently:
                return 0
            raise RuntimeError("BREVO_API_KEY is not set.")
        sent = 0
        for message in email_messages:
            try:
                self._send(message)
                sent += 1
            except Exception:
                if not self.fail_silently:
                    raise
        return sent

    def _send(self, message):
        name, address = parseaddr(message.from_email or settings.DEFAULT_FROM_EMAIL)
        sender = {"email": address}
        if name:
            sender["name"] = name
        payload = {"sender": sender, "to": [{"email": parseaddr(a)[1]} for a in message.to], "subject": message.subject}
        if message.cc:
            payload["cc"] = [{"email": parseaddr(a)[1]} for a in message.cc]
        if message.reply_to:
            payload["replyTo"] = {"email": parseaddr(message.reply_to[0])[1]}
        html = next((content for content, mime in getattr(message, "alternatives", []) if mime == "text/html"), None)
        # Brevo accepts ONE body type per request: HTML if we have it, otherwise plain text.
        if html:
            payload["htmlContent"] = html
        else:
            payload["textContent"] = message.body
        request = urllib.request.Request(
            API_URL, data=json.dumps(payload).encode(), method="POST",
            headers={"api-key": settings.BREVO_API_KEY, "accept": "application/json", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=settings.EMAIL_TIMEOUT):
                pass
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"Brevo HTTP {exc.code}: {exc.read().decode(errors='replace')[:300]}") from exc
