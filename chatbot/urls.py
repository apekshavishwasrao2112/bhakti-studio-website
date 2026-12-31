from django.urls import path
from . import views


urlpatterns = [
    path("chat", views.chat, name="chat_legacy"),
    path("chat/", views.chat, name="chat"),
    path("admin-ai-chat", views.admin_ai_chat, name="admin_ai_chat"),
]
