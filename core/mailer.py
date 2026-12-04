"""Lead notifications: email + WhatsApp Business + NZChat. The lead is always saved first;
notifications run in the background and never block or break the visitor's request."""
import hashlib
import hmac
import json
import logging
import re
import threading
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import close_old_connections, transaction
from django.template.loader import render_to_string

from .models import SiteSettings

log = logging.getLogger(__name__)
TIMEOUT = 15


class NotConfigured(Exception):
    """Raised when a channel has no credentials yet (recorded as 'skipped', not as an error)."""


def _post(url, raw, headers):
    req = urllib.request.Request(url, data=raw, headers={"Content-Type": "application/json", **headers}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code}: {exc.read().decode(errors='replace')[:300]}") from exc


def _confirmation(obj):
    ctx = {"name": obj.name, "kind": "application" if hasattr(obj, "skills") else "enquiry"}
    msg = EmailMultiAlternatives("We received your message - NZDEV", render_to_string("core/email/confirmation.txt", ctx),
                                 settings.DEFAULT_FROM_EMAIL, [obj.email])
    msg.attach_alternative(render_to_string("core/email/confirmation.html", ctx), "text/html")
    msg.send()


def _email(obj):
    to = SiteSettings.load().notify_email or settings.LEAD_NOTIFY_EMAIL
    if not to:
        raise NotConfigured("No notification email configured.")
    subject, body = obj.notification()
    EmailMultiAlternatives(subject, body, settings.DEFAULT_FROM_EMAIL, [to], reply_to=[obj.email]).send()
    if settings.SEND_CONFIRMATIONS:
        _confirmation(obj)


def _clean(text, limit=900):
    """WhatsApp template parameters cannot contain newlines, tabs or runs of spaces."""
    return re.sub(r"\s+", " ", text or "").strip()[:limit] or "-"


def _whatsapp(obj):
    if not (settings.WHATSAPP_TOKEN and settings.WHATSAPP_PHONE_NUMBER_ID and settings.WHATSAPP_TO):
        raise NotConfigured("WhatsApp is not configured.")
    url = f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    if settings.WHATSAPP_TEMPLATE_NAME:  # recommended: works any time, needs a Meta-approved template
        payload = {"messaging_product": "whatsapp", "to": settings.WHATSAPP_TO, "type": "template",
                   "template": {"name": settings.WHATSAPP_TEMPLATE_NAME,
                                "language": {"code": settings.WHATSAPP_TEMPLATE_LANG},
                                "components": [{"type": "body",
                                                "parameters": [{"type": "text", "text": _clean(p)} for p in obj.whatsapp_params()]}]}}
    else:  # free-form: only delivered inside the 24-hour window after you message the business number
        payload = {"messaging_product": "whatsapp", "to": settings.WHATSAPP_TO, "type": "text",
                   "text": {"body": obj.whatsapp_text()[:4000]}}
    _post(url, json.dumps(payload).encode(), {"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"})


def _nzchat(obj):
    if not settings.NZCHAT_WEBHOOK_URL:
        raise NotConfigured("NZChat is not connected yet.")
    raw = json.dumps(obj.nzchat_payload(), separators=(",", ":")).encode()
    headers = {}
    if settings.NZCHAT_API_KEY:
        headers["Authorization"] = f"Bearer {settings.NZCHAT_API_KEY}"
    if settings.NZCHAT_SECRET:  # lets NZChat verify the request really came from the NZDEV site
        headers["X-NZDEV-Signature"] = "sha256=" + hmac.new(settings.NZCHAT_SECRET.encode(), raw, hashlib.sha256).hexdigest()
    _post(settings.NZCHAT_WEBHOOK_URL, raw, headers)


CHANNELS = {"email": _email, "whatsapp": _whatsapp, "nzchat": _nzchat}


def deliver(obj):
    """Run every channel that has not already succeeded. Safe to call again as a retry."""
    for name, send in CHANNELS.items():
        if name not in obj.channels:
            status, error = "skipped", "Not used for this item."
        elif getattr(obj, f"{name}_status") == "sent":
            continue
        else:
            try:
                send(obj)
                status, error = "sent", ""
            except NotConfigured as exc:
                status, error = "skipped", str(exc)
            except Exception as exc:  # noqa: BLE001 - recorded so it can be retried
                log.exception("%s delivery failed for %s", name, obj)
                status, error = "failed", str(exc)[:500]
        setattr(obj, f"{name}_status", status)
        setattr(obj, f"{name}_error", error)
    obj.save(update_fields=[f"{n}_{k}" for n in CHANNELS for k in ("status", "error")])


def _worker(model, pk):
    try:
        deliver(model.objects.get(pk=pk))
    finally:
        close_old_connections()


def deliver_in_background(obj):
    """Starts after the DB commit, so the worker always finds the saved row."""
    transaction.on_commit(lambda: threading.Thread(target=_worker, args=(type(obj), obj.pk), daemon=True).start())
