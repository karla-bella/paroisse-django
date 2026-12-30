from io import BytesIO
from urllib.parse import urlsplit

import qrcode
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, FormView, ListView, TemplateView, UpdateView

from .access import AdminDashboardView, MemberPageMixin, ParishAdminRequiredMixin
from .forms import (
    AnnouncementForm,
    AttendanceForm,
    DailyMeditationForm,
    GalleryPhotoUploadForm,
    EmailLoginForm,
    MemberProfileForm,
    MemberRegistrationForm,
    ParishSectionForm,
    ParishEventForm,
)
from .models import Announcement, Attendance, DailyMeditation, GalleryPhoto, ParishEvent, ParishSection, ParishUser
from .services import ParishContentService



def home(request):
    return render(request, "community/home.html", ParishContentService.dashboard())


class ParishLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = EmailLoginForm
    redirect_authenticated_user = True


class ParishLogoutView(LogoutView):
    next_page = "login"


class MemberRegistrationView(FormView):
    template_name = "registration/register.html"
    form_class = MemberRegistrationForm

    def form_valid(self, form):
        user = form.save()
        login(self.request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(self.request, "Bienvenue dans la communauté paroissiale.")
        return redirect("home")


class MemberDashboardView(MemberPageMixin, TemplateView):
    template_name = "community/dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_parish_admin:
            return redirect("admin_dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), **ParishContentService.dashboard()}


class AnnouncementListView(ListView):
    template_name = "community/announcements.html"
    context_object_name = "announcements"
    paginate_by = 15

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["announcement_categories"] = Announcement.Category.choices
        return context

    def get_queryset(self):
        return ParishContentService.announcements()


class EventListView(ListView):
    template_name = "community/events.html"
    context_object_name = "events"

    def get_queryset(self):
        return ParishContentService.upcoming_events()


class ParishSectionView(TemplateView):
    template_name = "community/section.html"

    pages = {
        "history": ("Historique de la paroisse", "Découvrez l’histoire de la paroisse Saint-Jean/Kamalondo.", [ParishSection.Category.HISTORY]),
        "youth": ("Espace des jeunes", "Activités, enfants, groupes et mouvements de la paroisse.", [ParishSection.Category.YOUTH, ParishSection.Category.CHILDREN, ParishSection.Category.GROUP]),
        "liturgy": ("Espace liturgie", "Les équipes et services qui accompagnent la liturgie.", [ParishSection.Category.LITURGY]),
        "sacraments": ("Espace sacrements", "Les nouvelles et informations liées aux sacrements et à la vie de la communauté.", [ParishSection.Category.SACRAMENTS]),
        "gallery": ("Quelques images", "Photos de la paroisse et de ses activités.", [ParishSection.Category.GALLERY]),
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = self.pages[self.kwargs["page"]]
        context.update({
            "page_title": page[0],
            "page_intro": page[1],
            "sections": ParishSection.objects.filter(is_published=True, category__in=page[2]),
        })
        if self.kwargs["page"] == "gallery":
            context["gallery_photos"] = GalleryPhoto.objects.filter(is_published=True)
        if self.kwargs["page"] == "youth":
            context["events"] = ParishEvent.objects.filter(
                category__in=[ParishEvent.Category.YOUTH, ParishEvent.Category.CHILDREN, ParishEvent.Category.GROUP],
                starts_at__gte=timezone.now(),
            )
        return context


class MassProgramView(TemplateView):
    template_name = "community/mass_program.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["events"] = ParishEvent.objects.filter(
            Q(category=ParishEvent.Category.MASS) | Q(title__icontains="messe"),
            starts_at__gte=timezone.now(),
        )
        return context


class MemberProfileView(MemberPageMixin, UpdateView):
    template_name = "community/profile.html"
    form_class = MemberProfileForm

    def get_success_url(self):
        return f"{reverse('profile')}?enregistre=1"

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Votre profil a été mis à jour.")
        return response


class ParishAdminDashboardView(AdminDashboardView):
    pass


class AdminAnnouncementCreateView(ParishAdminRequiredMixin, CreateView):
    model = Announcement
    form_class = AnnouncementForm
    template_name = "community/form_page.html"
    extra_context = {"page_title": "Publier un communiqué", "back_url": "admin_dashboard"}

    def form_valid(self, form):
        form.instance.author = self.request.user
        if form.cleaned_data["is_published"]:
            form.instance.published_at = timezone.now()
        messages.success(self.request, "Le communiqué a été enregistré.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("admin_dashboard")


class AdminEventCreateView(ParishAdminRequiredMixin, CreateView):
    model = ParishEvent
    form_class = ParishEventForm
    template_name = "community/form_page.html"
    extra_context = {"page_title": "Ajouter une activité", "back_url": "admin_dashboard"}

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        if form.instance.category == ParishEvent.Category.MASS:
            messages.success(self.request, "La messe a été ajoutée au programme. Vérifie que sa date est à venir.")
        else:
            messages.success(self.request, "L’activité a été ajoutée au programme.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("admin_dashboard")


class AdminMassCreateView(AdminEventCreateView):
    extra_context = {"page_title": "Programmer une messe", "back_url": "admin_dashboard"}

    def get_initial(self):
        initial = super().get_initial()
        initial["category"] = ParishEvent.Category.MASS
        return initial

class AdminMeditationCreateView(ParishAdminRequiredMixin, CreateView):
    model = DailyMeditation
    form_class = DailyMeditationForm
    template_name = "community/form_page.html"
    extra_context = {"page_title": "Publier une méditation", "back_url": "admin_dashboard"}

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "La méditation du jour a été enregistrée.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("admin_dashboard")


class AdminSectionListView(ParishAdminRequiredMixin, TemplateView):
    template_name = "community/admin_sections.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sections"] = ParishSection.objects.select_related("created_by").all()
        context["section_categories"] = ParishSection.Category.choices
        return context


class AdminSectionCreateView(ParishAdminRequiredMixin, CreateView):
    model = ParishSection
    form_class = ParishSectionForm
    template_name = "community/form_page.html"
    extra_context = {"page_title": "Ajouter un contenu de rubrique", "back_url": "admin_sections"}

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Le contenu de la rubrique a été enregistré.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("admin_sections")


class AdminSectionUpdateView(ParishAdminRequiredMixin, UpdateView):
    model = ParishSection
    form_class = ParishSectionForm
    template_name = "community/form_page.html"
    extra_context = {"page_title": "Modifier le contenu", "back_url": "admin_sections"}

    def get_success_url(self):
        return reverse("admin_sections")

    def form_valid(self, form):
        messages.success(self.request, "La rubrique a été mise à jour.")
        return super().form_valid(form)


class AdminSectionDeleteView(ParishAdminRequiredMixin, DeleteView):
    model = ParishSection
    template_name = "community/confirm_delete.html"
    context_object_name = "section"

    def get_success_url(self):
        return reverse("admin_sections")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Le contenu a été supprimé.")
        return super().delete(request, *args, **kwargs)


class AdminGalleryView(ParishAdminRequiredMixin, TemplateView):
    template_name = "community/admin_gallery.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["photos"] = GalleryPhoto.objects.all()
        return context


class AdminGalleryUploadView(ParishAdminRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        form = GalleryPhotoUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return JsonResponse({"ok": False, "error": "; ".join(form.errors.get("image", ["Vérifie les informations de la photo."]))}, status=400)

        image = form.cleaned_data["image"]
        photo = GalleryPhoto(
            caption=form.cleaned_data["caption"],
            is_published=form.cleaned_data["is_published"],
            uploaded_by=request.user,
        )
        photo.image = image
        photo.save()
        return JsonResponse({"ok": True, "photo": {"id": photo.pk, "caption": photo.caption, "url": photo.image.url}})


class AdminAttendanceCreateView(ParishAdminRequiredMixin, FormView):
    template_name = "community/form_page.html"
    form_class = AttendanceForm
    extra_context = {"page_title": "Noter une présence", "back_url": "admin_dashboard"}

    def form_valid(self, form):
        event = form.cleaned_data["event"]
        member = form.cleaned_data["member"]
        Attendance.objects.update_or_create(event=event, member=member, defaults={"checked_by": self.request.user})
        messages.success(self.request, f"La présence de {member.get_full_name() or member.email} a été enregistrée.")
        return redirect("admin_dashboard")


class QrPosterView(ParishAdminRequiredMixin, TemplateView):
    template_name = "community/qr_poster.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["registration_url"] = parish_registration_url(self.request)
        return context


class QrCodeImageView(ParishAdminRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        target = parish_registration_url(request)
        image = qrcode.make(target)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return HttpResponse(buffer.getvalue(), content_type="image/png", headers={"Cache-Control": "no-store"})


def parish_registration_url(request):
    path = reverse("register")
    configured_base = settings.PUBLIC_SITE_URL.strip().rstrip("/")
    hostname = urlsplit(configured_base).hostname
    if not configured_base or hostname in {"localhost", "127.0.0.1", "::1"}:
        configured_base = request.build_absolute_uri("/").rstrip("/")
    return f"{configured_base}{path}"

