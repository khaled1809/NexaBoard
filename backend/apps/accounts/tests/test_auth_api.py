from django.core import mail
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User


class AuthenticationApiTests(APITestCase):
    def test_register_returns_access_token_and_http_only_refresh_cookie(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "alice@example.com",
                "first_name": "Alice",
                "last_name": "Durand",
                "password": "ComplexPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertEqual(response.data["user"]["email"], "alice@example.com")
        self.assertTrue(response.cookies["nexaboard_refresh"]["httponly"])
        self.assertTrue(User.objects.filter(email="alice@example.com").exists())

    def test_login_refresh_and_logout_rotate_the_session(self):
        User.objects.create_user(username="bob", email="bob@example.com", password="ComplexPass123!")
        login = self.client.post(
            reverse("login"), {"email": "bob@example.com", "password": "ComplexPass123!"}, format="json"
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        first_refresh = login.cookies["nexaboard_refresh"].value
        self.client.cookies["nexaboard_refresh"] = first_refresh

        refresh = self.client.post(reverse("refresh"), format="json")
        self.assertEqual(refresh.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh.data)
        self.assertNotEqual(refresh.cookies["nexaboard_refresh"].value, first_refresh)

        self.client.cookies["nexaboard_refresh"] = refresh.cookies["nexaboard_refresh"].value
        logout = self.client.post(reverse("logout"), format="json")
        self.assertEqual(logout.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(logout.cookies["nexaboard_refresh"]["max-age"], 0)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", RETURN_RESET_TOKEN=True, DEBUG=True)
    def test_password_reset_sends_a_link_and_accepts_the_token(self):
        user = User.objects.create_user(username="claire", email="claire@example.com", password="ComplexPass123!")
        request = self.client.post(reverse("password-reset"), {"email": user.email}, format="json")

        self.assertEqual(request.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)
        debug_reset = request.data["debug_reset"]
        confirm = self.client.post(
            reverse("password-reset-confirm"),
            {
                "uid": debug_reset["uid"],
                "token": debug_reset["token"],
                "new_password": "AnotherPass123!",
            },
            format="json",
        )
        self.assertEqual(confirm.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.check_password("AnotherPass123!"))
