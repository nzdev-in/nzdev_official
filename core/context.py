from datetime import date

from .models import Division, Service, SiteSettings


def site(request):
    return {
        "site": SiteSettings.load(),
        "nav_services": Service.objects.filter(is_published=True),
        "active_divisions": Division.objects.filter(is_active=True),
        "year": date.today().year,
    }
