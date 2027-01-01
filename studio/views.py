from django.shortcuts import render

# Create your views here.
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import redirect, render
from django.db.models import Count
from bookings.models import Booking


def welcome(request):
    return render(request, "welcome.html")


def root_redirect(request):
    return redirect("welcome_splash")


def main(request):
    return render(request, "wel2.html")

@login_required(login_url="/bhakti-secure-admin-portal-84729/login")
@staff_member_required
@permission_required("bookings.view_booking", raise_exception=True)
def admin_dashboard(request):
    counts = Booking.objects.aggregate(total=Count("id"))
    return render(request, "admin_dashboard.html", {
        "bookings": Booking.objects.all(),
        "total_bookings": counts["total"],
        "pending_bookings": Booking.objects.filter(status="Pending").count(),
        "confirmed_bookings": Booking.objects.filter(status="Confirmed").count(),
        "completed_bookings": Booking.objects.filter(status="Completed").count(),
        "db_status": "Connected",
    })


@login_required(login_url="/bhakti-secure-admin-portal-84729/login")
@staff_member_required
def admin_preview(request):
    return redirect("main")


@login_required(login_url="/bhakti-secure-admin-portal-84729/login")
@staff_member_required
def admin_ai_assistant(request):
    return render(request, "admin_ai_assistant.html")
