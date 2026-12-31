from django.urls import path
from . import views


urlpatterns = [
    path("booking", views.booking, name="booking_legacy"),
    path("booking/", views.booking, name="booking"),
    path("update-status/<int:booking_id>/<str:status>", views.update_status, name="update_status_legacy"),
    path("update-status/<int:booking_id>/<str:status>/", views.update_status, name="update_status"),
    path("delete-booking/<int:booking_id>", views.delete_booking, name="delete_booking_legacy"),
    path("delete-booking/<int:booking_id>/", views.delete_booking, name="delete_booking"),
]
