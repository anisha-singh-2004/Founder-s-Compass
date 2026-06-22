import os
from datasets import load_dataset
from huggingface_hub import login

# 1. Login (User will be prompted if token not found)
# You can also set HUGGINGFACE_TOKEN in your .env file
token = os.getenv("HUGGINGFACE_TOKEN")
if token:
    login(token=token)
else:
    print("⚠️ No HUGGINGFACE_TOKEN found in environment variables.")
    print("Please run 'huggingface-cli login' in your terminal first, or paste your token when prompted.")
    login()

# 2. Configuration
LOCAL_FILE = "combined_indian_legal_dataset.jsonl"
REPO_NAME = "founders-compass-legal-dataset" 

print(f"🚀 Loading local dataset: {LOCAL_FILE}...")
dataset = load_dataset("json", data_files=LOCAL_FILE, split="train")

print(f"📊 Dataset Info: {len(dataset)} examples")

# 3. Push to Hub
print("📤 Pushing to Hugging Face Hub...")
try:
    # This will create a private dataset by default for safety
    dataset.push_to_hub(REPO_NAME, private=True)
    print(f"✅ Success! Dataset uploaded to: https://huggingface.co/datasets/{login.get_username()}/{REPO_NAME}")
    print(f"\n📋 To use this in your notebook, replace the dataset loading line with:")
    print(f'   dataset = load_dataset("{login.get_username()}/{REPO_NAME}", split="train")')
except Exception as e:
    print(f"❌ Error uploading: {e}")
