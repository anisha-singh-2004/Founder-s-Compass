import os
import requests
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
headers = {"Authorization": f"Bearer {hf_token}"}
model = "sentence-transformers/all-MiniLM-L6-v2"

urls = [
    f"https://router.huggingface.co/hf-inference/models/{model}",
    f"https://router.huggingface.co/models/{model}",
    f"https://api-inference.huggingface.co/models/{model}" # Retrying just in case
]

for url in urls:
    print(f"Testing: {url}")
    try:
        response = requests.post(url, headers=headers, json={"inputs": ["Hello world"], "options": {"wait_for_model": True}})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            print(response.json()[:1])
            break
        else:
            print(f"Error: {response.text[:200]}")
    except Exception as e:
        print(f"Exception: {e}")
    print("-" * 50)
