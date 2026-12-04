from django.contrib import admin
from django.urls import include, path

from core import health

admin.site.site_header = "NZDEV Admin"
admin.site.site_title = "NZDEV Admin"
admin.site.index_title = "Manage the NZDEV website"

urlpatterns = [
    path("healthz/", health.healthz, name="healthz"),
    path("healthz", health.healthz),
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
]
