from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import decorators, status, viewsets
from rest_framework.response import Response

from core.permissions import CommentPermission, ProjectPermission, TaskPermission, is_admin
from .models import Comment, Project, ProjectMembership, Task
from .serializers import (
    ActivitySerializer,
    CommentSerializer,
    MemberMutationSerializer,
    ProjectMembershipSerializer,
    ProjectSerializer,
    TaskMoveSerializer,
    TaskSerializer,
)
from .services import log_activity


def accessible_projects(user):
    if is_admin(user):
        return Project.objects.all()
    return Project.objects.filter(Q(manager=user) | Q(members=user)).distinct()


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [ProjectPermission]
    filterset_fields = ["status", "manager"]
    search_fields = ["name", "description", "manager__first_name", "manager__last_name"]
    ordering_fields = ["name", "start_date", "end_date", "created_at", "updated_at", "status"]
    ordering = ["-updated_at"]

    def get_queryset(self):
        return (
            accessible_projects(self.request.user)
            .select_related("manager", "created_by")
            .prefetch_related("members", "tasks")
        )

    def perform_create(self, serializer):
        project = serializer.save()
        log_activity(project, self.request.user, "PROJECT_CREATED", "project", project.id, name=project.name)

    def perform_update(self, serializer):
        project = serializer.save()
        log_activity(project, self.request.user, "PROJECT_UPDATED", "project", project.id, name=project.name)

    @decorators.action(detail=True, methods=["get"], url_path="members")
    def members(self, request, pk=None):
        project = self.get_object()
        memberships = project.memberships.select_related("user").all()
        return Response(ProjectMembershipSerializer(memberships, many=True).data)

    @extend_schema(request=MemberMutationSerializer, responses={201: ProjectMembershipSerializer})
    @decorators.action(detail=True, methods=["post"], url_path="members/add")
    def add_member(self, request, pk=None):
        project = self.get_object()
        serializer = MemberMutationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        role = serializer.validated_data["role"]
        membership, created = ProjectMembership.objects.update_or_create(
            project=project,
            user=user,
            defaults={"role": role},
        )
        if role == ProjectMembership.Role.MANAGER and project.manager_id != user.id:
            ProjectMembership.objects.filter(project=project, user=project.manager).update(
                role=ProjectMembership.Role.MEMBER
            )
            project.manager = user
            project.save(update_fields=["manager", "updated_at"])
        log_activity(project, request.user, "MEMBER_ADDED", "user", user.id, member=user.display_name)
        return Response(ProjectMembershipSerializer(membership).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @extend_schema(request=MemberMutationSerializer)
    @decorators.action(detail=True, methods=["post"], url_path="members/remove")
    def remove_member(self, request, pk=None):
        project = self.get_object()
        serializer = MemberMutationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        if project.manager_id == user.id:
            return Response({"detail": "Le manager du projet ne peut pas être retiré."}, status=status.HTTP_400_BAD_REQUEST)
        deleted, _ = ProjectMembership.objects.filter(project=project, user=user).delete()
        if deleted:
            log_activity(project, request.user, "MEMBER_REMOVED", "user", user.id, member=user.display_name)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @decorators.action(detail=True, methods=["get"], url_path="activity")
    def activity(self, request, pk=None):
        project = self.get_object()
        activities = project.activities.select_related("actor").all()[:50]
        return Response(ActivitySerializer(activities, many=True).data)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [TaskPermission]
    filterset_fields = ["project", "status", "priority", "assigned_to"]
    search_fields = ["title", "description", "project__name", "assigned_to__first_name", "assigned_to__last_name"]
    ordering_fields = ["position", "due_date", "priority", "created_at", "updated_at", "title"]
    ordering = ["status", "position", "created_at"]

    def get_queryset(self):
        projects = accessible_projects(self.request.user)
        return (
            Task.objects.filter(project__in=projects)
            .select_related("project", "assigned_to", "created_by")
            .prefetch_related("comments")
        )

    def perform_create(self, serializer):
        task = serializer.save(created_by=self.request.user)
        log_activity(task.project, self.request.user, "TASK_CREATED", "task", task.id, title=task.title)

    def perform_update(self, serializer):
        previous_status = serializer.instance.status
        task = serializer.save()
        action = "TASK_MOVED" if task.status != previous_status else "TASK_UPDATED"
        log_activity(
            task.project,
            self.request.user,
            action,
            "task",
            task.id,
            title=task.title,
            status=task.status,
        )

    def perform_destroy(self, instance):
        project = instance.project
        task_id = instance.id
        title = instance.title
        instance.delete()
        log_activity(project, self.request.user, "TASK_DELETED", "task", task_id, title=title)

    @extend_schema(request=TaskMoveSerializer, responses={200: TaskSerializer})
    @decorators.action(detail=True, methods=["post"], url_path="move")
    def move(self, request, pk=None):
        task = self.get_object()
        serializer = TaskMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        requested_position = serializer.validated_data["position"]
        old_status = task.status

        with transaction.atomic():
            target_tasks = list(
                Task.objects.select_for_update()
                .filter(project=task.project, status=new_status)
                .exclude(pk=task.pk)
                .order_by("position", "created_at")
            )
            insertion_index = min(requested_position, len(target_tasks))
            task.status = new_status
            target_tasks.insert(insertion_index, task)
            now = timezone.now()
            for index, current in enumerate(target_tasks):
                current.position = index
                current.updated_at = now
            Task.objects.bulk_update(target_tasks, ["status", "position", "updated_at"])

            if old_status != new_status:
                source_tasks = list(
                    Task.objects.select_for_update()
                    .filter(project=task.project, status=old_status)
                    .order_by("position", "created_at")
                )
                for index, current in enumerate(source_tasks):
                    current.position = index
                    current.updated_at = now
                Task.objects.bulk_update(source_tasks, ["position", "updated_at"])

        task.refresh_from_db()
        log_activity(
            task.project,
            request.user,
            "TASK_MOVED",
            "task",
            task.id,
            title=task.title,
            from_status=old_status,
            to_status=new_status,
        )
        return Response(TaskSerializer(task, context={"request": request}).data)

    @extend_schema(request=CommentSerializer, responses={200: CommentSerializer(many=True), 201: CommentSerializer})
    @decorators.action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request, pk=None):
        task = self.get_object()
        if request.method == "GET":
            comments = task.comments.select_related("author").all()
            return Response(CommentSerializer(comments, many=True).data)
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save(task=task, author=request.user)
        log_activity(task.project, request.user, "COMMENT_ADDED", "comment", comment.id, task=task.title)
        return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [CommentPermission]
    http_method_names = ["get", "patch", "delete", "head", "options"]
    filterset_fields = ["task"]
    ordering = ["created_at"]

    def get_queryset(self):
        projects = accessible_projects(self.request.user)
        return Comment.objects.filter(task__project__in=projects).select_related("author", "task", "task__project")

    def perform_update(self, serializer):
        comment = serializer.save()
        log_activity(comment.task.project, self.request.user, "COMMENT_UPDATED", "comment", comment.id)

    def perform_destroy(self, instance):
        project = instance.task.project
        comment_id = instance.id
        instance.delete()
        log_activity(project, self.request.user, "COMMENT_DELETED", "comment", comment_id)
