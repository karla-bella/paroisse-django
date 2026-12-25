from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.utils import timezone
from django.views.generic import TemplateView


class ParishAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "login"

    def test_func(self):
        return self.request.user.is_parish_admin

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied("Cette page est réservée à l’administration paroissiale.")
        return redirect(self.get_login_url())


class MemberPageMixin(LoginRequiredMixin):
    login_url = "login"


class AdminDashboardView(ParishAdminRequiredMixin, TemplateView):
    template_name = "community/admin_dashboard.html"

    def get_context_data(self, **kwargs):
        from .models import Announcement, DailyMeditation, ParishEvent
        from .services import MemberRegistryService

        context = super().get_context_data(**kwargs)
        context.update({
            "members": MemberRegistryService.active_members()[:8],
            "member_count": MemberRegistryService.count(),
            "announcement_count": Announcement.objects.count(),
            "event_count": ParishEvent.objects.filter(starts_at__gte=timezone.now()).count(),
            "upcoming_events": ParishEvent.objects.filter(starts_at__gte=timezone.now())[:8],
            "recent_announcements": Announcement.objects.order_by("-created_at")[:5],
            "latest_meditation": DailyMeditation.objects.first(),
            "recent_attendance": MemberRegistryService.recent_attendance(),
        })
        return context
