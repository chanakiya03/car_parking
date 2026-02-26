from django.contrib import admin
from .models import ParkingSlot, Vehicle

@admin.register(ParkingSlot)
class ParkingSlotAdmin(admin.ModelAdmin):
    list_display = ['slot_number', 'status', 'created_at']
    list_filter = ['status']

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ['vehicle_number', 'slot', 'entry_time', 'exit_time', 'status', 'mode']
    list_filter = ['status', 'mode']
    search_fields = ['vehicle_number']
