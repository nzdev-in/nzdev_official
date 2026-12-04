from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ApplicationForm, ContactForm
from .mailer import deliver_in_background
from .models import CaseStudy, Job, LegalPage, Office, Post, Service, TeamMember

LIMIT_MESSAGE = "Too many submissions from your connection. Please try again later."


def rate_limited(request, limit=5, window=3600):
    ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", "?")
    key = f"rl:{ip}"
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, window)
    return False


def home(request):
    return render(request, "core/home.html", {
        "services": Service.objects.filter(is_published=True),
        "cases": CaseStudy.objects.filter(is_published=True)[:3],
        "posts": Post.objects.filter(is_published=True)[:3],
    })


def group(request):
    return render(request, "core/group.html", {"team": TeamMember.objects.filter(is_published=True)})


def services(request):
    return render(request, "core/services.html", {"services": Service.objects.filter(is_published=True)})


def service(request, slug):
    return render(request, "core/service_detail.html", {"service": get_object_or_404(Service, slug=slug, is_published=True)})


def work(request):
    return render(request, "core/work.html", {"cases": CaseStudy.objects.filter(is_published=True)})


def work_detail(request, slug):
    return render(request, "core/work_detail.html", {"case": get_object_or_404(CaseStudy, slug=slug, is_published=True)})


def newsroom(request):
    return render(request, "core/news.html", {"posts": Post.objects.filter(is_published=True)})


def news_detail(request, slug):
    return render(request, "core/news_detail.html", {"post": get_object_or_404(Post, slug=slug, is_published=True)})


def global_presence(request):
    return render(request, "core/global.html", {"offices": Office.objects.filter(is_published=True)})


def legal(request, slug):
    return render(request, "core/legal.html", {"page": get_object_or_404(LegalPage, slug=slug)})


def careers(request):
    return render(request, "core/careers.html", {"jobs": Job.objects.filter(is_open=True)})


def apply(request, slug=None):
    job = get_object_or_404(Job, slug=slug, is_open=True) if slug else None
    if request.method == "POST":
        form = ApplicationForm(request.POST)
        if form.is_valid():
            if rate_limited(request):
                form.add_error(None, LIMIT_MESSAGE)
            else:
                application = form.save(commit=False)
                application.job = job
                application.save()
                deliver_in_background(application)
                return redirect("core:thanks")
    else:
        form = ApplicationForm()
    return render(request, "core/apply.html", {"job": job, "form": form})


ENQUIRY_PAGES = {
    "contact": {"title": "Contact NZDEV", "kicker": "Contact", "topic": None,
                "intro": "Tell us about your project or question. We read every message and reply with a clear next step."},
    "partners": {"title": "Partner with NZDEV", "kicker": "Partners", "topic": "partner",
                 "intro": "We welcome partnerships with technology companies, agencies and organisations. Tell us how we could work together."},
    "investors": {"title": "Investor enquiries", "kicker": "Investors", "topic": "investor",
                  "intro": "NZDEV is a newly started group. If you would like to learn about our plans, send us a note and we will be in touch."},
}


def enquiry(request, page="contact"):
    cfg = ENQUIRY_PAGES[page]
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            if rate_limited(request):
                form.add_error(None, LIMIT_MESSAGE)
            else:
                lead = form.save()
                deliver_in_background(lead)
                return redirect("core:thanks")
    else:
        initial = {"topic": cfg["topic"] or request.GET.get("topic") or "client"}
        chosen = Service.objects.filter(slug=request.GET.get("service", ""), is_published=True).first()
        if chosen:
            initial["service"] = chosen.pk
        form = ContactForm(initial=initial)
    return render(request, "core/enquiry.html", {"form": form, "cfg": cfg})


def thanks(request):
    return render(request, "core/thanks.html")


def robots(request):
    # The sitemap URL is built directly (the sitemap route lives inside the "core" namespace).
    body = ("User-agent: *\nDisallow: /admin/\nDisallow: /healthz/\n"
            f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}\n")
    return HttpResponse(body, content_type="text/plain")
