import requests
import json

BASE_URL = "http://localhost:8000"

def test_register(username, password):
    print(f"Testing Register: {username}")
    url = f"{BASE_URL}/register"
    payload = {"username": username, "password": password}
    try:
        res = requests.post(url, json=payload)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
        return res.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_login(username, password):
    print(f"Testing Login: {username}")
    url = f"{BASE_URL}/login"
    payload = {"username": username, "password": password}
    try:
        res = requests.post(url, json=payload)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
        return res.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_user = "debug_user_01"
    test_pass = "password123"
    
    # 1. Register
    if test_register(test_user, test_pass):
        # 2. Login
        test_login(test_user, test_pass)
    else:
        # If register fails (maybe already exists), try login anyway
        test_login(test_user, test_pass)
