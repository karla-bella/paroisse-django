from django.contrib.auth.models import AbstractUser, UserManager
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class ParishUserManager(UserManager):
    """Create accounts using email as the login identity."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("Une adresse courriel est obligatoire.")
        email = self.normalize_email(email).strip().lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("role", ParishUser.Role.MEMBER)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", ParishUser.Role.ADMIN)
        if extra_fields.get("is_staff") is not True or extra_fields.get("is_superuser") is not True:
            raise ValueError("Un administrateur Django doit être staff et superuser.")
        return self._create_user(email, password, **extra_fields)


class ParishUser(AbstractUser):
    class Role(models.TextChoices):
        MEMBER = "member", "Membre"
        ADMIN = "admin", "Administrateur"

    username = None
    email = models.EmailField("adresse courriel", unique=True)
    phone = models.CharField("téléphone", max_length=32, blank=True)
    role = models.CharField("rôle paroissial", max_length=10, choices=Role.choices, default=Role.MEMBER)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = ParishUserManager()

    class Meta:
        ordering = ("last_name", "first_name", "email")
        verbose_name = "membre"
        verbose_name_plural = "membres"

    def __str__(self):
        return self.get_full_name() or self.email

    @property
    def is_parish_admin(self):
        return self.is_active and (self.role == self.Role.ADMIN or self.is_staff or self.is_superuser)


class Announcement(models.Model):
    class Category(models.TextChoices):
        PARISH = "paroisse", "Paroisse"
        YOUTH = "jeunes", "Jeunes"
        SOLIDARITY = "solidarite", "Solidarité"
        PRAYER = "priere", "Prière"
        CHILDREN = "enfants", "Enfants"
        LITURGY = "liturgie", "Liturgie"
        SACRAMENTS = "sacrements", "Sacrements"

    title = models.CharField("titre", max_length=160)
    body = models.TextField("message")
    category = models.CharField("rubrique", max_length=20, choices=Category.choices, default=Category.PARISH)
    is_published = models.BooleanField("publié", default=False)
    published_at = models.DateTimeField("date de publication", null=True, blank=True)
    author = models.ForeignKey("community.ParishUser", on_delete=models.PROTECT, related_name="announcements", verbose_name="auteur")
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("modifié le", auto_now=True)

    class Meta:
        ordering = ("-published_at", "-created_at")
        verbose_name = "communiqué"
        verbose_name_plural = "communiqués"

    def save(self, *args, **kwargs):
        if self.is_published and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ParishEvent(models.Model):
    class Category(models.TextChoices):
        PARISH = "paroisse", "Paroisse"
        MASS = "messe", "Messe"
        YOUTH = "jeunes", "Jeunes"
        CHILDREN = "enfants", "Enfants"
        GROUP = "groupe", "Groupe ou mouvement"

    title = models.CharField("activité", max_length=160)
    category = models.CharField("rubrique", max_length=20, choices=Category.choices, default=Category.PARISH)
    description = models.TextField("détails", blank=True)
    location = models.CharField("lieu", max_length=180)
    starts_at = models.DateTimeField("date et heure")
    created_by = models.ForeignKey("community.ParishUser", on_delete=models.PROTECT, related_name="created_events", verbose_name="créé par")
    created_at = models.DateTimeField("créé le", auto_now_add=True)

    class Meta:
        ordering = ("starts_at",)
        verbose_name = "activité"
        verbose_name_plural = "activités"

    def __str__(self):
        return self.title


class ParishSection(models.Model):
    class Category(models.TextChoices):
        HISTORY = "histoire", "Historique de la paroisse"
        YOUTH = "jeunes", "Espace des jeunes"
        CHILDREN = "enfants", "Activités des enfants"
        GROUP = "groupes", "Groupes et mouvements"
        LITURGY = "liturgie", "Espace liturgie"
        SACRAMENTS = "sacrements", "Espace sacrements"
        GALLERY = "galerie", "Galerie photos"

    category = models.CharField("rubrique", max_length=20, choices=Category.choices)
    title = models.CharField("titre", max_length=160)
    body = models.TextField("contenu")
    image = models.ImageField("photo à téléverser", upload_to="parish_gallery/%Y/%m/", blank=True)
    image_url = models.URLField("adresse de la photo", blank=True, help_text="Facultatif : utilisé seulement si aucun fichier n’est téléversé.")
    display_order = models.PositiveSmallIntegerField("ordre d’affichage", default=0)
    is_published = models.BooleanField("publié", default=False)
    created_by = models.ForeignKey("community.ParishUser", on_delete=models.PROTECT, related_name="parish_sections", verbose_name="créé par")
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("modifié le", auto_now=True)

    class Meta:
        ordering = ("display_order", "-created_at")
        verbose_name = "contenu de rubrique"
        verbose_name_plural = "contenus des rubriques"

    def __str__(self):
        return f"{self.get_category_display()} — {self.title}"


class GalleryPhoto(models.Model):
    image = models.ImageField("photo", upload_to="parish_gallery/%Y/%m/", blank=True)
    image_url = models.URLField("adresse de la photo", blank=True)
    caption = models.CharField("légende", max_length=180, blank=True)
    display_order = models.PositiveSmallIntegerField("ordre d’affichage", default=0)
    is_published = models.BooleanField("publiée", default=True)
    uploaded_by = models.ForeignKey("community.ParishUser", on_delete=models.PROTECT, related_name="gallery_photos", verbose_name="téléversée par")
    created_at = models.DateTimeField("téléversée le", auto_now_add=True)

    class Meta:
        ordering = ("display_order", "-created_at")
        verbose_name = "photo de la galerie"
        verbose_name_plural = "photos de la galerie"

    def __str__(self):
        return self.caption or f"Photo du {self.created_at:%d/%m/%Y}"


class DailyMeditation(models.Model):
    day = models.DateField("jour", unique=True)
    title = models.CharField("titre", max_length=180)
    scripture = models.CharField("référence biblique", max_length=120)
    reflection = models.TextField("méditation")
    author = models.ForeignKey("community.ParishUser", on_delete=models.PROTECT, related_name="meditations", verbose_name="auteur")
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("modifié le", auto_now=True)

    class Meta:
        ordering = ("-day",)
        verbose_name = "méditation du jour"
        verbose_name_plural = "méditations du jour"

    def __str__(self):
        return f"{self.day:%d/%m/%Y} — {self.title}"


class Attendance(models.Model):
    event = models.ForeignKey(ParishEvent, on_delete=models.CASCADE, related_name="attendances", verbose_name="activité")
    member = models.ForeignKey("community.ParishUser", on_delete=models.CASCADE, related_name="attendances", verbose_name="membre")
    checked_by = models.ForeignKey("community.ParishUser", on_delete=models.PROTECT, related_name="recorded_attendances", verbose_name="enregistré par")
    checked_at = models.DateTimeField("enregistré le", auto_now=True)

    class Meta:
        ordering = ("-checked_at",)
        constraints = [models.UniqueConstraint(fields=("event", "member"), name="one_attendance_per_event_member")]
        verbose_name = "présence"
        verbose_name_plural = "présences"

    def clean(self):
        if self.member_id and self.member.role != ParishUser.Role.MEMBER:
            raise ValidationError({"member": "Choisissez un compte membre."})

    def __str__(self):
        return f"{self.member} · {self.event}"
