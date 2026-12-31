from django.db import models


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        CONFIRMED = "Confirmed", "Confirmed"
        REJECTED = "Rejected", "Rejected"
        COMPLETED = "Completed", "Completed"

    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    service = models.CharField(max_length=255)
    booking_date = models.DateField(db_index=True)
    booking_time = models.CharField(max_length=50)
    language = models.CharField(max_length=10, default="en")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)
        indexes = [models.Index(fields=["status", "booking_date"])]

    def __str__(self):
        return f"{self.name} - {self.booking_date}"
