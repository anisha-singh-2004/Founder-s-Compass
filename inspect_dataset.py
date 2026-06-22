from datasets import load_dataset
try:
    print("Trying OpenNyAI/Rhetorical-Role...")
    dataset = load_dataset("OpenNyAI/Rhetorical-Role", split="train")
    print(f"Dataset loaded. Size: {len(dataset)}")
    if len(dataset) > 0:
        print(f"First item: {dataset[0]}")
except Exception as e:
    print(f"Error: {e}")
