import pickle
import numpy as np
from typing import List
from langchain_core.embeddings import Embeddings
from pathlib import Path

class TFIDFEmbeddings(Embeddings):
    def __init__(self, index_dir):
        self.index_dir = Path(index_dir)
        self.vectorizer = None
        self._load_vectorizer()
        
    def _load_vectorizer(self):
        with open(self.index_dir / "vectorizer.pkl", "rb") as f:
            self.vectorizer = pickle.load(f)
            
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed documents using TF-IDF"""
        # Transform to sparse matrix
        vectors = self.vectorizer.transform(texts)
        # Convert to dense array (might be large, but okay for batches)
        # Ragas expects list of floats
        return vectors.toarray().tolist()

    def embed_query(self, text: str) -> List[float]:
        """Embed query using TF-IDF"""
        vector = self.vectorizer.transform([text])
        return vector.toarray()[0].tolist()
