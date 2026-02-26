import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
django.setup()

print("Django setup OK")

from analytics import predictor

try:
    print("Testing load_model()...")
    model = predictor.load_model()
    print("Model loaded successfully")
    
    print("Testing predict_occupancy_24h(50)...")
    res = predictor.predict_occupancy_24h(50.0)
    print(f"Predictions: {len(res)} items")
    
    print("Testing get_peak_hours()...")
    peaks = predictor.get_peak_hours()
    print("Peaks detected successfully")
    
except Exception as e:
    print(f"CRASH: {type(e).__name__}: {str(e)}")
    import traceback
    traceback.print_exc()
