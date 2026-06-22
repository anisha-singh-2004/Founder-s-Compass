import requests
import time
import subprocess
import sys
import os

BASE_URL = "http://localhost:8000"

def log(msg):
    print(msg)
    with open("test_auth_output.txt", "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def test_auth_flow():
    # Clear log
    with open("test_auth_output.txt", "w") as f:
        f.write("")

    # Start backend
    log("🚀 Starting backend server...")
    backend_process = subprocess.Popen(
        [sys.executable, "d:/FoundersCompass/founders_chat_prototype/backend/main.py"],
        cwd="d:/FoundersCompass/founders_chat_prototype/backend",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    try:
        log("⏳ Waiting for server...")
        time.sleep(15)
        
        # 1. Register
        username = f"testuser_{int(time.time())}"
        password = "password123"
        log(f"📝 Registering {username}...")
        res = requests.post(f"{BASE_URL}/register", json={"username": username, "password": password})
        if res.status_code == 200:
            user_id = res.json()["user_id"]
            log(f"✅ Registered. User ID: {user_id}")
        else:
            log(f"❌ Registration failed: {res.text}")
            return

        # 2. Login
        log("🔑 Logging in...")
        res = requests.post(f"{BASE_URL}/login", json={"username": username, "password": password})
        if res.status_code == 200:
            log("✅ Login success")
        else:
            log(f"❌ Login failed: {res.text}")
            return

        # 3. Chat as User
        log("💬 Sending chat message...")
        payload = {
            "message": "What is 80-IAC?",
            "user_id": user_id
        }
        res = requests.post(f"{BASE_URL}/chat", json=payload)
        if res.status_code == 200:
            log("✅ Chat success")
        else:
            log(f"❌ Chat failed: {res.text}")

        # 4. Check History
        log("📜 Checking history...")
        res = requests.get(f"{BASE_URL}/history/{user_id}")
        if res.status_code == 200:
            history = res.json()
            log(f"✅ History retrieved: {len(history)} sessions")
        else:
            log(f"❌ History failed: {res.text}")

    except Exception as e:
        log(f"❌ Error: {e}")
    finally:
        log("🛑 Stopping backend...")
        backend_process.terminate()
        backend_process.wait()

if __name__ == "__main__":
    test_auth_flow()
