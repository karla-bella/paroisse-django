import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("community", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="announcement",
            name="category",
            field=models.CharField(choices=[("paroisse", "Paroisse"), ("jeunes", "Jeunes"), ("solidarite", "Solidarité"), ("priere", "Prière"), ("enfants", "Enfants"), ("liturgie", "Liturgie"), ("sacrements", "Sacrements")], default="paroisse", max_length=20, verbose_name="rubrique"),
        ),
        migrations.AddField(
            model_name="parishevent",
            name="category",
            field=models.CharField(choices=[("paroisse", "Paroisse"), ("messe", "Messe"), ("jeunes", "Jeunes"), ("enfants", "Enfants"), ("groupe", "Groupe ou mouvement")], default="paroisse", max_length=20, verbose_name="rubrique"),
        ),
        migrations.CreateModel(
            name="ParishSection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category", models.CharField(choices=[("histoire", "Historique de la paroisse"), ("jeunes", "Espace des jeunes"), ("enfants", "Activités des enfants"), ("groupes", "Groupes et mouvements"), ("liturgie", "Espace liturgie"), ("sacrements", "Espace sacrements"), ("galerie", "Galerie photos")], max_length=20, verbose_name="rubrique")),
                ("title", models.CharField(max_length=160, verbose_name="titre")),
                ("body", models.TextField(verbose_name="contenu")),
                ("image_url", models.URLField(blank=True, help_text="Facultatif : adresse HTTPS d’une photo déjà hébergée.", verbose_name="adresse de la photo")),
                ("display_order", models.PositiveSmallIntegerField(default=0, verbose_name="ordre d’affichage")),
                ("is_published", models.BooleanField(default=False, verbose_name="publié")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="créé le")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="modifié le")),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="parish_sections", to="community.parishuser", verbose_name="créé par")),
            ],
            options={"verbose_name": "contenu de rubrique", "verbose_name_plural": "contenus des rubriques", "ordering": ("display_order", "-created_at")},
        ),
    ]
