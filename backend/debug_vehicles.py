import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
django.setup()

from parking.models import Vehicle

def list_vehicles():
    try:
        vehicles = list(Vehicle.objects.all().order_by('-entry_time')[:10].values(
            'vehicle_number', 'status', 'password', 'id'
        ))
        with open('vehicle_debug.json', 'w') as f:
            json.dump(vehicles, f, indent=4)
        print(f"Dumped {len(vehicles)} vehicles to vehicle_debug.json")
    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == "__main__":
    list_vehicles()
