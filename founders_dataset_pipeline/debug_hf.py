import os
from dotenv import load_dotenv
from datasets import load_dataset
import traceback

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")
print(f"Token present: {bool(HF_TOKEN)}")

print("Testing Indian Legal Texts...")
try:
    dataset = load_dataset("Techmaestro369/indian-legal-texts-finetuning", "default", split="train", token=HF_TOKEN)
    print("Success!")
except Exception as e:
    with open("error_log.txt", "a") as f:
        f.write(f"Error for Indian Legal Texts:\n{traceback.format_exc()}\n")

print("\nTesting BhashaBench...")
try:
    dataset = load_dataset("bharatgenai/BhashaBench-Legal", "English", split="test", token=HF_TOKEN)
    print(f"Success! Loaded {len(dataset)} items.")
    if len(dataset) > 0:
        print("First item keys:", dataset[0].keys())
        print("First item:", dataset[0])
except Exception as e:
    with open("error_log.txt", "a") as f:
        f.write(f"Error for BhashaBench:\n{traceback.format_exc()}\n")
