from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, permission_required
from .forms import BookingForm
from .models import Booking


@require_http_methods(["GET", "POST"])
@csrf_protect
def booking(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True, "message": "Booking submitted successfully."})
        errors = next(iter(form.errors.values()))
        return JsonResponse({"success": False, "message": str(errors[0])}, status=400)
    return render(request, "booking.html", {"success": request.GET.get("success")})


@login_required
@staff_member_required
@permission_required("bookings.change_booking", raise_exception=True)
def update_status(request, booking_id, status):
    if request.method != "POST" or status not in Booking.Status.values:
        return JsonResponse({"success": False}, status=400)
    updated = Booking.objects.filter(id=booking_id).update(status=status)
    return JsonResponse({"success": bool(updated)})


@login_required
@staff_member_required
@permission_required("bookings.delete_booking", raise_exception=True)
def delete_booking(request, booking_id):
    if request.method != "POST":
        return JsonResponse({"success": False}, status=405)
    deleted, _ = Booking.objects.filter(id=booking_id).delete()
    return JsonResponse({"success": bool(deleted)})
