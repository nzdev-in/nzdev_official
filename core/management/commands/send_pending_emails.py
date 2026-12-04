from django.core.management.base import BaseCommand
from django.db.models import Q

from core.mailer import deliver
from core.models import Application, Lead

RETRY = ["pending", "failed"]


class Command(BaseCommand):
    help = "Retry notifications (email / WhatsApp / NZChat) that are pending or failed. Run on a schedule."

    def handle(self, *args, **options):
        count = 0
        for model in (Lead, Application):
            q = Q(email_status__in=RETRY) | Q(whatsapp_status__in=RETRY) | Q(nzchat_status__in=RETRY)
            for obj in model.objects.filter(q):
                deliver(obj)
                count += 1
        self.stdout.write(f"Processed {count} item(s).")
