import os
import json
import logging
from datasets import load_dataset
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load env vars
load_dotenv()

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data", "final")
OUTPUT_FILE = os.path.join(DATA_DIR, "pdf_chunks.jsonl")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

def import_dataset(dataset_name="wikitext", config_name="wikitext-2-raw-v1", split="train", limit=100):
    """
    Imports a dataset from Hugging Face and saves it to a JSONL file.
    
    Args:
        dataset_name (str): Name of the dataset to load.
        config_name (str): Configuration name (if applicable).
        split (str): Split to load (e.g., 'train', 'test').
        limit (int): Number of items to import (None for all).
    """
    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        logger.error("HF_TOKEN not found in environment variables.")
        return

    logger.info(f"Loading dataset: {dataset_name} ({config_name})...")
    
    try:
        # Load dataset
        dataset = load_dataset(dataset_name, config_name, split=split, token=hf_token, streaming=True)
        
        logger.info(f"Dataset loaded. Processing first {limit if limit else 'all'} items...")
        
        count = 0
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            for item in dataset:
                text = item.get("text", "").strip()
                
                # Skip empty text
                if not text:
                    continue
                
                # Create document structure expected by RAG indexer
                doc = {
                    "text": text,
                    "source": f"hf_{dataset_name}_{config_name}"
                }
                
                f.write(json.dumps(doc) + "\n")
                count += 1
                
                if limit and count >= limit:
                    break
        
        logger.info(f"Successfully imported {count} items to {OUTPUT_FILE}")

    except Exception as e:
        logger.error(f"Failed to import dataset: {e}")

if __name__ == "__main__":
    # You can change these parameters to import different datasets
    # Common datasets: 'squad', 'cnn_dailymail', 'wikitext', etc.
    import_dataset(dataset_name="wikitext", config_name="wikitext-2-raw-v1", limit=500)
