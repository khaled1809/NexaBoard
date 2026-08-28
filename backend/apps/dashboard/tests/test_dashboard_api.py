from datetime import date, timedelta

from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.workspace.models import Project, ProjectMembership, Task


class DashboardApiTests(APITestCase):
    def test_dashboard_returns_role_scoped_metrics(self):
        manager = User.objects.create_user(
            username="manager", email="manager@example.com", password="ComplexPass123!", role=User.Role.MANAGER
        )
        project = Project.objects.create(
            name="Dashboard",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=20),
            created_by=manager,
            manager=manager,
        )
        ProjectMembership.objects.create(project=project, user=manager, role=ProjectMembership.Role.MANAGER)
        Task.objects.create(project=project, title="Terminée", status=Task.Status.DONE, created_by=manager)
        Task.objects.create(
            project=project,
            title="En retard",
            status=Task.Status.IN_PROGRESS,
            due_date=date.today() - timedelta(days=1),
            created_by=manager,
        )
        self.client.force_authenticate(manager)

        response = self.client.get("/api/dashboard/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["summary"]["projects"], 1)
        self.assertEqual(response.data["summary"]["completed_tasks"], 1)
        self.assertEqual(response.data["summary"]["overdue_tasks"], 1)
        self.assertEqual(response.data["summary"]["completion_rate"], 50)
