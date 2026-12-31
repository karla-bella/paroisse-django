
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "home",
            "history",
            "youth",
            "liturgy",
            "sacraments",
            "gallery",
            "mass_program",
        ]

    def location(self, item):
        return reverse(item)


sitemaps = {
    "pages": StaticViewSitemap,
}
