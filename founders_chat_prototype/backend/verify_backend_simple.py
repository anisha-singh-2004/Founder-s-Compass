import requests
import json

url = "http://localhost:8000/chat"
payload = {
    "message": "What are the tax benefits for startups in India?",
    "user_id": 1
}
headers = {"Content-Type": "application/json"}

try:
    print(f"🚀 Sending request to {url}...")
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()
    
    print("\n✅ Response Received:")
    print(json.dumps(data, indent=2))
    
    if "sources" in data:
        print("\n🔍 Sources:")
        for s in data["sources"]:
            print(f" - {s}")
            
except Exception as e:
    print(f"❌ Error: {e}")
