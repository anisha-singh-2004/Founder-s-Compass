import os
from dotenv import load_dotenv
from datasets import load_dataset

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

print("Loading BhashaBench...")
dataset = load_dataset("bharatgenai/BhashaBench-Legal", "English", split="test", token=HF_TOKEN)
print("Keys:", list(dataset[0].keys()))
print("First Item:", dataset[0])
