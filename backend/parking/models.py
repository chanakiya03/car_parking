from django.db import models
from django.utils import timezone


class ParkingSlot(models.Model):
    """Represents a single parking slot in the system."""

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('OCCUPIED', 'Occupied'),
    ]

    slot_number = models.CharField(max_length=10, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='AVAILABLE')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['slot_number']

    def __str__(self):
        return f"Slot {self.slot_number} - {self.status}"


class Vehicle(models.Model):
    """Represents a vehicle parked in the system."""

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
    ]

    MODE_CHOICES = [
        ('MANUAL', 'Manual'),
        ('AUTOMATIC', 'Automatic'),
    ]

    vehicle_number = models.CharField(max_length=20)
    password = models.CharField(max_length=20)
    entry_time = models.DateTimeField(default=timezone.now)
    exit_time = models.DateTimeField(null=True, blank=True)
    slot = models.ForeignKey(ParkingSlot, on_delete=models.SET_NULL, null=True, related_name='vehicles')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    mode = models.CharField(max_length=10, choices=MODE_CHOICES, default='MANUAL')

    class Meta:
        ordering = ['-entry_time']

    def __str__(self):
        return f"{self.vehicle_number} - {self.status}"
