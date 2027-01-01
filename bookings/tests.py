import re
from datetime import date, timedelta
from io import StringIO
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase
from django.urls import reverse
from .models import Booking


class BookingRequestTests(TestCase):
    def test_booking_submission_requires_csrf_and_saves_valid_request(self):
        client = Client(enforce_csrf_checks=True)
        response = client.get(reverse("booking"))
        self.assertEqual(response.status_code, 200)

        match = re.search(
            rb'name="csrfmiddlewaretoken" value="([^"]+)"',
            response.content,
        )
        self.assertIsNotNone(match)
        payload = {
            "csrfmiddlewaretoken": match.group(1).decode(),
            "name": "Test Customer",
            "phone": "9876543210",
            "service": "song",
            "booking_date": (date.today() + timedelta(days=1)).isoformat(),
            "booking_time": "09:00",
            "language": "en",
        }

        response = client.post(reverse("booking"), payload)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["success"], True)
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(Booking.objects.get().status, Booking.Status.PENDING)

    def test_booking_post_without_csrf_is_rejected(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse("booking"), {})
        self.assertEqual(response.status_code, 403)


class LegacyTableCleanupCommandTests(TestCase):
    @patch("bookings.management.commands.cleanup_legacy_tables.connection")
    def test_cleanup_defaults_to_dry_run_and_only_lists_legacy_tables(self, db):
        db.vendor = "mysql"
        db.settings_dict = {"NAME": "bhakti_test"}
        db.introspection.table_names.return_value = [
            "admin",
            "bookings",
            "chat_history",
            "auth_user",
            "bookings_booking",
            "demos_demo",
        ]
        db.ops.quote_name.side_effect = lambda name: f"`{name}`"
        cursor = MagicMock()
        db.cursor.return_value.__enter__.return_value = cursor
        cursor.fetchone.return_value = (10,)
        output = StringIO()

        call_command("cleanup_legacy_tables", stdout=output)

        self.assertIn("admin: 10 row(s)", output.getvalue())
        self.assertIn("bookings: 10 row(s)", output.getvalue())
        self.assertIn("chat_history: 10 row(s)", output.getvalue())
        self.assertIn("Dry run only", output.getvalue())
        self.assertFalse(
            any("DROP TABLE" in call.args[0] for call in cursor.execute.call_args_list)
        )

    @patch("bookings.management.commands.cleanup_legacy_tables.connection")
    def test_cleanup_requires_exact_database_confirmation_before_writing(self, db):
        db.vendor = "mysql"
        db.settings_dict = {"NAME": "bhakti_test"}
        db.introspection.table_names.return_value = ["bookings"]

        with self.assertRaises(CommandError):
            call_command("cleanup_legacy_tables", apply=True)

        db.cursor.assert_not_called()


class BookingAdminActionTests(TestCase):
    def setUp(self):
        self.admin_user = get_user_model().objects.create_superuser(
            username="booking-action-admin",
            email="booking-admin@example.invalid",
            password="booking-test-password",
        )
        self.client.force_login(self.admin_user)
        self.booking = Booking.objects.create(
            name="Test ग्राहक",
            phone="9876543210",
            service="song",
            booking_date=date.today() + timedelta(days=1),
            booking_time="09:30",
            language="mr",
        )

    def action_url(self, action):
        return reverse(f"admin:bookings_booking_{action}", args=(self.booking.pk,))

    def test_changelist_shows_actions_for_each_booking_status(self):
        response = self.client.get(reverse("admin:bookings_booking_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm")
        self.assertContains(response, "Reject")
        self.assertContains(response, 'data-target="_blank"')
        self.assertContains(response, "/static/js/booking_admin.js")
        self.assertContains(response, 'type="button"')
        self.assertNotContains(response, 'class="booking-action-form"')
        self.assertRegex(
            response.content.decode(),
            r'name="csrfmiddlewaretoken" value="[^"]{32,}"',
        )

        self.booking.status = Booking.Status.CONFIRMED
        self.booking.save(update_fields=("status",))
        response = self.client.get(reverse("admin:bookings_booking_changelist"))
        self.assertContains(response, "Complete")

        self.booking.status = Booking.Status.COMPLETED
        self.booking.save(update_fields=("status",))
        Booking.objects.create(
            name="Second Completed Booking",
            phone="9876543210",
            service="song",
            booking_date=date.today() + timedelta(days=2),
            booking_time="10:30",
            status=Booking.Status.COMPLETED,
        )
        response = self.client.get(reverse("admin:bookings_booking_changelist"))
        self.assertContains(response, "Delete")
        self.assertContains(response, "Permanently delete booking #")
        self.assertContains(
            response,
            'class="booking-action-button booking-action-delete"',
            count=2,
        )

        self.booking.status = Booking.Status.REJECTED
        self.booking.save(update_fields=("status",))
        response = self.client.get(reverse("admin:bookings_booking_changelist"))
        self.assertNotContains(response, "booking-action-reject")
        self.assertNotContains(response, "booking-action-complete")
        self.assertContains(
            response,
            'class="booking-action-button booking-action-delete"',
            count=2,
        )

    def test_confirm_and_reject_update_status_and_return_localized_whatsapp_drafts(self):
        original = (
            self.booking.name,
            self.booking.phone,
            self.booking.service,
            self.booking.booking_date,
            self.booking.booking_time,
            self.booking.language,
        )
        response = self.client.post(self.action_url("confirm"))
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertTrue(result["success"])
        self.assertEqual(result["status"], Booking.Status.CONFIRMED)
        self.assertEqual(
            [action["action"] for action in result["actions"]],
            ["complete"],
        )
        url = result["whatsapp_url"]
        self.assertEqual(urlsplit(url).path, "/919876543210")
        message = parse_qs(urlsplit(url).query)["text"][0]
        self.assertIn("Test ग्राहक", message)
        self.assertIn("निश्चित", message)

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.CONFIRMED)
        self.assertEqual(
            (
                self.booking.name,
                self.booking.phone,
                self.booking.service,
                self.booking.booking_date,
                self.booking.booking_time,
                self.booking.language,
            ),
            original,
        )

        self.booking.status = Booking.Status.PENDING
        self.booking.language = "en"
        self.booking.save(update_fields=("status", "language"))
        response = self.client.post(self.action_url("confirm"))
        self.assertEqual(response.status_code, 200)
        english_message = parse_qs(urlsplit(response.json()["whatsapp_url"]).query)["text"][0]
        self.assertIn("Hello Test ग्राहक", english_message)

        self.booking.status = Booking.Status.PENDING
        self.booking.language = "hi"
        self.booking.phone = "+91 9876543210"
        self.booking.save(update_fields=("status", "language", "phone"))
        response = self.client.post(self.action_url("reject"))
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["status"], Booking.Status.REJECTED)
        self.assertEqual(
            [action["action"] for action in result["actions"]],
            ["delete"],
        )
        url = result["whatsapp_url"]
        self.assertEqual(urlsplit(url).path, "/919876543210")
        message = parse_qs(urlsplit(url).query)["text"][0]
        self.assertIn("नमस्ते", message)
        self.assertIn("स्वीकार", message)

    def test_complete_transition_and_invalid_transitions(self):
        response = self.client.post(self.action_url("complete"))
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.booking.status, Booking.Status.PENDING)

        self.booking.status = Booking.Status.CONFIRMED
        self.booking.save(update_fields=("status",))
        response = self.client.post(self.action_url("complete"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], Booking.Status.COMPLETED)
        self.assertEqual(
            [action["action"] for action in response.json()["actions"]],
            ["delete"],
        )
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.COMPLETED)
        self.assertEqual(self.client.post(self.action_url("complete")).status_code, 409)
        self.assertEqual(self.client.get(self.action_url("complete")).status_code, 405)

    def test_completed_booking_can_be_deleted_with_post(self):
        self.booking.status = Booking.Status.COMPLETED
        self.booking.save(update_fields=("status",))
        delete_url = self.action_url("delete")

        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_delete_requires_completed_status_and_delete_permission(self):
        self.booking.status = Booking.Status.CONFIRMED
        self.booking.save(update_fields=("status",))
        response = self.client.post(self.action_url("delete"))
        self.assertEqual(response.status_code, 409)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

        self.booking.status = Booking.Status.REJECTED
        self.booking.save(update_fields=("status",))
        response = self.client.post(self.action_url("delete"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())

        self.booking = Booking.objects.create(
            name="Completed booking",
            phone="9876543210",
            service="song",
            booking_date=date.today() + timedelta(days=1),
            booking_time="09:30",
            status=Booking.Status.COMPLETED,
        )
        staff_user = get_user_model().objects.create_user(
            username="booking-no-delete",
            password="booking-test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)
        self.booking.status = Booking.Status.COMPLETED
        self.booking.save(update_fields=("status",))
        response = self.client.post(self.action_url("delete"))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_booking_status_snapshot_returns_all_actions_for_current_status(self):
        expected_actions = {
            Booking.Status.PENDING: [
                ("Confirm", "confirm"),
                ("Reject", "reject"),
            ],
            Booking.Status.CONFIRMED: [("Complete", "complete")],
            Booking.Status.REJECTED: [("Delete", "delete")],
            Booking.Status.COMPLETED: [("Delete", "delete")],
        }
        action_url = reverse("admin:bookings_booking_statuses")

        for status, expected in expected_actions.items():
            with self.subTest(status=status):
                self.booking.status = status
                self.booking.save(update_fields=("status",))
                response = self.client.get(action_url, {"ids": str(self.booking.pk)})

                self.assertEqual(response.status_code, 200)
                self.assertIn("no-store", response["Cache-Control"])
                self.assertEqual(
                    response.json()["bookings"],
                    [
                        {
                            "id": self.booking.pk,
                            "status": status,
                            "actions": [
                                {
                                    "label": label,
                                    "action": action,
                                    "url": self.action_url(action),
                                }
                                for label, action in expected
                            ],
                        }
                    ],
                )

    def test_ajax_action_accepts_csrf_header(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin_user)
        response = client.get(reverse("admin:bookings_booking_changelist"))
        match = re.search(rb'data-csrf-token="([^"]+)"', response.content)
        self.assertIsNotNone(match)

        response = client.post(
            self.action_url("confirm"),
            HTTP_X_CSRFTOKEN=match.group(1).decode(),
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], Booking.Status.CONFIRMED)

    def test_action_requires_staff_change_permission_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin_user)
        client.get(reverse("admin:bookings_booking_changelist"))
        response = client.post(self.action_url("confirm"))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Booking.objects.get(pk=self.booking.pk).status, Booking.Status.PENDING)

        self.booking.status = Booking.Status.COMPLETED
        self.booking.save(update_fields=("status",))
        response = client.post(self.action_url("delete"))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

        staff_user = get_user_model().objects.create_user(
            username="booking-view-only",
            password="booking-test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)
        response = self.client.post(self.action_url("confirm"))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_endpoints_require_model_permissions(self):
        staff_user = get_user_model().objects.create_user(
            username="booking-dashboard-no-permission",
            password="booking-test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        update_url = reverse(
            "update_status",
            args=(self.booking.pk, Booking.Status.CONFIRMED),
        )
        delete_url = reverse("delete_booking", args=(self.booking.pk,))
        self.assertEqual(self.client.post(update_url).status_code, 403)
        self.assertEqual(self.client.post(delete_url).status_code, 403)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

        self.client.force_login(self.admin_user)
        response = self.client.post(update_url)
        self.assertEqual(response.status_code, 200)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.CONFIRMED)
