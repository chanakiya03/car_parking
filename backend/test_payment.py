import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
django.setup()

from django.conf import settings
from parking.models import Vehicle, ParkingSlot
from payments.views import get_razorpay_client

def test_create_order():
    try:
        # Get or create a vehicle for testing
        slot = ParkingSlot.objects.first()
        if not slot:
            print("No slots found, initializing...")
            from django.core.management import call_command
            call_command('init_slots')
            slot = ParkingSlot.objects.first()
        
        vehicle, _ = Vehicle.objects.get_or_create(
            vehicle_number="TEST1234",
            defaults={'slot': slot, 'status': 'ACTIVE'}
        )
        print(f"Testing with vehicle ID: {vehicle.id}")
        
        # Test Razorpay client
        print(f"Key ID: {settings.RAZORPAY_KEY_ID}")
        client = get_razorpay_client()
        
        order_data = {
            'amount': int(100 * 100),
            'currency': 'INR',
            'receipt': f'parking_test_{vehicle.id}',
        }
        
        print("Attempting to create Razorpay order...")
        order = client.order.create(data=order_data)
        print(f"Order created: {order['id']}")
        
    except Exception as e:
        print(f"CRASH: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_create_order()
