import pandas as pd
import json
import os
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR.parent / "data"
CLEANED_DIR = DATA_DIR / "cleaned"
OUTPUT_FILE = DATA_DIR / "final" / "instruction_dataset.jsonl"

def create_yc_instructions():
    """Convert YC Founders and Startups CSVs to Instruction format"""
    instructions = []
    
    # Load Data
    founders_path = CLEANED_DIR / "founders.csv"
    startups_path = CLEANED_DIR / "startups.csv"
    
    if not founders_path.exists() or not startups_path.exists():
        logger.error("YC CSV files not found.")
        return []
        
    founders_df = pd.read_csv(founders_path)
    startups_df = pd.read_csv(startups_path)
    
    logger.info(f"Loaded {len(founders_df)} founders and {len(startups_df)} startups.")
    
    # Process Startups
    for _, row in startups_df.iterrows():
        company = row.get("Company", "")
        desc = row.get("Description", "")
        year = row.get("Year Founded", "")
        location = row.get("Mapping Location", "")
        status = row.get("Satus", "") # Typo in CSV 'Satus'
        
        if not company or pd.isna(company):
            continue
            
        # 1. Description
        if desc and not pd.isna(desc):
            instructions.append({
                "instruction": f"What does {company} do?",
                "input": "",
                "output": str(desc)
            })
            
        # 2. Location/Year
        if year and location and not pd.isna(year) and not pd.isna(location):
            instructions.append({
                "instruction": f"When was {company} founded and where is it based?",
                "input": "",
                "output": f"{company} was founded in {int(year) if str(year).isdigit() else year} and is based in {location}."
            })
            
        # 3. Status
        if status and not pd.isna(status):
            instructions.append({
                "instruction": f"Is {company} still operating?",
                "input": "",
                "output": f"As of the last update, {company} is {status}."
            })

    # Process Founders
    # Join with startups to get context if needed, but simple "Who founded" works
    for _, row in founders_df.iterrows():
        founder = row.get("Founder", "")
        company = row.get("Company", "")
        
        if founder and company and not pd.isna(founder) and not pd.isna(company):
             instructions.append({
                "instruction": f"Who is the founder of {company}?",
                "input": "",
                "output": f"{founder} is a founder of {company}."
            })
            
    logger.info(f"Generated {len(instructions)} YC instructions.")
    return instructions

def main():
    os.makedirs(OUTPUT_FILE.parent, exist_ok=True)
    
    all_instructions = []
    
    # 1. YC Data
    yc_instructions = create_yc_instructions()
    all_instructions.extend(yc_instructions)
    
    # 2. Save to JSONL
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for item in all_instructions:
            f.write(json.dumps(item) + "\n")
            
    logger.info(f"✅ Saved {len(all_instructions)} instructions to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
