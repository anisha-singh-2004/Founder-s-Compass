import requests
import time

def test_backend():
    url = "http://localhost:8000/chat"
    payload = {
        "message": "Hello, are you ready?",
        "history": []
    }
    
    print("Waiting for server to start...")
    for i in range(10):
        try:
            response = requests.get("http://localhost:8000/health")
            if response.status_code == 200:
                print("Server is up!")
                break
        except:
            time.sleep(2)
            print(f"Retrying... {i+1}")
    else:
        print("Server failed to start.")
        return

    print(f"Sending request to {url}...")
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_backend()
