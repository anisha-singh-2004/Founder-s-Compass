import os
import json
import logging
import sys
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.embeddings import CustomHFEmbeddings

# Load env vars
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data", "final")
CHUNKS_FILE = os.path.join(DATA_DIR, "pdf_chunks.jsonl")
VECTOR_DB_DIR = os.path.join(BASE_DIR, "backend", "faiss_index_api")

def load_chunks():
    """Loads chunks from the JSONL file."""
    if not os.path.exists(CHUNKS_FILE):
        logger.error(f"Chunks file not found at {CHUNKS_FILE}")
        return []

    documents = []
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line)
                doc = Document(
                    page_content=data["text"],
                    metadata={"source": data["source"]}
                )
                documents.append(doc)
            except json.JSONDecodeError:
                continue
    
    logger.info(f"Loaded {len(documents)} chunks.")
    return documents

def create_index():
    """Creates the FAISS index using Custom HF Embeddings."""
    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        logger.error("HF_TOKEN not found in .env")
        return

    documents = load_chunks()
    if not documents:
        return

    logger.info("Initializing Custom HF Embeddings...")
    embeddings = CustomHFEmbeddings(api_key=hf_token)

    logger.info(f"Creating vector store in {VECTOR_DB_DIR}...")
    
    try:
        vector_store = FAISS.from_documents(
            documents=documents,
            embedding=embeddings
        )
        
        vector_store.save_local(VECTOR_DB_DIR)
        logger.info("✅ Indexing complete using Serverless API!")
        
    except Exception as e:
        logger.error(f"❌ Indexing failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_index()
