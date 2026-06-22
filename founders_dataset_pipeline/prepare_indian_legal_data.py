import json
import os
from datasets import load_dataset
import pandas as pd
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

# Configuration
OUTPUT_FILE = "d:/FoundersCompass/founders_dataset_pipeline/combined_indian_legal_dataset.jsonl"
EXISTING_DATASET = "d:/FoundersCompass/data/final/instruction_dataset.jsonl"

def format_alpaca(instruction, input_text, output):
    return {
        "instruction": instruction,
        "input": input_text,
        "output": output
    }

def process_bhashabench():
    print("Processing BharatGenAI/BhashaBench-Legal...")
    try:
        # BhashaBench is a gated dataset, requires authentication
        dataset = load_dataset("bharatgenai/BhashaBench-Legal", "English", split="test", token=HF_TOKEN)
        
        processed_data = []
        for item in tqdm(dataset):
            question = item.get('question', '')
            options = f"A) {item.get('option_a', '')}\nB) {item.get('option_b', '')}\nC) {item.get('option_c', '')}\nD) {item.get('option_d', '')}"
            correct_option = item.get('correct_answer', '')
            
            # Create a meaningful output
            # If we want the full answer text, we'd need to map back, but 'B' is what is provided.
            # Let's provide the letter and the text if possible, or just the letter.
            # For now, let's just use the letter as the ground truth output.
            
            if question and correct_option:
                processed_data.append(format_alpaca(question, options, correct_option))
        return processed_data
    except Exception as e:
        print(f"⚠️ Could not load BhashaBench: {e}")
        if "gated dataset" in str(e).lower():
            print("👉 ACTION REQUIRED: Please visit https://huggingface.co/datasets/bharatgenai/BhashaBench-Legal and accept the terms.")
        return []

def process_indian_legal_texts():
    print("Processing Techmaestro369/indian-legal-texts-finetuning...")
    try:
        # Explicitly use 'default' configuration and streaming=True to avoid schema errors
        dataset = load_dataset("Techmaestro369/indian-legal-texts-finetuning", "default", split="train", token=HF_TOKEN, streaming=True)
        processed_data = []
        # Iterate over streaming dataset
        for item in tqdm(dataset):
            instruction = item.get('question', '')
            output = item.get('answer', '')
            
            if instruction and output:
                processed_data.append(format_alpaca(instruction, "", output))
        return processed_data
    except Exception as e:
        print(f"Error processing Indian Legal Texts: {e}")
        return []

def process_rhetorical_role():
    print("Processing OpenNyAI/InRhetoricalRoles...")
    try:
        dataset = load_dataset("opennyaiorg/InRhetoricalRoles", split="train")
        print(f"DEBUG: Loaded Rhetorical-Role with {len(dataset)} items.")
        processed_data = []
        for i, item in enumerate(tqdm(dataset)):
            # Correct parsing for Rhetorical-Role dataset
            # Structure: item['data']['text'] is full text (unused here if we use annotations)
            # item['annotations'][0]['result'] contains list of labeled segments
            
            results = item.get('annotations', [{}])[0].get('result', [])
            
            # Create a few examples from each document
            for j in range(min(len(results), 5)): # Take first 5 segments per doc
                segment = results[j]
                value = segment.get('value', {})
                sentence = value.get('text', '').strip()
                labels = value.get('labels', [])
                
                if sentence and labels:
                    label = labels[0]
                    
                    instruction = "Identify the rhetorical role of the following sentence from a legal judgement."
                    input_text = sentence
                    output = label
                    
                    processed_data.append(format_alpaca(instruction, input_text, output))
                
        return processed_data
    except Exception as e:
        print(f"Error processing Rhetorical Role: {e}")
        return []

def load_existing_dataset():
    print(f"Loading existing dataset from {EXISTING_DATASET}...")
    data = []
    if os.path.exists(EXISTING_DATASET):
        with open(EXISTING_DATASET, 'r', encoding='utf-8') as f:
            for line in f:
                data.append(json.loads(line))
    return data

def main():
    all_data = []
    
    # 1. Load Existing YC Data
    yc_data = load_existing_dataset()
    all_data.extend(yc_data)
    print(f"Loaded {len(yc_data)} existing examples.")

    # 2. Process New Datasets
    # Note: Some datasets might require authentication or specific configs.
    # We will wrap in try-except blocks.
    
    legal_texts = process_indian_legal_texts()
    all_data.extend(legal_texts)
    print(f"Added {len(legal_texts)} examples from Indian Legal Texts.")

    bhasha_data = process_bhashabench()
    all_data.extend(bhasha_data)
    print(f"Added {len(bhasha_data)} examples from BhashaBench.")

    rhetorical_data = process_rhetorical_role()
    all_data.extend(rhetorical_data)
    print(f"Added {len(rhetorical_data)} examples from Rhetorical-Role.")
    
    # 3. Save Combined Dataset
    print(f"Saving {len(all_data)} total examples to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for item in all_data:
            f.write(json.dumps(item) + '\n')
    
    print("Done!")

if __name__ == "__main__":
    main()
