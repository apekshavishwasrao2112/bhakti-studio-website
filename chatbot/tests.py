import json
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.urls import reverse


class CustomerChatTests(TestCase):
    def test_chat_endpoint_returns_reply_without_persistent_history(self):
        response = self.client.post(
            reverse("chat"),
            data=json.dumps({"message": "location"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("reply", response.json())
        self.assertNotIn("chatbot_chathistory", connection.introspection.table_names())

    def test_staff_assistant_checks_django_model_permissions(self):
        staff_user = get_user_model().objects.create_user(
            username="chat-assistant-no-permission",
            password="chat-test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        booking_response = self.client.post(
            reverse("admin_ai_chat"),
            data=json.dumps({"message": "show bookings"}),
            content_type="application/json",
        )
        demo_response = self.client.post(
            reverse("admin_ai_chat"),
            data=json.dumps({
                "language": "hindi",
                "category": "general",
                "video_url": "https://youtu.be/adnn8VATD98",
            }),
            content_type="application/json",
        )
        delete_response = self.client.post(
            reverse("admin_ai_chat"),
            data=json.dumps({"action": "confirm-delete", "id": 999999}),
            content_type="application/json",
        )

        self.assertEqual(booking_response.status_code, 403)
        self.assertEqual(demo_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
