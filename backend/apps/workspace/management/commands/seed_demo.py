from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.workspace.models import Comment, Project, ProjectMembership, Task
from apps.workspace.services import log_activity


class Command(BaseCommand):
    help = "Crée des comptes et projets de démonstration de manière idempotente."

    def handle(self, *args, **options):
        users = [
            ("admin@nexaboard.local", "Admin", "NexaBoard", User.Role.ADMIN, "Administrateur", "Admin123!"),
            ("manager@nexaboard.local", "Mohamed", "Amari", User.Role.MANAGER, "Product Manager", "Manager123!"),
            ("member@nexaboard.local", "Sarah", "Martin", User.Role.MEMBER, "UX Designer", "Member123!"),
            ("karim@nexaboard.local", "Karim", "Benali", User.Role.MEMBER, "Développeur back-end", "Member123!"),
            ("thomas@nexaboard.local", "Thomas", "Leroy", User.Role.MEMBER, "QA Engineer", "Member123!"),
        ]
        created_users = {}
        for email, first_name, last_name, role, job_title, password in users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email.split("@")[0],
                    "first_name": first_name,
                    "last_name": last_name,
                    "role": role,
                    "job_title": job_title,
                    "is_staff": role == User.Role.ADMIN,
                    "is_superuser": role == User.Role.ADMIN,
                },
            )
            if created:
                user.set_password(password)
                user.save()
            created_users[email] = user

        manager = created_users["manager@nexaboard.local"]
        today = timezone.localdate()
        project, created = Project.objects.get_or_create(
            name="Site e-commerce",
            defaults={
                "description": "Refonte complète de la boutique avec catalogue, panier, paiement et espace client.",
                "status": Project.Status.ACTIVE,
                "color": "#5B5BD6",
                "start_date": today - timedelta(days=12),
                "end_date": today + timedelta(days=48),
                "created_by": manager,
                "manager": manager,
            },
        )
        for email in ("manager@nexaboard.local", "member@nexaboard.local", "karim@nexaboard.local", "thomas@nexaboard.local"):
            user = created_users[email]
            ProjectMembership.objects.get_or_create(
                project=project,
                user=user,
                defaults={"role": ProjectMembership.Role.MANAGER if user == manager else ProjectMembership.Role.MEMBER},
            )

        task_specs = [
            ("Créer la maquette", Task.Status.TODO, Task.Priority.HIGH, 0, "member@nexaboard.local", 7),
            ("Créer la base de données", Task.Status.TODO, Task.Priority.MEDIUM, 1, "karim@nexaboard.local", 10),
            ("Développer l'API", Task.Status.IN_PROGRESS, Task.Priority.URGENT, 0, "karim@nexaboard.local", 4),
            ("Intégrer le catalogue Vue", Task.Status.IN_PROGRESS, Task.Priority.HIGH, 1, "member@nexaboard.local", 8),
            ("Configuration du projet", Task.Status.DONE, Task.Priority.MEDIUM, 0, "thomas@nexaboard.local", -3),
            ("Définir les règles métier", Task.Status.DONE, Task.Priority.HIGH, 1, "manager@nexaboard.local", -1),
        ]
        task_map = {}
        for title, status_value, priority, position, assignee_email, due_offset in task_specs:
            task, _ = Task.objects.get_or_create(
                project=project,
                title=title,
                defaults={
                    "description": f"Travail de démonstration pour : {title}.",
                    "status": status_value,
                    "priority": priority,
                    "position": position,
                    "assigned_to": created_users[assignee_email],
                    "created_by": manager,
                    "due_date": today + timedelta(days=due_offset),
                },
            )
            task_map[title] = task

        api_task = task_map["Développer l'API"]
        Comment.objects.get_or_create(
            task=api_task,
            author=created_users["member@nexaboard.local"],
            body="J'ai terminé la partie authentification.",
        )
        Comment.objects.get_or_create(
            task=api_task,
            author=created_users["karim@nexaboard.local"],
            body="Parfait, je vais commencer les tests.",
        )

        if created and not project.activities.exists():
            log_activity(project, manager, "PROJECT_CREATED", "project", project.id, name=project.name)
            log_activity(project, manager, "TASK_CREATED", "task", api_task.id, title=api_task.title)

        self.stdout.write(self.style.SUCCESS("Données de démonstration prêtes."))
