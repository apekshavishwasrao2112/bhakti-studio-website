import re
from django import forms
from django.utils import timezone
from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("name", "phone", "service", "booking_date", "booking_time", "language")

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not re.fullmatch(r"\d{10}", phone):
            raise forms.ValidationError("Phone must be exactly 10 digits.")
        return phone

    def clean_booking_date(self):
        booking_date = self.cleaned_data["booking_date"]
        if booking_date < timezone.localdate():
            raise forms.ValidationError("Booking date cannot be in the past.")
        return booking_date

    def clean_language(self):
        language = self.cleaned_data["language"]
        return language if language in {"en", "mr", "hi"} else "en"
