import requests

URL = "http://localhost:8000/register"
payload = {"username": "debug_user_1", "password": "password123"}

try:
    print(f"Attempting to register at {URL}...")
    response = requests.post(URL, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Text: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")
