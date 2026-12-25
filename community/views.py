from io import BytesIO

import qrcode
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, FormView, ListView, TemplateView, UpdateView

from .access import AdminDashboardView, MemberPageMixin, ParishAdminRequiredMixin
from .forms import (
    AnnouncementForm,
    AttendanceForm,
    DailyMeditationForm,
    EmailLoginForm,
    MemberProfileForm,
    MemberRegistrationForm,
    ParishEventForm,
)
from .models import Announcement, Attendance, DailyMeditation, ParishEvent, ParishUser
from .services import ParishContentService


def home(request):
    return redirect("admin_dashboard" if request.user.is_authenticated and request.user.is_parish_admin else "dashboard" if request.user.is_authenticated else "login")


class ParishLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = EmailLoginForm
    redirect_authenticated_user = True


class ParishLogoutView(LoginView):
    next_page = "login"


class MemberRegistrationView(FormView):
    template_name = "registration/register.html"
    form_class = MemberRegistrationForm

    def form_valid(self, form):
        user = form.save()
        login(self.request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(self.request, "Bienvenue dans la communauté paroissiale.")
        return redirect("dashboard")


class MemberDashboardView(MemberPageMixin, TemplateView):
    template_name = "community/dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_parish_admin:
            return redirect("admin_dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), **ParishContentService.dashboard()}


class AnnouncementListView(MemberPageMixin, ListView):
    template_name = "community/announcements.html"
    context_object_name = "announcements"
    paginate_by = 15

    def get_queryset(self):
        return ParishContentService.announcements()


class EventListView(MemberPageMixin, ListView):
    template_name = "community/events.html"
    context_object_name = "events"

    def get_queryset(self):
        return ParishContentService.upcoming_events()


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
        messages.success(self.request, "L’activité a été ajoutée au programme.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("admin_dashboard")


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
        context["registration_url"] = f"{settings.PUBLIC_SITE_URL}{reverse('register')}"
        return context


class QrCodeImageView(ParishAdminRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        target = f"{settings.PUBLIC_SITE_URL}{reverse('register')}"
        image = qrcode.make(target)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return HttpResponse(buffer.getvalue(), content_type="image/png", headers={"Cache-Control": "private, max-age=3600"})

