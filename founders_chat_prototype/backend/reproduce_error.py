import requests
import json

url = "http://localhost:8000/chat"
payload = {
    "message": "Hello",
    "history": [],
    "session_id": "test_session"
}
headers = {
    "Content-Type": "application/json"
}

try:
    response = requests.post(url, json=payload, headers=headers)
    with open("error_log.txt", "w") as f:
        f.write(response.text)
    print(f"Status Code: {response.status_code}")
    print("Error logged to error_log.txt")
except Exception as e:
    print(f"Error: {e}")
