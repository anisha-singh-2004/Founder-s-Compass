import requests
import json

url = "http://localhost:8000/chat"
payload = {
    "message": "What are the compliance requirements for a startup in India?",
    "session_id": "test_session"
}
headers = {"Content-Type": "application/json"}

try:
    response = requests.post(url, json=payload, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")
