"""
Upload LoRA adapters to Hugging Face Hub
This allows us to use HF Inference API without local hardware constraints
"""
from huggingface_hub import HfApi, login
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv("d:/FoundersCompass/founders_chat_prototype/backend/.env")
HF_TOKEN = os.getenv("HF_TOKEN")

# Paths
ADAPTER_DIR = Path("d:/FoundersCompass/models/lora_adapters")

# Login to Hugging Face
print("🔐 Logging in to Hugging Face...")
login(token=HF_TOKEN)

# Initialize API
api = HfApi()

# Create repository name (you can change this)
REPO_NAME = "founders-llama-adapters"
USERNAME = "wyiwe"  # Your HF username
REPO_ID = f"{USERNAME}/{REPO_NAME}"

print(f"📤 Uploading adapters to {REPO_ID}...")

try:
    # Create repository (will skip if exists)
    api.create_repo(
        repo_id=REPO_ID,
        repo_type="model",
        exist_ok=True,
        private=False,  # Set to True if you want it private
    )
    
    # Upload the entire adapter directory
    api.upload_folder(
        folder_path=str(ADAPTER_DIR),
        repo_id=REPO_ID,
        repo_type="model",
    )
    
    print(f"✅ Upload complete!")
    print(f"🔗 Model URL: https://huggingface.co/{REPO_ID}")
    print(f"\nYou can now use this model with:")
    print(f"  - Hugging Face Inference API")
    print(f"  - Any device with internet access")
    print(f"  - No local GPU required!")
    
except Exception as e:
    print(f"❌ Upload failed: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure your HF_TOKEN is valid")
    print("2. Replace 'anishasingh2555' with your actual HF username")
    print("3. Check your internet connection")
