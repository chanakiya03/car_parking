import os
import django
import sys

# Add backend to path
sys.path.append(os.path.dirname(__file__))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
django.setup()

from analytics.predictor import get_peak_hours, predict_occupancy_24h

print("Testing get_peak_hours()...")
try:
    res = get_peak_hours()
    print("Success!")
except Exception as e:
    import traceback
    print(f"FAILED: {str(e)}")
    traceback.print_exc()

print("\nTesting predict_occupancy_24h(current_occupancy=10)...")
try:
    res = predict_occupancy_24h(current_occupancy=10)
    print("Success!")
except Exception as e:
    import traceback
    print(f"FAILED: {str(e)}")
    traceback.print_exc()
