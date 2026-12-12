from urllib.parse import urlparse

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Article, CaseStudy, Property


class AbsoluteSitemap(Sitemap):
    protocol = "https"

    def get_domain(self, site=None):
        parsed = urlparse(getattr(settings, "SITE_URL", "https://mokawagroup.com"))
        return parsed.netloc or "mokawagroup.com"


class StaticViewSitemap(AbsoluteSitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return [
            "core:home",
            "core:about",
            "core:solutions",
            "core:portfolio",
            "core:insights",
            "core:contact",
            "core:privacy",
            "core:terms",
        ]

    def location(self, item):
        return reverse(item)


class PropertySitemap(AbsoluteSitemap):
    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Property.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("core:property_detail", kwargs={"slug": obj.slug})


class ArticleSitemap(AbsoluteSitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Article.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("core:insight_detail", kwargs={"slug": obj.slug})


class CaseStudySitemap(AbsoluteSitemap):
    changefreq = "monthly"
    priority = 0.75

    def items(self):
        return CaseStudy.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("core:insight_detail", kwargs={"slug": obj.slug})


sitemaps = {
    "static": StaticViewSitemap,
    "properties": PropertySitemap,
    "articles": ArticleSitemap,
    "case_studies": CaseStudySitemap,
}
