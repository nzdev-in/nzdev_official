from django.contrib.sitemaps.views import sitemap
from django.urls import path

from . import views
from .sitemaps import SITEMAPS

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("group/", views.group, name="group"),
    path("services/", views.services, name="services"),
    path("services/<slug:slug>/", views.service, name="service"),
    path("work/", views.work, name="work"),
    path("work/<slug:slug>/", views.work_detail, name="work_detail"),
    path("newsroom/", views.newsroom, name="newsroom"),
    path("newsroom/<slug:slug>/", views.news_detail, name="news_detail"),
    path("careers/", views.careers, name="careers"),
    path("careers/apply/", views.apply, name="apply"),
    path("careers/<slug:slug>/", views.apply, name="job"),
    path("global/", views.global_presence, name="global"),
    path("contact/", views.enquiry, {"page": "contact"}, name="contact"),
    path("partners/", views.enquiry, {"page": "partners"}, name="partners"),
    path("investors/", views.enquiry, {"page": "investors"}, name="investors"),
    path("thanks/", views.thanks, name="thanks"),
    path("legal/<slug:slug>/", views.legal, name="legal"),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", views.robots, name="robots"),
]
