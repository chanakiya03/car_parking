import requests
import json

url = "http://localhost:8001/api/payment/qr/create/"
payload = {
    "vehicle_id": 1,
    "amount": 20.0
}
headers = {
    "Content-Type": "application/json"
}

try:
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print(f"STATUS: {response.status_code}")
    print(f"RESPONSE: {response.text}")
except Exception as e:
    print(f"ERROR: {str(e)}")
