from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import (
    AdminAnnouncementCreateView,
    AdminAttendanceCreateView,
    AdminEventCreateView,
    AdminMeditationCreateView,
    MemberDashboardView,
    MemberProfileView,
    MemberRegistrationView,
    AnnouncementListView,
    EventListView,
    ParishAdminDashboardView,
    ParishLoginView,
    QrCodeImageView,
    QrPosterView,
    home,
)

urlpatterns = [
    path("", home, name="home"),
    path("connexion/", ParishLoginView.as_view(), name="login"),
    path("inscription/", MemberRegistrationView.as_view(), name="register"),
    path("deconnexion/", LogoutView.as_view(next_page="login"), name="logout"),
    path("membre/", MemberDashboardView.as_view(), name="dashboard"),
    path("membre/communiques/", AnnouncementListView.as_view(), name="announcements"),
    path("membre/programme/", EventListView.as_view(), name="events"),
    path("membre/profil/", MemberProfileView.as_view(), name="profile"),
    path("administration/", ParishAdminDashboardView.as_view(), name="admin_dashboard"),
    path("administration/communique/ajouter/", AdminAnnouncementCreateView.as_view(), name="admin_announcement_create"),
    path("administration/activite/ajouter/", AdminEventCreateView.as_view(), name="admin_event_create"),
    path("administration/meditation/ajouter/", AdminMeditationCreateView.as_view(), name="admin_meditation_create"),
    path("administration/presence/ajouter/", AdminAttendanceCreateView.as_view(), name="admin_attendance_create"),
    path("administration/qr/", QrPosterView.as_view(), name="qr_poster"),
    path("administration/qr.png", QrCodeImageView.as_view(), name="qr_image"),
]
