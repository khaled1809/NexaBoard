from datetime import date, timedelta

from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.workspace.models import Project, ProjectMembership, Task


class TaskApiTests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            username="manager", email="manager@example.com", password="ComplexPass123!", role=User.Role.MANAGER
        )
        self.member = User.objects.create_user(
            username="member", email="member@example.com", password="ComplexPass123!"
        )
        self.outsider = User.objects.create_user(
            username="outsider", email="outsider@example.com", password="ComplexPass123!"
        )
        self.project = Project.objects.create(
            name="Kanban",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            created_by=self.manager,
            manager=self.manager,
        )
        ProjectMembership.objects.create(project=self.project, user=self.manager, role=ProjectMembership.Role.MANAGER)
        ProjectMembership.objects.create(project=self.project, user=self.member)
        self.client.force_authenticate(self.member)

    def test_member_creates_moves_and_comments_on_a_task(self):
        created = self.client.post(
            "/api/tasks/",
            {
                "project": self.project.id,
                "title": "Créer les écrans",
                "description": "Écrans principaux",
                "priority": "HIGH",
                "status": "TODO",
                "assigned_to_id": self.member.id,
                "due_date": date.today() + timedelta(days=7),
            },
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        moved = self.client.post(
            f"/api/tasks/{created.data['id']}/move/",
            {"status": "DONE", "position": 0},
            format="json",
        )
        self.assertEqual(moved.status_code, status.HTTP_200_OK)
        self.assertEqual(moved.data["status"], "DONE")

        comment = self.client.post(
            f"/api/tasks/{created.data['id']}/comments/",
            {"body": "Terminé et prêt pour la revue."},
            format="json",
        )
        self.assertEqual(comment.status_code, status.HTTP_201_CREATED)
        self.assertEqual(comment.data["author"]["email"], self.member.email)

        self.project.refresh_from_db()
        self.assertEqual(self.project.progress, 100)

    def test_task_cannot_be_assigned_to_an_outsider(self):
        response = self.client.post(
            "/api/tasks/",
            {
                "project": self.project.id,
                "title": "Tâche invalide",
                "assigned_to_id": self.outsider.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Task.objects.filter(title="Tâche invalide").exists())
