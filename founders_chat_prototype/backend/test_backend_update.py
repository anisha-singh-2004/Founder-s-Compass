import requests
import time
import subprocess
import sys
import os

def log(msg):
    print(msg)
    with open("test_output.txt", "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def test_update_endpoint():
    # Clear log
    with open("test_output.txt", "w") as f:
        f.write("")

    # Start backend in background
    log("🚀 Starting backend server...")
    backend_process = subprocess.Popen(
        [sys.executable, "d:/FoundersCompass/founders_chat_prototype/backend/main.py"],
        cwd="d:/FoundersCompass/founders_chat_prototype/backend",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    try:
        # Wait for server to start
        log("⏳ Waiting for server to initialize...")
        time.sleep(15)  # Give it enough time to load index
        
        # Check health
        try:
            health = requests.get("http://localhost:8000/health")
            log(f"🏥 Health Check: {health.json()}")
        except Exception as e:
            log(f"❌ Health check failed: {e}")
            # Check if process is still running
            if backend_process.poll() is not None:
                log(f"Backend process exited with code {backend_process.returncode}")
                stdout, stderr = backend_process.communicate()
                log(f"STDOUT: {stdout.decode()}")
                log(f"STDERR: {stderr.decode()}")
            return

        # Trigger update
        log("🔄 Triggering /update-index...")
        response = requests.post("http://localhost:8000/update-index", params={"max_articles": 5})
        
        if response.status_code == 200:
            log(f"✅ Update Success: {response.json()}")
        else:
            log(f"❌ Update Failed: {response.status_code} - {response.text}")
            
    finally:
        # Cleanup
        log("🛑 Stopping backend server...")
        backend_process.terminate()
        backend_process.wait()

if __name__ == "__main__":
    test_update_endpoint()
