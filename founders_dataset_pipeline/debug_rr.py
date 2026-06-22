from datasets import load_dataset
from tqdm import tqdm

print("Testing Rhetorical-Role...")
try:
    dataset = load_dataset("opennyaiorg/InRhetoricalRoles", split="train")
    print(f"Loaded dataset with {len(dataset)} items.")
    
    processed_count = 0
    for i, item in enumerate(dataset):
        if i >= 5: break
        print(f"Item {i} keys: {item.keys()}")
        sentences = item.get('text', [])
        labels = item.get('labels', [])
        print(f"Sentences: {len(sentences)}, Labels: {len(labels)}")
        
        if len(sentences) == len(labels):
            processed_count += 1
            
    print(f"Successfully processed sample items.")
except Exception as e:
    import traceback
    with open("rr_error.txt", "w") as f:
        f.write(traceback.format_exc())
    print("Error logged to rr_error.txt")
