from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import Announcement, Attendance, DailyMeditation, ParishEvent, ParishSection, ParishUser


class ParishUserCreationForm(UserCreationForm):
    class Meta:
        model = ParishUser
        fields = ("email", "first_name", "last_name", "phone", "role")


class ParishUserChangeForm(UserChangeForm):
    class Meta:
        model = ParishUser
        fields = "__all__"


@admin.register(ParishUser)
class ParishUserAdmin(UserAdmin):
    add_form = ParishUserCreationForm
    form = ParishUserChangeForm
    ordering = ("email",)
    list_display = ("email", "first_name", "last_name", "role", "is_active", "date_joined")
    list_filter = ("role", "is_active", "date_joined")
    search_fields = ("email", "first_name", "last_name", "phone")
    fieldsets = (
        ("Connexion", {"fields": ("email", "password")}),
        ("Profil paroissial", {"fields": ("first_name", "last_name", "phone", "role")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email", "first_name", "last_name", "phone", "role", "password1", "password2")}),)
    filter_horizontal = ("groups", "user_permissions")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "published_at", "author")
    list_filter = ("category", "is_published")
    search_fields = ("title", "body")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ParishEvent)
class ParishEventAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "starts_at", "location", "created_by")
    list_filter = ("category", "starts_at")
    search_fields = ("title", "location", "description")


@admin.register(DailyMeditation)
class DailyMeditationAdmin(admin.ModelAdmin):
    list_display = ("day", "title", "scripture", "author")
    list_filter = ("day",)
    search_fields = ("title", "scripture", "reflection")


@admin.register(ParishSection)
class ParishSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "display_order", "updated_at")
    list_filter = ("category", "is_published")
    search_fields = ("title", "body")
    list_editable = ("is_published", "display_order")
    readonly_fields = ("created_at", "updated_at")
    exclude = ("created_by",)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("member", "event", "checked_at", "checked_by")
    list_filter = ("event", "checked_at")
    search_fields = ("member__email", "member__first_name", "member__last_name", "event__title")
