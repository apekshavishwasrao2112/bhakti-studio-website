from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from bookings.models import Booking
from demos.models import Demo


class ProjectIntegrationTests(TestCase):
    def test_public_pages_and_custom_login_render(self):
        page_names = (
            "welcome",
            "main",
            "election",
            "campaign",
            "loudspeaker",
            "production",
            "events",
            "dialogue",
            "social",
            "hindi",
            "booking",
            "about",
            "admin_login",
        )
        for name in page_names:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)

    def test_root_serves_full_homepage_and_keeps_splash_page_available(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Welcome to Bhakti Studio")
        self.assertContains(response, "Book Your Studio Slot")
        self.assertContains(response, "Explore Our Demos")
        self.assertContains(response, "/static/css/wel2.css")
        self.assertContains(response, "/static/images/welimg.jpg")

        splash_response = self.client.get(reverse("welcome_splash"))
        self.assertEqual(splash_response.status_code, 200)
        self.assertContains(splash_response, "Where Music Meets Soul.")

    def test_django_admin_is_enabled_and_models_are_registered(self):
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(admin.site.is_registered(get_user_model()))
        self.assertTrue(admin.site.is_registered(Booking))
        self.assertTrue(admin.site.is_registered(Demo))

    def test_staff_dashboard_and_assistant_require_staff_login(self):
        user = get_user_model().objects.create_user(
            username="staff-test",
            password="test-password-for-suite",
            is_staff=True,
        )
        self.client.force_login(user)

        for name in ("admin_dashboard", "admin_ai_assistant"):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
