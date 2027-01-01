import re
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse


class StaffAuthenticationTests(TestCase):
    def test_staff_login_and_post_logout_use_csrf(self):
        user_model = get_user_model()
        user_model.objects.create_user(
            username="staff-login-test",
            password="test-password-for-suite",
            is_staff=True,
        )
        staff_user = user_model.objects.get(username="staff-login-test")
        self.assertTrue(staff_user.check_password("test-password-for-suite"))
        staff_user.user_permissions.add(
            Permission.objects.get(
                codename="view_booking",
                content_type__app_label="bookings",
            )
        )
        client = Client(enforce_csrf_checks=True)
        login_page = client.get(reverse("admin_login"))
        match = re.search(
            rb'name="csrfmiddlewaretoken" value="([^"]+)"',
            login_page.content,
        )
        self.assertIsNotNone(match)

        response = client.post(
            reverse("admin_login"),
            {
                "csrfmiddlewaretoken": match.group(1).decode(),
                "username": "staff-login-test",
                "password": "test-password-for-suite",
            },
        )
        self.assertRedirects(response, reverse("admin_dashboard"))

        dashboard = client.get(reverse("admin_dashboard"))
        token = re.search(
            rb'<meta name="csrf-token" content="([^"]+)"',
            dashboard.content,
        )
        self.assertIsNotNone(token)
        logout_response = client.post(
            reverse("admin_logout"),
            HTTP_X_CSRFTOKEN=token.group(1).decode(),
        )
        self.assertRedirects(logout_response, reverse("admin_login"))
        self.assertEqual(client.get(reverse("admin_dashboard")).status_code, 302)
