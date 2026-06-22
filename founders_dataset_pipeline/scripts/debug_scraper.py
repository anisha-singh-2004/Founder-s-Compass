import requests

url = "https://yourstory.com/startups"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    with open("debug_html.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Saved HTML to debug_html.html")
except Exception as e:
    print(f"Error: {e}")
