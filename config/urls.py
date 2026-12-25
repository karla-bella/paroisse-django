from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Notre-Dame de la Paix · Administration"
admin.site.site_title = "Administration paroissiale"
admin.site.index_title = "Gérer la communauté"

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("community.urls")),
]
