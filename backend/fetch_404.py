import requests

try:
    url = "http://127.0.0.1:8001/random-404-test/"
    print(f"Fetching {url}...")
    response = requests.get(url)
    print(f"Status: {response.status_code}")
    with open("debug_404.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Saved to debug_404.html")
except Exception as e:
    print(f"Error: {e}")
