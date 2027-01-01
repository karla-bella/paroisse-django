
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from django.contrib.sitemaps.views import sitemap
from config.sitemaps import sitemaps

admin.site.site_header = "Saint-Jean/Kamalondo · Administration"
admin.site.site_title = "Administration paroissiale"
admin.site.index_title = "Gérer la communauté"



urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("", include("community.urls")),
  
] + (static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) if settings.DEBUG else [])

