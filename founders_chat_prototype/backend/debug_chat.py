import requests
import json

BASE_URL = "http://localhost:8000"

def test_chat():
    # 1. Login to get a user ID (optional but good for realism)
    print("1. Logging in...")
    login_payload = {"username": "debug_user_1", "password": "password123"}
    try:
        res = requests.post(f"{BASE_URL}/login", json=login_payload)
        if res.status_code == 200:
            user_id = res.json()["user_id"]
            print(f"   Login successful. User ID: {user_id}")
        else:
            print(f"   Login failed: {res.text}")
            user_id = None
    except Exception as e:
        print(f"   Login request failed: {e}")
        user_id = None

    # 2. Send Chat Message
    print("\n2. Sending Chat Message...")
    chat_payload = {
        "message": "What is a startup?",
        "history": [],
        "user_id": user_id
    }
    
    try:
        res = requests.post(f"{BASE_URL}/chat", json=chat_payload, timeout=180)
        print(f"   Status Code: {res.status_code}")
        if res.status_code != 200:
            print(f"   Error Response: {res.text}")
        else:
            print("   Success!")
            print(f"   Answer: {res.json().get('answer')[:100]}...")
            print(f"   Agent: {res.json().get('agent')}")
            
    except Exception as e:
        print(f"   Chat request failed: {e}")

def test_ollama_direct():
    print("\n3. Testing Ollama Direct...")
    try:
        res = requests.post("http://localhost:11434/api/generate", 
                          json={"model": "llama3:latest", "prompt": "Hi", "stream": False})
        if res.status_code == 200:
            print("   Ollama is UP and responding!")
        else:
            print(f"   Ollama Error: {res.status_code} - {res.text}")
    except Exception as e:
        print(f"   Ollama Connection Failed: {e}")

if __name__ == "__main__":
    test_ollama_direct()
    test_chat()
