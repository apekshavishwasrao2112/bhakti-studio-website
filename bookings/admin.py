import re
from urllib.parse import quote

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db.models import CharField, Value
from django.http import Http404, JsonResponse
from django.middleware.csrf import get_token
from django.urls import path, reverse
from django.utils.decorators import method_decorator
from django.utils.html import format_html, format_html_join
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Booking


WHATSAPP_MESSAGES = {
    Booking.Status.CONFIRMED: {
        "en": "Hello {name}, your booking for {service} on {date} at {time} is confirmed. Thank you for choosing Bhakti Studio.",
        "mr": "नमस्कार {name}, {date} रोजी {time} वाजताची {service} साठीची तुमची बुकिंग निश्चित झाली आहे. भक्ती स्टुडिओ निवडल्याबद्दल धन्यवाद.",
        "hi": "नमस्ते {name}, {date} को {time} बजे {service} के लिए आपकी बुकिंग की पुष्टि हो गई है। भक्ति स्टूडियो चुनने के लिए धन्यवाद।",
    },
    Booking.Status.REJECTED: {
        "en": "Hello {name}, we are sorry that we cannot accept your booking for {service} on {date} at {time}. Please contact Bhakti Studio if you need help.",
        "mr": "नमस्कार {name}, {date} रोजी {time} वाजताची {service} साठीची बुकिंग आम्हाला स्वीकारता येत नाही याबद्दल क्षमस्व. मदतीसाठी भक्ती स्टुडिओशी संपर्क साधा.",
        "hi": "नमस्ते {name}, हमें खेद है कि हम {date} को {time} बजे {service} के लिए आपकी बुकिंग स्वीकार नहीं कर सकते। सहायता के लिए भक्ति स्टूडियो से संपर्क करें।",
    },
}


def _whatsapp_number(phone):
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 10 and digits[0] in "6789":
        return f"91{digits}"
    if len(digits) == 12 and digits.startswith("91") and digits[2] in "6789":
        return digits
    return None


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    class Media:
        js = ("js/booking_admin.js",)

    list_display = (
        "id", "name", "phone", "service", "booking_date", "booking_time",
        "status", "created_at", "booking_actions",
    )
    list_filter = ("status", "language", "booking_date")
    search_fields = ("name", "phone", "service")
    list_display_links = ("id", "name")

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _admin_csrf_token=Value(get_token(request), output_field=CharField())
        )

    def get_urls(self):
        custom_urls = [
            path(
                "<int:booking_id>/confirm/",
                self.admin_site.admin_view(self.confirm_booking),
                name="bookings_booking_confirm",
            ),
            path(
                "<int:booking_id>/reject/",
                self.admin_site.admin_view(self.reject_booking),
                name="bookings_booking_reject",
            ),
            path(
                "<int:booking_id>/complete/",
                self.admin_site.admin_view(self.complete_booking),
                name="bookings_booking_complete",
            ),
            path(
                "<int:booking_id>/delete/",
                self.admin_site.admin_view(self.delete_booking),
                name="bookings_booking_delete",
            ),
            path(
                "statuses/",
                self.admin_site.admin_view(self.booking_statuses),
                name="bookings_booking_statuses",
            ),
        ]
        return custom_urls + super().get_urls()

    def _actions_for_status(self, status):
        if status == Booking.Status.PENDING:
            return (
                ("Confirm", "bookings_booking_confirm", "confirm"),
                ("Reject", "bookings_booking_reject", "reject"),
            )
        if status == Booking.Status.CONFIRMED:
            return (("Complete", "bookings_booking_complete", "complete"),)
        if status in {Booking.Status.REJECTED, Booking.Status.COMPLETED}:
            return (("Delete", "bookings_booking_delete", "delete"),)
        return ()

    def _actions_for_booking(self, booking):
        return [
            {
                "label": label,
                "action": action,
                "url": reverse(f"admin:{url_name}", args=(booking.pk,)),
            }
            for label, url_name, action in self._actions_for_status(booking.status)
        ]

    @admin.display(description="Actions")
    def booking_actions(self, booking):
        actions = self._actions_for_status(booking.status)
        if not actions:
            return "—"

        return format_html(
            '<div class="booking-admin-actions">{}</div>',
            format_html_join(
                "",
                '<button type="button" class="booking-action-button booking-action-{}" '
                'data-action-url="{}" data-target="{}" data-csrf-token="{}" '
                'data-confirm-message="{}" data-booking-id="{}" data-action="{}">{}</button>',
                (
                    (
                        action,
                        reverse(f"admin:{url_name}", args=(booking.pk,)),
                        "_blank" if action in {"confirm", "reject"} else "_self",
                        booking._admin_csrf_token,
                        (
                            f"Permanently delete booking #{booking.pk}?"
                            if action == "delete"
                            else ""
                        ),
                        booking.pk,
                        action,
                        label,
                    )
                    for label, url_name, action in actions
                ),
            ),
        )

    @method_decorator(ensure_csrf_cookie)
    def changelist_view(self, request, extra_context=None):
        return super().changelist_view(request, extra_context)

    def _change_booking_status(self, request, booking_id, expected_status, new_status):
        if request.method != "POST":
            return JsonResponse({"success": False, "message": "POST required."}, status=405)
        if not self.has_change_permission(request):
            raise PermissionDenied

        booking = self.get_object(request, booking_id)
        if booking is None:
            raise Http404
        if not self.has_change_permission(request, booking):
            raise PermissionDenied
        if booking.status != expected_status:
            return JsonResponse(
                {"success": False, "message": "This booking can no longer use that action."},
                status=409,
            )

        updated = Booking.objects.filter(
            pk=booking.pk,
            status=expected_status,
        ).update(status=new_status)
        if not updated:
            return JsonResponse(
                {"success": False, "message": "This booking has already changed."},
                status=409,
            )
        booking.status = new_status
        message = f"Booking #{booking.pk} marked {new_status.lower()}."
        whatsapp_url = ""

        if new_status in {Booking.Status.CONFIRMED, Booking.Status.REJECTED}:
            message_language = booking.language if booking.language in {"en", "mr", "hi"} else "en"
            whatsapp_message = WHATSAPP_MESSAGES[new_status][message_language].format(
                name=booking.name,
                service=booking.service,
                date=booking.booking_date.strftime("%Y-%m-%d"),
                time=booking.booking_time,
            )
            phone = _whatsapp_number(booking.phone)
            if phone:
                whatsapp_url = f"https://wa.me/{phone}?text={quote(whatsapp_message, safe='')}"
            else:
                message += " The booking was updated, but its phone number is not a valid Indian mobile number."

        return JsonResponse(
            {
                "success": True,
                "booking_id": booking.pk,
                "status": new_status,
                "message": message,
                "whatsapp_url": whatsapp_url,
                "actions": self._actions_for_booking(booking),
            }
        )

    def confirm_booking(self, request, booking_id):
        return self._change_booking_status(
            request,
            booking_id,
            Booking.Status.PENDING,
            Booking.Status.CONFIRMED,
        )

    def reject_booking(self, request, booking_id):
        return self._change_booking_status(
            request,
            booking_id,
            Booking.Status.PENDING,
            Booking.Status.REJECTED,
        )

    def complete_booking(self, request, booking_id):
        return self._change_booking_status(
            request,
            booking_id,
            Booking.Status.CONFIRMED,
            Booking.Status.COMPLETED,
        )

    def delete_booking(self, request, booking_id):
        if request.method != "POST":
            return JsonResponse({"success": False, "message": "POST required."}, status=405)
        if not self.has_delete_permission(request):
            raise PermissionDenied

        booking = self.get_object(request, booking_id)
        if booking is None:
            raise Http404
        if not self.has_delete_permission(request, booking):
            raise PermissionDenied
        if booking.status not in {Booking.Status.REJECTED, Booking.Status.COMPLETED}:
            return JsonResponse(
                {"success": False, "message": "Only rejected or completed bookings can be deleted here."},
                status=409,
            )

        booking_id = booking.pk
        booking.delete()
        return JsonResponse(
            {
                "success": True,
                "booking_id": booking_id,
                "message": f"Booking #{booking_id} deleted.",
            }
        )

    def booking_statuses(self, request):
        if request.method != "GET":
            return JsonResponse({"success": False, "message": "GET required."}, status=405)
        if not self.has_view_or_change_permission(request):
            raise PermissionDenied

        raw_ids = request.GET.get("ids", "")
        booking_ids = raw_ids.split(",") if raw_ids else []
        if len(booking_ids) > 200 or any(not booking_id.isdigit() for booking_id in booking_ids):
            return JsonResponse({"success": False, "message": "Invalid booking IDs."}, status=400)

        bookings = Booking.objects.filter(pk__in=booking_ids)
        results = [
            {
                "id": booking.pk,
                "status": booking.status,
                "actions": self._actions_for_booking(booking),
            }
            for booking in bookings
        ]
        response = JsonResponse({"success": True, "bookings": results})
        response["Cache-Control"] = "no-store"
        return response

