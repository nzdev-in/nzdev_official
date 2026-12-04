from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class SiteSettings(models.Model):
    """Single editable record: all public contact details live here (blank = not shown)."""
    company_name = models.CharField(max_length=100, default="NZDEV")
    tagline = models.CharField(max_length=200, blank=True, default="Intelligent software, built for the world.")
    public_email = models.EmailField(blank=True, help_text="Shown publicly on the site.")
    notify_email = models.EmailField(blank=True, help_text="Private inbox that receives new enquiries and applications.")
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=20, blank=True, help_text="Digits only, with country code.")
    address = models.TextField(blank=True)
    linkedin = models.URLField(blank=True)
    x_twitter = models.URLField("X / Twitter", blank=True)
    github = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    youtube = models.URLField(blank=True)

    class Meta:
        verbose_name = verbose_name_plural = "Site settings"

    def __str__(self):
        return "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]


class Division(models.Model):
    """A business division. Add future divisions here; only active ones appear on the site."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    summary = models.CharField(max_length=250)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=40, default="fa-solid fa-microchip", help_text="Font Awesome classes")
    is_active = models.BooleanField(default=False, help_text="Untick to keep it hidden from the site.")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Service(models.Model):
    division = models.ForeignKey(Division, null=True, blank=True, on_delete=models.SET_NULL, related_name="services")
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    summary = models.CharField(max_length=250)
    body = models.TextField(blank=True, help_text="Plain text. Blank lines make paragraphs.")
    icon = models.CharField(max_length=40, default="fa-solid fa-code", help_text="Font Awesome classes")
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:service", args=[self.slug])


class CaseStudy(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    sector = models.CharField(max_length=80, blank=True)
    summary = models.CharField(max_length=250)
    body = models.TextField(blank=True)
    tags = models.CharField(max_length=200, blank=True, help_text="Comma separated")
    cover_url = models.URLField(blank=True, help_text="Optional image link")
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "-id"]
        verbose_name_plural = "case studies"

    def __str__(self):
        return self.title

    def tag_list(self):
        return [t.strip() for t in self.tags.split(",") if t.strip()]

    def get_absolute_url(self):
        return reverse("core:work_detail", args=[self.slug])


class Post(models.Model):
    CATEGORIES = [("announcement", "Announcement"), ("press", "Press release"), ("insight", "Insight")]
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="announcement")
    summary = models.CharField(max_length=250)
    body = models.TextField()
    published_at = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:news_detail", args=[self.slug])


class Job(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    team = models.CharField(max_length=80, blank=True)
    location = models.CharField(max_length=80, default="Remote")
    employment_type = models.CharField(max_length=40, default="Full-time")
    description = models.TextField()
    is_open = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:job", args=[self.slug])


class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    linkedin = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return f"{self.name} - {self.role}"


class Office(models.Model):
    city = models.CharField(max_length=80)
    country = models.CharField(max_length=80)
    note = models.CharField(max_length=200, blank=True)
    is_hq = models.BooleanField("Headquarters", default=False)
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_hq", "order", "city"]

    def __str__(self):
        return f"{self.city}, {self.country}"


class LegalPage(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    body = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:legal", args=[self.slug])


class Submission(models.Model):
    """Base for everything a visitor sends. Saved BEFORE any notification is attempted."""
    STATUS = [("pending", "Pending"), ("sent", "Sent"), ("failed", "Failed"), ("skipped", "Skipped")]
    channels = ("email",)  # which notification channels this kind of item uses
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    handled = models.BooleanField(default=False)
    email_status = models.CharField(max_length=10, choices=STATUS, default="pending", editable=False)
    email_error = models.CharField(max_length=500, blank=True, editable=False)
    whatsapp_status = models.CharField(max_length=10, choices=STATUS, default="pending", editable=False)
    whatsapp_error = models.CharField(max_length=500, blank=True, editable=False)
    nzchat_status = models.CharField(max_length=10, choices=STATUS, default="pending", editable=False)
    nzchat_error = models.CharField(max_length=500, blank=True, editable=False)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class Lead(Submission):
    TOPICS = [("client", "Start a project"), ("partner", "Partnership"), ("investor", "Investor enquiry"),
              ("press", "Press / media"), ("other", "Something else")]
    channels = ("email", "whatsapp", "nzchat")
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=80, blank=True)
    topic = models.CharField(max_length=10, choices=TOPICS, default="client")
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL)
    message = models.TextField()

    def __str__(self):
        return f"{self.name} ({self.get_topic_display()})"

    def notification(self):
        subject = f"[NZDEV] {self.get_topic_display()} from {self.name}"
        body = (f"New enquiry\n\nName: {self.name}\nEmail: {self.email}\nPhone: {self.phone or '-'}\n"
                f"Country: {self.country or '-'}\nTopic: {self.get_topic_display()}\n"
                f"Service: {self.service or '-'}\n\nMessage:\n{self.message}\n")
        return subject, body

    def whatsapp_params(self):
        """Values for the 4 placeholders of the approved WhatsApp template: {{1}} name, {{2}} topic, {{3}} contact, {{4}} message."""
        return [self.name, self.get_topic_display(), f"{self.email} {self.phone}".strip(), self.message]

    def whatsapp_text(self):
        """Free-form text (only delivered if you messaged the business number in the last 24 hours)."""
        return (f"New NZDEV enquiry\n{self.name} - {self.get_topic_display()}\n"
                f"{self.email} {self.phone}\n\n{self.message}")

    def nzchat_payload(self):
        return {
            "source": "nzdev-website", "type": "lead", "id": self.pk,
            "created_at": self.created_at.isoformat(),
            "business_id": settings.NZCHAT_BUSINESS_ID,
            "lead": {"name": self.name, "email": self.email, "phone": self.phone, "country": self.country,
                     "topic": self.topic, "service": str(self.service) if self.service else "", "message": self.message},
        }


class Application(Submission):
    job = models.ForeignKey(Job, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=80, blank=True)
    skills = models.CharField(max_length=300)
    experience = models.CharField(max_length=60, blank=True)
    portfolio_url = models.URLField(blank=True)
    message = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} -> {self.job or 'General application'}"

    def notification(self):
        subject = f"[NZDEV] Application: {self.job or 'General'} - {self.name}"
        body = (f"New application\n\nRole: {self.job or 'General application'}\nName: {self.name}\n"
                f"Email: {self.email}\nPhone: {self.phone or '-'}\nCountry: {self.country or '-'}\n"
                f"Skills: {self.skills}\nExperience: {self.experience or '-'}\n"
                f"Portfolio: {self.portfolio_url or '-'}\n\nMessage:\n{self.message or '-'}\n")
        return subject, body
