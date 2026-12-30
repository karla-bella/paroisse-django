from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Announcement, Attendance, DailyMeditation, ParishEvent, ParishSection, ParishUser


class EmailLoginForm(AuthenticationForm):
    username = forms.EmailField(label="Adresse courriel", widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "vous@exemple.fr"}))
    password = forms.CharField(label="Mot de passe", strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "current-password", "placeholder": "Votre mot de passe"}))


class MemberRegistrationForm(UserCreationForm):
    email = forms.EmailField(label="Adresse courriel", widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "vous@exemple.fr"}))
    first_name = forms.CharField(label="Prénom", max_length=150, widget=forms.TextInput(attrs={"autocomplete": "given-name", "placeholder": "Votre prénom"}))
    last_name = forms.CharField(label="Nom", max_length=150, widget=forms.TextInput(attrs={"autocomplete": "family-name", "placeholder": "Votre nom"}))
    phone = forms.CharField(label="Téléphone", max_length=32, required=False, widget=forms.TelInput(attrs={"autocomplete": "tel", "placeholder": "Facultatif"}))

    class Meta:
        model = ParishUser
        fields = ("first_name", "last_name", "email", "phone")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if ParishUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Cette adresse courriel est déjà inscrite.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.role = ParishUser.Role.MEMBER
        if commit:
            user.save()
        return user


class MemberProfileForm(forms.ModelForm):
    class Meta:
        model = ParishUser
        fields = ("first_name", "last_name", "email", "phone")
        widgets = {"email": forms.EmailInput(attrs={"autocomplete": "email"}), "phone": forms.TelInput(attrs={"autocomplete": "tel"})}

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if ParishUser.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Cette adresse courriel appartient déjà à un autre compte.")
        return email


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ("title", "category", "body", "is_published")
        widgets = {"body": forms.Textarea(attrs={"rows": 5, "placeholder": "Informations à partager avec les membres"})}


class ParishEventForm(forms.ModelForm):
    starts_at = forms.DateTimeField(label="Date et heure", input_formats=("%Y-%m-%dT%H:%M",), widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"))

    class Meta:
        model = ParishEvent
        fields = ("title", "category", "starts_at", "location", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class DailyMeditationForm(forms.ModelForm):
    day = forms.DateField(label="Jour", input_formats=("%Y-%m-%d",), widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))

    class Meta:
        model = DailyMeditation
        fields = ("day", "title", "scripture", "reflection")
        widgets = {"reflection": forms.Textarea(attrs={"rows": 5})}


class ParishSectionForm(forms.ModelForm):
    class Meta:
        model = ParishSection
        fields = ("category", "title", "body", "image", "image_url", "display_order", "is_published")
        widgets = {
            "body": forms.Textarea(attrs={"rows": 8, "placeholder": "Écris ici les informations à partager dans cette rubrique."}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "image_url": forms.URLInput(attrs={"placeholder": "https://… (facultatif)"}),
        }


class GalleryPhotoUploadForm(forms.Form):
    image = forms.ImageField(label="Photo")
    caption = forms.CharField(label="Légende", max_length=180, required=False)
    is_published = forms.BooleanField(label="Publier dans la galerie", required=False, initial=True)

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 4 * 1024 * 1024:
            raise forms.ValidationError("Chaque photo doit faire 4 Mo maximum. Les grandes photos seront réduites automatiquement dans le navigateur.")
        if image.content_type not in {"image/jpeg", "image/png", "image/webp"}:
            raise forms.ValidationError("Choisis une photo au format JPEG, PNG ou WebP.")
        return image


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ("event", "member")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["event"].queryset = ParishEvent.objects.order_by("-starts_at")
        self.fields["member"].queryset = ParishUser.objects.filter(role=ParishUser.Role.MEMBER, is_active=True).order_by("last_name", "first_name")

