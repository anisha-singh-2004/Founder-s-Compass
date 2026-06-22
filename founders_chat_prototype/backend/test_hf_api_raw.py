import os
import requests
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
model_id = "sentence-transformers/all-MiniLM-L6-v2"
api_url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{model_id}"
headers = {"Authorization": f"Bearer {hf_token}"}

def query(payload):
    response = requests.post(api_url, headers=headers, json=payload)
    return response

print(f"Testing API: {api_url}")
response = query({"inputs": "Hello world"})

print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")
