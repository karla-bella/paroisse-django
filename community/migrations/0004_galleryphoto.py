from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("community", "0003_parishsection_image"),
    ]

    operations = [
        migrations.CreateModel(
            name="GalleryPhoto",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(blank=True, upload_to="parish_gallery/%Y/%m/", verbose_name="photo")),
                ("image_url", models.URLField(blank=True, verbose_name="adresse de la photo")),
                ("caption", models.CharField(blank=True, max_length=180, verbose_name="légende")),
                ("display_order", models.PositiveSmallIntegerField(default=0, verbose_name="ordre d’affichage")),
                ("is_published", models.BooleanField(default=True, verbose_name="publiée")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="téléversée le")),
                ("uploaded_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="gallery_photos", to=settings.AUTH_USER_MODEL, verbose_name="téléversée par")),
            ],
            options={"verbose_name": "photo de la galerie", "verbose_name_plural": "photos de la galerie", "ordering": ("display_order", "-created_at")},
        ),
    ]
