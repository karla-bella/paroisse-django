from django.utils import timezone

from .models import Announcement, Attendance, DailyMeditation, ParishEvent, ParishUser


class ParishContentService:
    """Application-level queries used by the member-facing pages."""

    @staticmethod
    def dashboard():
        today = timezone.localdate()
        return {
            "meditation": DailyMeditation.objects.filter(day__lte=today).first(),
            "announcements": Announcement.objects.filter(is_published=True, published_at__lte=timezone.now())[:4],
            "events": ParishEvent.objects.filter(starts_at__gte=timezone.now()).select_related("created_by")[:5],
        }

    @staticmethod
    def announcements():
        return Announcement.objects.filter(is_published=True, published_at__lte=timezone.now()).select_related("author")

    @staticmethod
    def upcoming_events():
        return ParishEvent.objects.filter(starts_at__gte=timezone.now()).select_related("created_by")


class MemberRegistryService:
    """Admin-facing member directory and count."""

    @staticmethod
    def active_members():
        return ParishUser.objects.filter(role=ParishUser.Role.MEMBER, is_active=True).order_by("last_name", "first_name")

    @classmethod
    def count(cls):
        return cls.active_members().count()

    @staticmethod
    def recent_attendance():
        return Attendance.objects.select_related("member", "event", "checked_by")[:10]
