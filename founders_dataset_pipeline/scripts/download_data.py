import os
import requests

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
RAG_DIR = os.path.join(DATA_DIR, "raw", "rag")

DATASETS = {
    "LLP_Act_2008.pdf": "https://www.indiacode.nic.in/bitstream/123456789/2043/1/A2009-06.pdf",
    "GST_Act_2017.pdf": "https://www.indiacode.nic.in/bitstream/123456789/6845/1/A2017-12.pdf",
    "Income_Tax_Act_1961.pdf": "https://www.indiacode.nic.in/bitstream/123456789/1632/1/income_tax_act_1961.pdf",
    "MSME_Development_Act_2006.pdf": "https://www.indiacode.nic.in/bitstream/123456789/2058/1/A2006-27.pdf",
    "MCA_Corporate_Laws_Portal.html": "https://www.mca.gov.in/content/mca/global/en/home.html",
    "SPICe_Plus_Guide.pdf": "https://www.mca.gov.in/bin/dms/getdocument?mds=iKp2zT2d80N_1IKN4kUTrw==&type=open",
    "AGILE_PRO_Incorporation_Forms.pdf": "https://www.mca.gov.in/bin/dms/getdocument?mds=wJBDZdwsB4XvQ9tVQyKygA==&type=open",
    "DIR_3_KYC_Guide.pdf": "https://www.mca.gov.in/bin/dms/getdocument?mds=2pOLW91u5uRjgbXqFj9G2A==&type=open",
    "Startup_India_Action_Plan.pdf": "https://www.startupindia.gov.in/content/dam/invest-india/Startup/StartupIndia-Action-Plan.pdf",
    "DPIIT_Startup_Recognition.pdf": "https://dpiit.gov.in/sites/default/files/StartupIndiaNotification_31012019.pdf",
    "Startup_India_Exemptions_80IAC.pdf": "https://www.startupindia.gov.in/content/dam/invest-india/Startup/Startup_India_Section_80IAC.pdf",
    "RBI_Master_Direction_Current_Account.pdf": "https://rbidocs.rbi.org.in/rdocs/notification/PDFs/MD10041FBBB.pdf",
    "RBI_Master_Circular_FDI.pdf": "https://rbidocs.rbi.org.in/rdocs/Content/PDFs/MD_56.pdf",
    "FEMA_Regulations.pdf": "https://www.indiacode.nic.in/bitstream/123456789/2155/1/FEMA_1999.pdf",
    "MSME_New_Definition.pdf": "https://msme.gov.in/sites/default/files/MSME_gazette_notification.pdf",
    "Startup_India_Learning_Program.pdf": "https://www.startupindia.gov.in/content/dam/invest-india/Startup/StartupIndiaLearningProgram.pdf",
    "NITI_Aayog_Startup_Report.pdf": "https://www.niti.gov.in/sites/default/files/2021-02/Startup_Report_2021.pdf"
}

def download_file(url, filename):
    filepath = os.path.join(RAG_DIR, filename)
    if os.path.exists(filepath):
        print(f"File already exists: {filename}")
        return

    print(f"Downloading {filename}...")
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    try:
        response = requests.get(url, stream=True, verify=False, headers=headers, timeout=30)
        print(f"Status Code: {response.status_code}")
        if response.status_code != 200:
            print(f"Failed to download {filename}: Status {response.status_code}")
            return
            
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Downloaded {filename}")
    except Exception as e:
        print(f"Failed to download {filename}: {e}")

def main():
    os.makedirs(RAG_DIR, exist_ok=True)
    
    # Suppress InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)

    for filename, url in DATASETS.items():
        download_file(url, filename)

if __name__ == "__main__":
    main()
