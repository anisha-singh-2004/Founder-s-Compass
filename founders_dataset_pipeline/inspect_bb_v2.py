import os
from dotenv import load_dotenv
from datasets import load_dataset

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

print("Loading BhashaBench...")
dataset = load_dataset("bharatgenai/BhashaBench-Legal", "English", split="test", token=HF_TOKEN)
with open("bb_keys.txt", "w") as f:
    f.write("--- KEYS ---\n")
    for key in dataset[0].keys():
        f.write(f"{key}\n")
    f.write("--- END KEYS ---\n")
    f.write(f"First Item: {dataset[0]}\n")
