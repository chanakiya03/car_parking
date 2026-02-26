from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'vehicle', 'amount', 'status', 'payment_time']
    list_filter = ['status']
