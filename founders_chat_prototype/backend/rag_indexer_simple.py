"""
Simple RAG Indexer using TF-IDF (no sentence-transformers needed)
This avoids the complex PyTorch dependencies
"""
import os
import json
import logging
import pickle
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR.parent / "data" / "final"
CHUNKS_FILE = DATA_DIR / "pdf_chunks.jsonl"
INDEX_DIR = Path(__file__).parent / "simple_index"

def load_chunks():
    """Load PDF chunks"""
    if not CHUNKS_FILE.exists():
        logger.error(f"Chunks file not found at {CHUNKS_FILE}")
        return [], []
    
    texts = []
    metadata = []
    
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line)
                texts.append(data["text"])
                metadata.append({"source": data["source"]})
            except json.JSONDecodeError:
                continue
    
    logger.info(f"Loaded {len(texts)} chunks")
    return texts, metadata

def create_index():
    """Create TF-IDF index"""
    texts, metadata = load_chunks()
    if not texts:
        return
    
    logger.info("Creating TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),
        stop_words='english'
    )
    
    logger.info("Fitting vectorizer and creating vectors...")
    tfidf_matrix = vectorizer.fit_transform(texts)
    
    # Save everything
    INDEX_DIR.mkdir(exist_ok=True)
    
    logger.info(f"Saving index to {INDEX_DIR}...")
    with open(INDEX_DIR / "vectorizer.pkl", "wb") as f:
        pickle.dump(vectorizer, f)
    
    with open(INDEX_DIR / "tfidf_matrix.pkl", "wb") as f:
        pickle.dump(tfidf_matrix, f)
    
    with open(INDEX_DIR / "texts.pkl", "wb") as f:
        pickle.dump(texts, f)
    
    with open(INDEX_DIR / "metadata.pkl", "wb") as f:
        pickle.dump(metadata, f)
    
    logger.info("✅ Indexing complete!")
    logger.info(f"   Total chunks: {len(texts)}")
    logger.info(f"   Vocabulary size: {len(vectorizer.vocabulary_)}")

if __name__ == "__main__":
    create_index()
