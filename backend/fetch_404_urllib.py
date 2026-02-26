import urllib.request

try:
    url = "http://127.0.0.1:8001/random-404-test/"
    print(f"Fetching {url}...")
    with urllib.request.urlopen(url) as response:
        html = response.read().decode('utf-8')
except urllib.error.HTTPError as e:
    print(f"HTTP Error: {e.code}")
    html = e.read().decode('utf-8')
except Exception as e:
    print(f"Error: {e}")
    html = ""

if html:
    with open("debug_404_urllib.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Saved to debug_404_urllib.html")
