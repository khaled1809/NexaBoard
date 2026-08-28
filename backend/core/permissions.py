from rest_framework.permissions import BasePermission, SAFE_METHODS


def is_admin(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_superuser or user.role == "ADMIN"))


def is_project_manager(user, project) -> bool:
    if not user or not user.is_authenticated:
        return False
    if is_admin(user):
        return True
    return project.manager_id == user.id


def is_project_member(user, project) -> bool:
    if not user or not user.is_authenticated:
        return False
    if is_project_manager(user, project):
        return True
    return project.members.filter(pk=user.pk).exists()


class ProjectPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return is_project_member(request.user, obj)
        return is_project_manager(request.user, obj)


class TaskPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if not is_project_member(request.user, obj.project):
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return is_project_manager(request.user, obj.project) or obj.created_by_id == request.user.id
        return True


class CommentPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if not is_project_member(request.user, obj.task.project):
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_admin(request.user) or obj.author_id == request.user.id
