from datasets import load_dataset
from tqdm import tqdm

def process_rhetorical_role():
    print("Processing OpenNyAI/InRhetoricalRoles...")
    try:
        dataset = load_dataset("opennyaiorg/InRhetoricalRoles", split="train")
        print(f"DEBUG: Loaded Rhetorical-Role with {len(dataset)} items.")
        processed_data = []
        for i, item in enumerate(tqdm(dataset)):
            sentences = item.get('text', [])
            labels = item.get('labels', [])
            
            if i < 1:
                print(f"Debug Item {i} Text: {item.get('data', {}).get('text', '')[:50]}")
                print(f"Debug Item {i} Result: {item.get('annotations', [{}])[0].get('result', [])[:1]}")
                # print(f"Debug Item {i} Content: {item}")

            if len(sentences) != len(labels):
                continue
                
            # Create a few examples from each document
            for j in range(min(len(sentences), 5)): # Take first 5 sentences per doc
                sentence = sentences[j]
                label = labels[j]
                
                # print(f"Sample: {sentence[:50]}... -> {label}")
                processed_data.append({"input": sentence, "output": label})
                
        print(f"Processed {len(processed_data)} items.")
        return processed_data
    except Exception as e:
        print(f"Error processing Rhetorical Role: {e}")
        import traceback
        traceback.print_exc()
        return []

if __name__ == "__main__":
    process_rhetorical_role()
