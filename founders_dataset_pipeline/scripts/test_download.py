import os
import requests

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
RAG_DIR = os.path.join(DATA_DIR, "raw", "rag")

def test_download():
    urls = [
        ("https://www.indiacode.nic.in/bitstream/123456789/2043/1/A2009-06.pdf", "test_LLP.pdf"),
        ("https://www.startupindia.gov.in/content/dam/invest-india/Startup/StartupIndia-Action-Plan.pdf", "test_ActionPlan.pdf")
    ]
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    
    for url, filename in urls:
        filepath = os.path.join(RAG_DIR, filename)
        print(f"Attempting to download {filename} from {url}")
        
        try:
            response = requests.get(url, stream=True, verify=False, timeout=10, headers=headers)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"Download successful. File size: {os.path.getsize(filepath)}")
            else:
                print(f"Download failed with status {response.status_code}")
                
        except Exception as e:
            print(f"Exception: {e}")

if __name__ == "__main__":
    test_download()
