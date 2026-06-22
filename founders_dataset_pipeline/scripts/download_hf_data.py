import os
from datasets import load_dataset

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
HF_DIR = os.path.join(DATA_DIR, "raw", "global", "hf")

def download_hf_datasets():
    os.makedirs(HF_DIR, exist_ok=True)
    
    datasets_to_download = [
        ("Glavin001/startup-interviews", "startup_interviews"),
        ("TuningAI/Startups_V2", "startups_v2")
    ]
    
    for hf_id, local_name in datasets_to_download:
        print(f"Downloading {hf_id}...")
        try:
            dataset = load_dataset(hf_id)
            save_path = os.path.join(HF_DIR, local_name)
            dataset.save_to_disk(save_path)
            print(f"Saved {hf_id} to {save_path}")
        except Exception as e:
            print(f"Error downloading {hf_id}: {e}")

if __name__ == "__main__":
    download_hf_datasets()
