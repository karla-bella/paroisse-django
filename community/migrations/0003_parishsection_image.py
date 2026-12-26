from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("community", "0002_parish_sections_and_event_categories"),
    ]

    operations = [
        migrations.AddField(
            model_name="parishsection",
            name="image",
            field=models.ImageField(blank=True, upload_to="parish_gallery/%Y/%m/", verbose_name="photo à téléverser"),
        ),
        migrations.AlterField(
            model_name="parishsection",
            name="image_url",
            field=models.URLField(blank=True, help_text="Facultatif : utilisé seulement si aucun fichier n’est téléversé.", verbose_name="adresse de la photo"),
        ),
    ]
