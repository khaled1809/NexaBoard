from datetime import date, timedelta

from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.workspace.models import Project, ProjectMembership


class ProjectApiTests(APITestCase):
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
        self.client.force_authenticate(self.manager)

    def test_creator_becomes_manager_and_can_add_members(self):
        response = self.client.post(
            "/api/projects/",
            {
                "name": "Application mobile",
                "description": "MVP client",
                "status": "ACTIVE",
                "color": "#5B5BD6",
                "start_date": date.today(),
                "end_date": date.today() + timedelta(days=30),
                "member_ids": [self.member.id],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        project = Project.objects.get(pk=response.data["id"])
        self.assertEqual(project.manager, self.manager)
        self.assertTrue(project.members.filter(pk=self.manager.pk).exists())
        self.assertTrue(project.members.filter(pk=self.member.pk).exists())
        self.assertEqual(
            ProjectMembership.objects.get(project=project, user=self.manager).role,
            ProjectMembership.Role.MANAGER,
        )

    def test_outsider_cannot_see_project_and_member_cannot_change_it(self):
        project = Project.objects.create(
            name="Projet privé",
            description="",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=10),
            created_by=self.manager,
            manager=self.manager,
        )
        ProjectMembership.objects.create(project=project, user=self.manager, role=ProjectMembership.Role.MANAGER)
        ProjectMembership.objects.create(project=project, user=self.member)

        self.client.force_authenticate(self.outsider)
        hidden = self.client.get(f"/api/projects/{project.id}/")
        self.assertEqual(hidden.status_code, status.HTTP_404_NOT_FOUND)

        self.client.force_authenticate(self.member)
        read = self.client.get(f"/api/projects/{project.id}/")
        update = self.client.patch(f"/api/projects/{project.id}/", {"name": "Interdit"}, format="json")
        self.assertEqual(read.status_code, status.HTTP_200_OK)
        self.assertEqual(update.status_code, status.HTTP_403_FORBIDDEN)
