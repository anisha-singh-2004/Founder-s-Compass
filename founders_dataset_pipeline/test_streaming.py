import os
from dotenv import load_dotenv
from datasets import load_dataset
import traceback

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

print("Testing Indian Legal Texts with streaming=True...")
try:
    dataset = load_dataset("Techmaestro369/indian-legal-texts-finetuning", "default", split="train", token=HF_TOKEN, streaming=True)
    print("Successfully loaded in streaming mode.")
    print("First 5 items:")
    for i, item in enumerate(dataset):
        if i >= 5: break
        print(item.keys())
except Exception:
    traceback.print_exc()
