import pandas as pd
import os
import json

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
CLEANED_DIR = os.path.join(DATA_DIR, "cleaned")
FINAL_DIR = os.path.join(DATA_DIR, "final")

def preprocess_yc_data():
    print("Preprocessing YC data...")
    founders_path = os.path.join(CLEANED_DIR, "founders.csv")
    startups_path = os.path.join(CLEANED_DIR, "startups.csv")
    
    if not os.path.exists(founders_path) or not os.path.exists(startups_path):
        print("Cleaned data not found.")
        return

    founders_df = pd.read_csv(founders_path)
    startups_df = pd.read_csv(startups_path)
    
    # Merge on Company
    # Note: Founders.csv has 'Company', Startups.csv has 'Company'
    # Check for duplicates or multiple founders per company
    
    # Group founders by company
    founders_grouped = founders_df.groupby('Company')['Founder'].apply(lambda x: ', '.join(x)).reset_index()
    
    merged_df = pd.merge(startups_df, founders_grouped, on='Company', how='left')
    
    dataset = []
    for _, row in merged_df.iterrows():
        company = row.get('Company', 'Unknown')
        description = row.get('Description', 'No description available.')
        founders = row.get('Founder', 'Unknown founders')
        location = row.get('Headquarters (City)', 'Unknown location')
        
        # Create instruction tuning format
        entry = {
            "instruction": f"Describe the startup {company}.",
            "input": "",
            "output": f"{company} is a startup based in {location}. {description} It was founded by {founders}."
        }
        dataset.append(entry)
    
    output_path = os.path.join(FINAL_DIR, "formatted_startups.jsonl")
    with open(output_path, "w", encoding="utf-8") as f:
        for entry in dataset:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Saved {len(dataset)} entries from YC to {output_path}")

def preprocess_crunchbase_data():
    print("Preprocessing Crunchbase data...")
    objects_path = os.path.join(CLEANED_DIR, "crunchbase_objects.csv")
    
    if not os.path.exists(objects_path):
        print("Cleaned Crunchbase data not found.")
        return

    # Read in chunks if necessary, but for now just read all
    try:
        df = pd.read_csv(objects_path, low_memory=False)
    except Exception as e:
        print(f"Error reading Crunchbase CSV: {e}")
        return

    # Filter for companies with descriptions
    df = df[df['entity_type'] == 'Company']
    df = df.dropna(subset=['description'])
    
    dataset = []
    for _, row in df.iterrows():
        name = row.get('name', 'Unknown Company')
        description = row.get('description', '')
        overview = row.get('overview', '')
        
        # Combine description and overview if available
        full_desc = f"{description} {overview}".strip()
        
        if len(full_desc) < 50: # Skip very short descriptions
            continue
            
        entry = {
            "instruction": f"Describe the company {name}.",
            "input": "",
            "output": full_desc
        }
        dataset.append(entry)
    
    # Append to existing file or create new one? Let's append to the same file for simplicity
    output_path = os.path.join(FINAL_DIR, "formatted_startups.jsonl")
    with open(output_path, "a", encoding="utf-8") as f: # Append mode
        for entry in dataset:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Appended {len(dataset)} entries from Crunchbase to {output_path}")

def preprocess_hf_data():
    print("Preprocessing Hugging Face data...")
    
    # Process Startup Interviews
    interviews_path = os.path.join(CLEANED_DIR, "hf_startup_interviews.jsonl")
    if os.path.exists(interviews_path):
        try:
            df = pd.read_json(interviews_path, lines=True)
            dataset = []
            for _, row in df.iterrows():
                # Adjust column names based on actual dataset structure
                # Glavin001/startup-interviews usually has 'title', 'interview' or similar
                # Let's assume a generic text field if specific ones aren't found
                text = row.get('text', '')
                if not text:
                    continue
                    
                entry = {
                    "instruction": "Analyze this startup interview.",
                    "input": "",
                    "output": text
                }
                dataset.append(entry)
            
            output_path = os.path.join(FINAL_DIR, "formatted_startups.jsonl")
            with open(output_path, "a", encoding="utf-8") as f:
                for entry in dataset:
                    f.write(json.dumps(entry) + "\n")
            print(f"Appended {len(dataset)} entries from Startup Interviews.")
        except Exception as e:
            print(f"Error processing Startup Interviews: {e}")

    # Process Startups V2
    v2_path = os.path.join(CLEANED_DIR, "hf_startups_v2.jsonl")
    if os.path.exists(v2_path):
        try:
            df = pd.read_json(v2_path, lines=True)
            dataset = []
            for _, row in df.iterrows():
                # TuningAI/Startups_V2 likely has Q&A format
                question = row.get('question', '') or row.get('instruction', '')
                answer = row.get('answer', '') or row.get('response', '') or row.get('output', '')
                
                if question and answer:
                    entry = {
                        "instruction": question,
                        "input": "",
                        "output": answer
                    }
                    dataset.append(entry)
            
            output_path = os.path.join(FINAL_DIR, "formatted_startups.jsonl")
            with open(output_path, "a", encoding="utf-8") as f:
                for entry in dataset:
                    f.write(json.dumps(entry) + "\n")
            print(f"Appended {len(dataset)} entries from Startups V2.")
        except Exception as e:
            print(f"Error processing Startups V2: {e}")

def main():
    os.makedirs(FINAL_DIR, exist_ok=True)
    # Clear the file first if we are appending
    output_path = os.path.join(FINAL_DIR, "formatted_startups.jsonl")
    if os.path.exists(output_path):
        os.remove(output_path)
        
    preprocess_yc_data()
    preprocess_crunchbase_data()
    preprocess_hf_data()

if __name__ == "__main__":
    main()
