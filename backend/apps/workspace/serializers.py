from django.db.models import Max
from rest_framework import serializers

from apps.accounts.models import User
from apps.accounts.serializers import UserSummarySerializer
from core.permissions import is_project_member
from .models import Activity, Comment, Project, ProjectMembership, Task


class ProjectMembershipSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)

    class Meta:
        model = ProjectMembership
        fields = ("id", "user", "role", "joined_at")


class ProjectSerializer(serializers.ModelSerializer):
    manager = UserSummarySerializer(read_only=True)
    members = UserSummarySerializer(many=True, read_only=True)
    manager_id = serializers.PrimaryKeyRelatedField(
        source="manager",
        queryset=User.objects.filter(is_active=True),
        write_only=True,
        required=False,
    )
    member_ids = serializers.PrimaryKeyRelatedField(
        source="selected_members",
        queryset=User.objects.filter(is_active=True),
        many=True,
        write_only=True,
        required=False,
    )
    progress = serializers.IntegerField(read_only=True)
    task_counts = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "description",
            "status",
            "color",
            "start_date",
            "end_date",
            "manager",
            "manager_id",
            "members",
            "member_ids",
            "member_count",
            "progress",
            "task_counts",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "progress")

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError({"end_date": "La date de fin doit être postérieure à la date de début."})
        return attrs

    def get_task_counts(self, obj):
        return {
            "total": obj.tasks.count(),
            "todo": obj.tasks.filter(status=Task.Status.TODO).count(),
            "in_progress": obj.tasks.filter(status=Task.Status.IN_PROGRESS).count(),
            "done": obj.tasks.filter(status=Task.Status.DONE).count(),
        }

    def get_member_count(self, obj):
        return obj.members.count()

    def _sync_members(self, project: Project, selected_members):
        if selected_members is None:
            ProjectMembership.objects.update_or_create(
                project=project,
                user=project.manager,
                defaults={"role": ProjectMembership.Role.MANAGER},
            )
            return
        selected_ids = {user.id for user in selected_members}
        selected_ids.add(project.manager_id)
        ProjectMembership.objects.filter(project=project).exclude(user_id__in=selected_ids).delete()
        for user in selected_members:
            ProjectMembership.objects.update_or_create(
                project=project,
                user=user,
                defaults={"role": ProjectMembership.Role.MEMBER},
            )
        ProjectMembership.objects.update_or_create(
            project=project,
            user=project.manager,
            defaults={"role": ProjectMembership.Role.MANAGER},
        )

    def create(self, validated_data):
        request = self.context["request"]
        selected_members = validated_data.pop("selected_members", [])
        validated_data.setdefault("manager", request.user)
        project = Project.objects.create(created_by=request.user, **validated_data)
        self._sync_members(project, selected_members)
        return project

    def update(self, instance, validated_data):
        selected_members = validated_data.pop("selected_members", None)
        previous_manager_id = instance.manager_id
        instance = super().update(instance, validated_data)
        if previous_manager_id != instance.manager_id:
            ProjectMembership.objects.filter(project=instance, user_id=previous_manager_id).update(
                role=ProjectMembership.Role.MEMBER
            )
        self._sync_members(instance, selected_members)
        return instance


class TaskSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source="project.name", read_only=True)
    assigned_to = UserSummarySerializer(read_only=True)
    created_by = UserSummarySerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        source="assigned_to",
        queryset=User.objects.filter(is_active=True),
        write_only=True,
        allow_null=True,
        required=False,
    )
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = (
            "id",
            "project",
            "project_name",
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "assigned_to",
            "assigned_to_id",
            "created_by",
            "position",
            "comments_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def get_comments_count(self, obj):
        return obj.comments.count()

    def validate_project(self, project):
        request = self.context.get("request")
        if request and not is_project_member(request.user, project):
            raise serializers.ValidationError("Vous ne faites pas partie de ce projet.")
        return project

    def validate(self, attrs):
        project = attrs.get("project", getattr(self.instance, "project", None))
        assigned_to = attrs.get("assigned_to", getattr(self.instance, "assigned_to", None))
        if project and assigned_to and assigned_to.pk != project.manager_id and not project.members.filter(pk=assigned_to.pk).exists():
            raise serializers.ValidationError({"assigned_to_id": "Cet utilisateur ne fait pas partie du projet."})
        return attrs

    def create(self, validated_data):
        if not validated_data.get("position"):
            max_position = Task.objects.filter(
                project=validated_data["project"], status=validated_data.get("status", Task.Status.TODO)
            ).aggregate(value=Max("position"))["value"] or 0
            validated_data["position"] = max_position + 1
        return super().create(validated_data)


class TaskMoveSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Task.Status.choices)
    position = serializers.IntegerField(min_value=0)


class CommentSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "task", "author", "body", "created_at", "updated_at")
        read_only_fields = ("id", "task", "author", "created_at", "updated_at")


class ActivitySerializer(serializers.ModelSerializer):
    actor = UserSummarySerializer(read_only=True)

    class Meta:
        model = Activity
        fields = ("id", "actor", "action", "entity_type", "entity_id", "metadata", "created_at")


class MemberMutationSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(source="user", queryset=User.objects.filter(is_active=True))
    role = serializers.ChoiceField(choices=ProjectMembership.Role.choices, default=ProjectMembership.Role.MEMBER)
