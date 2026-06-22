import os
import json
import logging
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data", "final")
CHUNKS_FILE = os.path.join(DATA_DIR, "pdf_chunks.jsonl")
VECTOR_DB_DIR = os.path.join(BASE_DIR, "backend", "faiss_index_fast")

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
    """Creates the FAISS index using FastEmbed."""
    documents = load_chunks()
    if not documents:
        return
    
    # LIMIT FOR SPEED TESTING
    documents = documents[:200]
    logger.info(f"⚠️ Limiting to {len(documents)} chunks for speed.")

    logger.info("Initializing FastEmbed embeddings (BAAI/bge-small-en-v1.5)...")
    # FastEmbed uses BAAI/bge-small-en-v1.5 by default which is excellent
    embeddings = FastEmbedEmbeddings()

    logger.info(f"Creating vector store in {VECTOR_DB_DIR}...")
    
    try:
        vector_store = FAISS.from_documents(
            documents=documents,
            embedding=embeddings
        )
        
        vector_store.save_local(VECTOR_DB_DIR)
        logger.info("✅ Indexing complete using FastEmbed!")
        
    except Exception as e:
        logger.error(f"❌ Indexing failed: {e}")
        with open("indexer_error.txt", "w") as f:
            f.write(str(e))

if __name__ == "__main__":
    create_index()
