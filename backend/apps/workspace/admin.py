from django.contrib import admin

from .models import Activity, Comment, Project, ProjectMembership, Task


class ProjectMembershipInline(admin.TabularInline):
    model = ProjectMembership
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "manager", "start_date", "end_date", "updated_at")
    list_filter = ("status",)
    search_fields = ("name", "description", "manager__email")
    inlines = [ProjectMembershipInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "status", "priority", "assigned_to", "due_date")
    list_filter = ("status", "priority")
    search_fields = ("title", "description", "project__name")


admin.site.register(Comment)
admin.site.register(Activity)
