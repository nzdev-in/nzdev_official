from django.contrib import admin, messages

from . import models as m
from .mailer import deliver


@admin.register(m.SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not m.SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(m.Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "order")
    list_editable = ("is_active", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(m.Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "division", "is_published", "order")
    list_editable = ("is_published", "order")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(m.CaseStudy)
class CaseStudyAdmin(admin.ModelAdmin):
    list_display = ("title", "sector", "is_published", "order")
    list_editable = ("is_published", "order")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(m.Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "published_at", "is_published")
    list_filter = ("category", "is_published")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(m.Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "employment_type", "is_open")
    list_editable = ("is_open",)
    prepopulated_fields = {"slug": ("title",)}


@admin.register(m.TeamMember)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "is_published", "order")
    list_editable = ("is_published", "order")


@admin.register(m.Office)
class OfficeAdmin(admin.ModelAdmin):
    list_display = ("city", "country", "is_hq", "is_published", "order")
    list_editable = ("is_published", "order")


@admin.register(m.LegalPage)
class LegalAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "updated_at")
    prepopulated_fields = {"slug": ("title",)}


class SubmissionAdmin(admin.ModelAdmin):
    list_filter = ("email_status", "handled")
    search_fields = ("name", "email", "message")
    date_hierarchy = "created_at"
    list_editable = ("handled",)
    actions = ["retry_email"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Retry notifications (email / WhatsApp / NZChat)")
    def retry_email(self, request, queryset):
        for obj in queryset:
            deliver(obj)
        self.message_user(request, f"Retried {queryset.count()} item(s). Check the status columns.", messages.INFO)


@admin.register(m.Lead)
class LeadAdmin(SubmissionAdmin):
    list_display = ("name", "email", "topic", "country", "email_status", "whatsapp_status", "nzchat_status", "handled", "created_at")
    list_filter = ("topic",) + SubmissionAdmin.list_filter


@admin.register(m.Application)
class ApplicationAdmin(SubmissionAdmin):
    list_display = ("name", "email", "job", "email_status", "handled", "created_at")
