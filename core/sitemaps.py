from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import CaseStudy, Job, Post, Service


class StaticSitemap(Sitemap):
    priority = 0.7

    def items(self):
        return ["core:home", "core:group", "core:services", "core:work", "core:newsroom", "core:careers",
                "core:partners", "core:investors", "core:global", "core:contact"]

    def location(self, item):
        return reverse(item)


class ServiceSitemap(Sitemap):
    def items(self):
        return Service.objects.filter(is_published=True)


class CaseSitemap(Sitemap):
    def items(self):
        return CaseStudy.objects.filter(is_published=True)


class PostSitemap(Sitemap):
    def items(self):
        return Post.objects.filter(is_published=True)


class JobSitemap(Sitemap):
    def items(self):
        return Job.objects.filter(is_open=True)


SITEMAPS = {"static": StaticSitemap, "services": ServiceSitemap, "work": CaseSitemap, "news": PostSitemap, "jobs": JobSitemap}
