from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("NexaBoard", {"fields": ("role", "job_title", "avatar_url")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("NexaBoard", {"fields": ("email", "role", "job_title")}),
    )
    list_display = ("email", "first_name", "last_name", "role", "is_active")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email", "first_name", "last_name")
    ordering = ("email",)
