from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db.models import Q
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from core.permissions import is_admin
from .models import User
from .serializers import (
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserAdminSerializer,
    UserProfileSerializer,
)


def set_refresh_cookie(response: Response, token: str) -> None:
    max_age = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())
    response.set_cookie(
        settings.REFRESH_COOKIE_NAME,
        token,
        max_age=max_age,
        httponly=True,
        secure=settings.REFRESH_COOKIE_SECURE,
        samesite=settings.REFRESH_COOKIE_SAMESITE,
        path=settings.REFRESH_COOKIE_PATH,
    )


def auth_response(user: User, http_status: int = status.HTTP_200_OK) -> Response:
    refresh = RefreshToken.for_user(user)
    response = Response(
        {"access": str(refresh.access_token), "user": UserProfileSerializer(user).data},
        status=http_status,
    )
    set_refresh_cookie(response, str(refresh))
    return response


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=RegisterSerializer, responses={201: UserProfileSerializer})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return auth_response(serializer.save(), status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        return auth_response(serializer.validated_data["user"])


class RefreshView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=None)
    def post(self, request):
        raw_token = request.COOKIES.get(settings.REFRESH_COOKIE_NAME)
        if not raw_token:
            return Response({"detail": "Session expirée."}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            old_refresh = RefreshToken(raw_token)
            user = User.objects.get(pk=old_refresh["user_id"], is_active=True)
            old_refresh.blacklist()
            return auth_response(user)
        except (TokenError, User.DoesNotExist):
            response = Response({"detail": "Session expirée."}, status=status.HTTP_401_UNAUTHORIZED)
            response.delete_cookie(settings.REFRESH_COOKIE_NAME, path=settings.REFRESH_COOKIE_PATH)
            return response


class LogoutView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=None)
    def post(self, request):
        raw_token = request.COOKIES.get(settings.REFRESH_COOKIE_NAME)
        if raw_token:
            try:
                RefreshToken(raw_token).blacklist()
            except TokenError:
                pass
        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(settings.REFRESH_COOKIE_NAME, path=settings.REFRESH_COOKIE_PATH)
        return response


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=PasswordResetRequestSerializer)
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        user = User.objects.filter(email=email, is_active=True).first()
        debug_reset = None
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            send_mail(
                "Réinitialisation de votre mot de passe NexaBoard",
                f"Utilisez ce lien pour définir un nouveau mot de passe : {reset_url}",
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
            )
            if settings.DEBUG and settings.RETURN_RESET_TOKEN:
                debug_reset = {"uid": uid, "token": token, "url": reset_url}
        data = {"message": "Si cette adresse existe, un lien de réinitialisation a été envoyé."}
        if debug_reset:
            data["debug_reset"] = debug_reset
        return Response(data)


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=PasswordResetConfirmSerializer)
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Le mot de passe a été mis à jour."})


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserAdminSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]
    search_fields = ["email", "first_name", "last_name", "job_title"]
    ordering_fields = ["first_name", "last_name", "email", "date_joined", "role"]
    ordering = ["first_name", "last_name", "email"]

    def get_queryset(self):
        queryset = User.objects.filter(is_active=True)
        project_id = self.request.query_params.get("project")
        if project_id:
            queryset = queryset.filter(Q(projects__id=project_id) | Q(managed_projects__id=project_id)).distinct()
        return queryset

    def get_permissions(self):
        if self.action in {"partial_update", "destroy"}:
            return [permissions.IsAuthenticated(), AdminRolePermission()]
        return [permissions.IsAuthenticated()]

    def partial_update(self, request, *args, **kwargs):
        user = self.get_object()
        requested_role = request.data.get("role")
        if user.pk == request.user.pk and requested_role and requested_role != User.Role.ADMIN:
            return Response({"detail": "Vous ne pouvez pas retirer votre propre rôle administrateur."}, status=status.HTTP_400_BAD_REQUEST)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user.pk == request.user.pk:
            return Response({"detail": "Vous ne pouvez pas désactiver votre propre compte."}, status=status.HTTP_400_BAD_REQUEST)
        user.is_active = False
        user.save(update_fields=["is_active"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminRolePermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return is_admin(request.user)
