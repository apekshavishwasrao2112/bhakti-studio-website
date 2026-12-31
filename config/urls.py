from django.contrib import admin
from django.urls import include, path
from demos import views as demo_views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("bhakti-secure-admin-portal-84729/", include("accounts.urls")),
    path("", include("bookings.urls")),
    path("", include("chatbot.urls")),
    path("", include("demos.urls")),
    path("", include("studio.urls")),
    path("about/", demo_views.social, name="about"),
]
