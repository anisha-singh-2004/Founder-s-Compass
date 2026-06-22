import os
import requests
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
model_id = "sentence-transformers/all-MiniLM-L6-v2"
headers = {"Authorization": f"Bearer {hf_token}"}

urls = [
    f"https://api-inference.huggingface.co/models/{model_id}",
    f"https://api-inference.huggingface.co/pipeline/feature-extraction/{model_id}",
    f"https://router.huggingface.co/hf-inference/models/{model_id}"
]

for url in urls:
    print(f"Testing: {url}")
    try:
        response = requests.post(url, headers=headers, json={"inputs": "Hello world"})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            print(response.json()[:2]) # Print first few numbers
            break
        else:
            print(f"Error: {response.text[:200]}")
    except Exception as e:
        print(f"Exception: {e}")
    print("-" * 50)
