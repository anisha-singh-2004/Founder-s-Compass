import requests

URL = "http://localhost:8000/login"
# Using the user created in the previous debug step
payload = {"username": "debug_user_1", "password": "password123"}

try:
    print(f"Attempting to login at {URL}...")
    response = requests.post(URL, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Text: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")
