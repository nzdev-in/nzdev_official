from django.core.management.base import BaseCommand

from core.models import Division, LegalPage, Service, SiteSettings

SERVICES = [
    ("ai-ml-intelligent-apps", "AI & ML Intelligent Apps", "fa-solid fa-brain",
     "Applications with machine learning built in: prediction, recommendations, language and vision features, and smart assistants.",
     "We build applications where intelligence is part of the product, not an add-on.\n\nTypical work includes prediction and scoring, recommendation engines, document and image understanding, conversational assistants and AI features inside existing products."),
    ("neural-network-solutions", "Neural Network Solutions", "fa-solid fa-diagram-project",
     "Custom neural networks and model-assisted systems, trained for your problem and integrated into your product.",
     "When an off-the-shelf model is not enough, we design, train and evaluate neural networks for your specific data and goal.\n\nWe then integrate the model into your product and set it up so it can be monitored and improved over time."),
    ("custom-software", "Custom Software", "fa-solid fa-code",
     "Business systems, platforms, dashboards, APIs and backends built to your exact requirements.",
     "Software shaped around how your organisation actually works.\n\nWe build internal tools, customer platforms, dashboards, APIs and backend systems, with clean architecture that is ready to grow."),
    ("websites-web-platforms", "Websites & Web Platforms", "fa-solid fa-globe",
     "Design and development together: from corporate websites to full web applications.",
     "From a polished corporate website to a full web application, we handle design and engineering together.\n\nSites are fast, accessible, search-friendly and ready for multiple languages."),
    ("automation-tools", "Automation Tools", "fa-solid fa-gears",
     "Workflow automation in two forms: AI-powered where decisions are needed, rule-based where speed and reliability matter.",
     "We remove repetitive work. Where a process needs judgement, we add AI. Where it needs speed and predictability, we use clear rules.\n\nExamples include data entry and reporting, document handling, notifications and system-to-system workflows."),
    ("data-solutions", "Data Solutions", "fa-solid fa-database",
     "Data pipelines, analysis, dashboards, reporting and web scraping that turn raw data into decisions.",
     "We collect, clean, structure and analyse data, then present it so people can act on it.\n\nThis includes data pipelines, dashboards, automated reports and responsible web scraping."),
]

LEGAL = {
    "privacy": ("Privacy Policy",
        "DRAFT: replace with text reviewed by a qualified lawyer before launch.\n\n"
        "What we collect: when you contact us or apply for a role, we collect the details you submit (such as name, email, phone, country and your message or application).\n\n"
        "How we use it: only to respond to you, assess applications and run our business. We do not sell personal data.\n\n"
        "Who sees it: our team and the service providers that host the site and send email on our behalf.\n\n"
        "Retention and your rights: contact us to access, correct or delete your data.\n\n"
        "Updates: we may update this policy and will change the date when we do."),
    "terms": ("Terms of Use",
        "DRAFT: replace with text reviewed by a qualified lawyer before launch.\n\n"
        "Use of this website is subject to these terms. The content is provided for general information and does not create a contract.\n\n"
        "Project work is governed by a separate written agreement.\n\n"
        "We may update the site and these terms at any time."),
    "cookies": ("Cookie Notice",
        "DRAFT: replace with text reviewed by a qualified lawyer before launch.\n\n"
        "This site uses only what it needs to work: a small cookie that remembers your chosen language (set by the translation tool), and local storage that remembers your light or dark mode choice.\n\n"
        "When you choose a language other than English, the page is translated by Google Translate, which may set its own cookies.\n\n"
        "We do not use advertising cookies."),
}


class Command(BaseCommand):
    help = "Create starter content (safe to run more than once). No contact details, clients, numbers or team are invented."

    def handle(self, *args, **options):
        SiteSettings.load()
        tech, _ = Division.objects.get_or_create(slug="technology", defaults={
            "name": "NZDEV Technology", "is_active": True, "order": 1,
            "summary": "AI, software, web, automation and data solutions. Our first division.",
            "description": "NZDEV Technology designs and builds intelligent software for organisations around the world."})
        for i, (slug, title, icon, summary, body) in enumerate(SERVICES, start=1):
            Service.objects.get_or_create(slug=slug, defaults={"title": title, "icon": icon, "summary": summary,
                                                               "body": body, "order": i, "division": tech})
        for slug, (title, body) in LEGAL.items():
            LegalPage.objects.get_or_create(slug=slug, defaults={"title": title, "body": body})
        self.stdout.write(self.style.SUCCESS("Starter content ready."))
