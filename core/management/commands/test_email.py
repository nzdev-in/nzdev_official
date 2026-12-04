from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Send a test email: python manage.py test_email you@example.com"

    def add_arguments(self, parser):
        parser.add_argument("to")

    def handle(self, *args, to, **options):
        self.stdout.write(f"Backend: {settings.EMAIL_BACKEND}  Host: {settings.EMAIL_HOST or '(none)'}  From: {settings.DEFAULT_FROM_EMAIL}")
        send_mail("NZDEV email test", "If you can read this, production email works.", settings.DEFAULT_FROM_EMAIL, [to])
        self.stdout.write(self.style.SUCCESS("Sent. Check the inbox (and spam folder)."))
