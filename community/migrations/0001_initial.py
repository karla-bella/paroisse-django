# Initial parish database schema.
import community.models
import django.contrib.auth.validators
import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [("auth", "0012_alter_user_first_name_max_length")]

    operations = [
        migrations.CreateModel(
            name="ParishUser",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                ("is_superuser", models.BooleanField(default=False, help_text="Designates that this user has all permissions without explicitly assigning them.", verbose_name="superuser status")),
                ("first_name", models.CharField(blank=True, max_length=150, verbose_name="first name")),
                ("last_name", models.CharField(blank=True, max_length=150, verbose_name="last name")),
                ("is_staff", models.BooleanField(default=False, help_text="Designates whether the user can log into this admin site.", verbose_name="staff status")),
                ("is_active", models.BooleanField(default=True, help_text="Designates whether this user should be treated as active. Unselect this instead of deleting accounts.", verbose_name="active")),
                ("date_joined", models.DateTimeField(default=django.utils.timezone.now, verbose_name="date joined")),
                ("email", models.EmailField(max_length=254, unique=True, verbose_name="adresse courriel")),
                ("phone", models.CharField(blank=True, max_length=32, verbose_name="téléphone")),
                ("role", models.CharField(choices=[("member", "Membre"), ("admin", "Administrateur")], default="member", max_length=10, verbose_name="rôle paroissial")),
                ("groups", models.ManyToManyField(blank=True, help_text="The groups this user belongs to. A user will get all permissions granted to each of their groups.", related_name="user_set", related_query_name="user", to="auth.group", verbose_name="groups")),
                ("user_permissions", models.ManyToManyField(blank=True, help_text="Specific permissions for this user.", related_name="user_set", related_query_name="user", to="auth.permission", verbose_name="user permissions")),
            ],
            options={"verbose_name": "membre", "verbose_name_plural": "membres", "ordering": ("last_name", "first_name", "email")},
            managers=[("objects", community.models.ParishUserManager())],
        ),
        migrations.CreateModel(
            name="Announcement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160, verbose_name="titre")),
                ("body", models.TextField(verbose_name="message")),
                ("category", models.CharField(choices=[("paroisse", "Paroisse"), ("jeunes", "Jeunes"), ("solidarite", "Solidarité"), ("priere", "Prière")], default="paroisse", max_length=20, verbose_name="rubrique")),
                ("is_published", models.BooleanField(default=False, verbose_name="publié")),
                ("published_at", models.DateTimeField(blank=True, null=True, verbose_name="date de publication")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="créé le")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="modifié le")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="announcements", to="community.parishuser", verbose_name="auteur")),
            ],
            options={"verbose_name": "communiqué", "verbose_name_plural": "communiqués", "ordering": ("-published_at", "-created_at")},
        ),
        migrations.CreateModel(
            name="ParishEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160, verbose_name="activité")),
                ("description", models.TextField(blank=True, verbose_name="détails")),
                ("location", models.CharField(max_length=180, verbose_name="lieu")),
                ("starts_at", models.DateTimeField(verbose_name="date et heure")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="créé le")),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_events", to="community.parishuser", verbose_name="créé par")),
            ],
            options={"verbose_name": "activité", "verbose_name_plural": "activités", "ordering": ("starts_at",)},
        ),
        migrations.CreateModel(
            name="DailyMeditation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("day", models.DateField(unique=True, verbose_name="jour")),
                ("title", models.CharField(max_length=180, verbose_name="titre")),
                ("scripture", models.CharField(max_length=120, verbose_name="référence biblique")),
                ("reflection", models.TextField(verbose_name="méditation")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="créé le")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="modifié le")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="meditations", to="community.parishuser", verbose_name="auteur")),
            ],
            options={"verbose_name": "méditation du jour", "verbose_name_plural": "méditations du jour", "ordering": ("-day",)},
        ),
        migrations.CreateModel(
            name="Attendance",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("checked_at", models.DateTimeField(auto_now=True, verbose_name="enregistré le")),
                ("checked_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="recorded_attendances", to="community.parishuser", verbose_name="enregistré par")),
                ("event", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="attendances", to="community.parishevent", verbose_name="activité")),
                ("member", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="attendances", to="community.parishuser", verbose_name="membre")),
            ],
            options={"verbose_name": "présence", "verbose_name_plural": "présences", "ordering": ("-checked_at",)},
        ),
        migrations.AddConstraint(
            model_name="attendance",
            constraint=models.UniqueConstraint(fields=("event", "member"), name="one_attendance_per_event_member"),
        ),
    ]
