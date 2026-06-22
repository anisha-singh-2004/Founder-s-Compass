import os
import json
import logging
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # founders_chat_prototype
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data", "final")
CHUNKS_FILE = os.path.join(DATA_DIR, "pdf_chunks.jsonl")
VECTOR_DB_DIR = os.path.join(BASE_DIR, "backend", "faiss_index")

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
                # Create LangChain Document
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
    """Creates the FAISS index."""
    documents = load_chunks()
    if not documents:
        return

    logger.info("Initializing embeddings (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    logger.info(f"Creating vector store in {VECTOR_DB_DIR}...")
    # This will create and persist the vector store
    vector_store = FAISS.from_documents(
        documents=documents,
        embedding=embeddings
    )
    
    vector_store.save_local(VECTOR_DB_DIR)
    
    logger.info("Indexing complete.")

if __name__ == "__main__":
    create_index()
