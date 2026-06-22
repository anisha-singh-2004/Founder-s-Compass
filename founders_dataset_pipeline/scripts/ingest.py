import pandas as pd
import os
from pypdf import PdfReader

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
RAW_YC_DIR = os.path.join(DATA_DIR, "raw", "global", "YC")
RAW_CB_DIR = os.path.join(DATA_DIR, "raw", "global", "crunchbase")
RAW_HF_DIR = os.path.join(DATA_DIR, "raw", "global", "hf")
RAW_RAG_DIR = os.path.join(DATA_DIR, "raw", "rag")
CLEANED_DIR = os.path.join(DATA_DIR, "cleaned")

def load_yc_data():
    print("Loading YC data...")
    founders_path = os.path.join(RAW_YC_DIR, "Founders.csv")
    startups_path = os.path.join(RAW_YC_DIR, "Startups.csv")
    
    if not os.path.exists(founders_path) or not os.path.exists(startups_path):
        print(f"Error: YC data not found at {RAW_YC_DIR}")
        return None, None

    founders_df = pd.read_csv(founders_path)
    startups_df = pd.read_csv(startups_path)
    
    print(f"Loaded {len(founders_df)} founders and {len(startups_df)} startups.")
    return founders_df, startups_df

def load_crunchbase_data():
    print("Loading Crunchbase data...")
    objects_path = os.path.join(RAW_CB_DIR, "objects.csv")
    
    if not os.path.exists(objects_path):
        print(f"Error: Crunchbase data not found at {objects_path}")
        return None

    # Read only necessary columns to save memory if needed, but objects.csv isn't huge
    try:
        df = pd.read_csv(objects_path, low_memory=False)
        print(f"Loaded Crunchbase objects with {len(df)} rows.")
        return df
    except Exception as e:
        print(f"Error loading Crunchbase data: {e}")
        return None

def load_hf_data():
    print("Loading Hugging Face data...")
    hf_datasets = {}
    
    if not os.path.exists(RAW_HF_DIR):
        print(f"Error: HF directory not found at {RAW_HF_DIR}")
        return hf_datasets

    for dataset_name in os.listdir(RAW_HF_DIR):
        dataset_path = os.path.join(RAW_HF_DIR, dataset_name)
        if os.path.isdir(dataset_path):
            print(f"Loading {dataset_name}...")
            try:
                # We can't easily load 'from disk' into a single object to return without 'datasets' lib
                # But ingest.py is supposed to just load and save cleaned. 
                # For HF datasets, they are already structured. We might just want to pass the path 
                # or load them to CSV for uniformity. Let's load to pandas for uniformity if possible, 
                # or just copy them to cleaned.
                # Actually, let's just return the paths for preprocess.py to handle, 
                # OR convert them to a standard intermediate format (JSONL) here.
                
                # Let's use the datasets library since we have it
                from datasets import load_from_disk
                ds = load_from_disk(dataset_path)
                hf_datasets[dataset_name] = ds
                print(f"Loaded {dataset_name} with {len(ds)} rows (train split usually).")
            except Exception as e:
                print(f"Error loading {dataset_name}: {e}")
                
    return hf_datasets

def load_pdf_data():
    print("Loading PDF data...")
    
    if not os.path.exists(RAW_RAG_DIR):
        print(f"Error: RAG directory not found at {RAW_RAG_DIR}")
        return None

    pdf_files = [f for f in os.listdir(RAW_RAG_DIR) if f.endswith('.pdf')]
    print(f"Found {len(pdf_files)} PDF files.")
    
    all_text = ""
    for pdf_file in pdf_files:
        pdf_path = os.path.join(RAW_RAG_DIR, pdf_file)
        print(f"Processing {pdf_file}...")
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            all_text += f"\n--- START OF {pdf_file} ---\n{text}\n--- END OF {pdf_file} ---\n"
        except Exception as e:
            print(f"Error reading {pdf_file}: {e}")
    
    print(f"Loaded total {len(all_text)} characters from PDFs.")
    return all_text

def main():
    os.makedirs(CLEANED_DIR, exist_ok=True)
    
    # Process YC Data
    founders_df, startups_df = load_yc_data()
    if founders_df is not None and startups_df is not None:
        # Merge or just save as cleaned csv
        founders_df.to_csv(os.path.join(CLEANED_DIR, "founders.csv"), index=False)
        startups_df.to_csv(os.path.join(CLEANED_DIR, "startups.csv"), index=False)
        print("Saved YC data to cleaned directory (CSV).")

    # Process Crunchbase Data
    cb_df = load_crunchbase_data()
    if cb_df is not None:
        cb_df.to_csv(os.path.join(CLEANED_DIR, "crunchbase_objects.csv"), index=False)
        print("Saved Crunchbase data to cleaned directory (CSV).")

    # Process HF Data
    hf_data = load_hf_data()
    for name, ds in hf_data.items():
        # Save as JSONL for easy reading in preprocess
        # Assuming 'train' split exists or it's a DatasetDict
        if hasattr(ds, 'keys') and 'train' in ds.keys():
            df = ds['train'].to_pandas()
        else:
            df = ds.to_pandas()
            
        df.to_json(os.path.join(CLEANED_DIR, f"hf_{name}.jsonl"), orient='records', lines=True)
        print(f"Saved {name} to cleaned directory (JSONL).")

    # Process PDF Data
    pdf_text = load_pdf_data()
    if pdf_text:
        with open(os.path.join(CLEANED_DIR, "rag_documents.txt"), "w", encoding="utf-8") as f:
            f.write(pdf_text)
        print("Saved RAG documents to cleaned directory.")

if __name__ == "__main__":
    main()
