from datetime import date, timedelta

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from bookings.models import Booking
from demos.models import Demo


class ProjectIntegrationTests(TestCase):
    def test_public_pages_and_custom_login_render(self):
        page_names = (
            "welcome_splash",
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

    def test_root_redirects_to_welcome_page_and_keeps_main_homepage_available(self):
        response = self.client.get("/")
        self.assertRedirects(response, reverse("welcome_splash"))

        splash_response = self.client.get(reverse("welcome_splash"))
        self.assertEqual(splash_response.status_code, 200)
        self.assertContains(splash_response, "Where Music Meets Soul.")

        main_response = self.client.get(reverse("main"))
        self.assertEqual(main_response.status_code, 200)
        self.assertContains(main_response, "Welcome to Bhakti Studio")
        self.assertContains(main_response, "Book Your Studio Slot")
        self.assertContains(main_response, "/static/css/wel2.css")

    def test_django_admin_is_enabled_and_models_are_registered(self):
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(admin.site.is_registered(get_user_model()))
        self.assertTrue(admin.site.is_registered(Booking))
        self.assertTrue(admin.site.is_registered(Demo))

    def test_staff_dashboard_and_assistant_require_staff_login(self):
        user = get_user_model().objects.create_superuser(
            username="staff-test",
            email="staff-test@example.invalid",
            password="test-password-for-suite",
        )
        booking = Booking.objects.create(
            name="Dashboard booking",
            phone="9876543210",
            service="song",
            booking_date=date.today() + timedelta(days=1),
            booking_time="09:00",
        )
        self.client.force_login(user)

        dashboard_response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(dashboard_response.status_code, 200)
        self.assertContains(dashboard_response, booking.name)

        for name in (
            "admin_ai_assistant",
            "admin:index",
            "admin:bookings_booking_changelist",
            "admin:demos_demo_changelist",
        ):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
