from django.db.models import Count, Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.workspace.models import Activity, Project, Task
from apps.workspace.serializers import ActivitySerializer, TaskSerializer
from core.permissions import is_admin


def projects_for(user):
    if is_admin(user):
        return Project.objects.all()
    return Project.objects.filter(Q(manager=user) | Q(members=user)).distinct()


class DashboardView(APIView):
    @extend_schema(description="Indicateurs consolidés de l'utilisateur connecté.")
    def get(self, request):
        today = timezone.localdate()
        projects = projects_for(request.user).select_related("manager").prefetch_related("tasks")
        tasks = Task.objects.filter(project__in=projects).select_related("project", "assigned_to", "created_by")

        total_tasks = tasks.count()
        completed_tasks = tasks.filter(status=Task.Status.DONE).count()
        in_progress_tasks = tasks.filter(status=Task.Status.IN_PROGRESS).count()
        overdue_tasks = tasks.filter(due_date__lt=today).exclude(status=Task.Status.DONE).count()

        status_counts = {choice[0]: 0 for choice in Task.Status.choices}
        for row in tasks.values("status").annotate(total=Count("id")):
            status_counts[row["status"]] = row["total"]

        priority_counts = {choice[0]: 0 for choice in Task.Priority.choices}
        for row in tasks.values("priority").annotate(total=Count("id")):
            priority_counts[row["priority"]] = row["total"]

        project_progress = [
            {
                "id": project.id,
                "name": project.name,
                "status": project.status,
                "color": project.color,
                "progress": project.progress,
                "end_date": project.end_date,
                "manager": project.manager.display_name,
            }
            for project in projects.order_by("end_date")[:8]
        ]

        upcoming = tasks.filter(due_date__gte=today).exclude(status=Task.Status.DONE).order_by("due_date")[:8]
        activities = Activity.objects.filter(project__in=projects).select_related("actor", "project")[:10]

        return Response(
            {
                "summary": {
                    "projects": projects.count(),
                    "total_tasks": total_tasks,
                    "completed_tasks": completed_tasks,
                    "in_progress_tasks": in_progress_tasks,
                    "overdue_tasks": overdue_tasks,
                    "completion_rate": round((completed_tasks / total_tasks) * 100) if total_tasks else 0,
                },
                "tasks_by_status": status_counts,
                "tasks_by_priority": priority_counts,
                "project_progress": project_progress,
                "upcoming_deadlines": TaskSerializer(upcoming, many=True, context={"request": request}).data,
                "recent_activity": ActivitySerializer(activities, many=True).data,
            }
        )
