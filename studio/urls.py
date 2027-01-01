from django.urls import path
from . import views


urlpatterns = [
    path("", views.root_redirect, name="welcome"),
    path("welcome/", views.welcome, name="welcome_splash"),
    path("logo", views.main, name="main_legacy"),
    path("logo/", views.main, name="main"),
    path("wel2", views.main, name="wel2_legacy"),
    path("wel2/", views.main, name="wel2"),
    path("bhakti-secure-admin-portal-84729/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("bhakti-secure-admin-portal-84729/ai-assistant/", views.admin_ai_assistant, name="admin_ai_assistant"),
    path("bhakti-secure-admin-portal-84729/website/", views.admin_preview, name="admin_preview"),
]
