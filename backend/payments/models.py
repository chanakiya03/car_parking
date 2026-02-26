from django.db import models
from django.utils import timezone
from parking.models import Vehicle


class Payment(models.Model):
    """Represents a payment transaction for parking."""

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='payments')
    amount = models.FloatField()
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    order_id = models.CharField(max_length=100, blank=True, null=True)
    signature = models.CharField(max_length=200, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    payment_time = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-payment_time']

    def __str__(self):
        return f"Payment {self.id} - ₹{self.amount} - {self.status}"
