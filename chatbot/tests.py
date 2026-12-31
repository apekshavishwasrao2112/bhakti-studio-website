import json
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
