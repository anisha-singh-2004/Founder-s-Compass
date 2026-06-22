import os
import requests
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
headers = {"Authorization": f"Bearer {hf_token}"}

configs = [
    {
        "url": "https://api-inference.huggingface.co/pipeline/feature-extraction/sentence-transformers/all-MiniLM-L6-v2",
        "payload": {"inputs": ["Hello world"], "options": {"wait_for_model": True}}
    },
    {
        "url": "https://api-inference.huggingface.co/pipeline/feature-extraction/BAAI/bge-small-en-v1.5",
        "payload": {"inputs": ["Hello world"], "options": {"wait_for_model": True}}
    },
    {
        "url": "https://api-inference.huggingface.co/models/BAAI/bge-small-en-v1.5",
        "payload": {"inputs": ["Hello world"], "options": {"wait_for_model": True}}
    }
]

for config in configs:
    print(f"Testing: {config['url']}")
    try:
        response = requests.post(config['url'], headers=headers, json=config['payload'])
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            data = response.json()
            if isinstance(data, list):
                print(f"Shape: {len(data)} x {len(data[0]) if len(data)>0 and isinstance(data[0], list) else '?'}")
            break
        else:
            print(f"Error: {response.text[:200]}")
    except Exception as e:
        print(f"Exception: {e}")
    print("-" * 50)
