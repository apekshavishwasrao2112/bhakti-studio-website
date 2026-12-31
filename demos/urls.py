from django.urls import path
from . import views


urlpatterns = [
    path("election/", views.election, name="election"),
    path("campaign/", views.campaign, name="campaign"),
    path("loudspeaker/", views.loudspeaker, name="loudspeaker"),
    path("pro/", views.production, name="production"),
    path("events/", views.events, name="events"),
    path("dia/", views.dialogue, name="dialogue"),
    path("social/", views.social, name="social"),
    path("hindi-demos/", views.hindi, name="hindi"),
]
