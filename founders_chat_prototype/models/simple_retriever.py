"""
Simple retriever using TF-IDF (no sentence-transformers)
"""
import pickle
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class SimpleRetriever:
    def __init__(self, index_dir):
        self.index_dir = Path(index_dir)
        self.vectorizer = None
        self.tfidf_matrix = None
        self.texts = None
        self.metadata = None
        self._load_index()
    
    def _load_index(self):
        """Load the TF-IDF index"""
        with open(self.index_dir / "vectorizer.pkl", "rb") as f:
            self.vectorizer = pickle.load(f)
        
        with open(self.index_dir / "tfidf_matrix.pkl", "rb") as f:
            self.tfidf_matrix = pickle.load(f)
        
        with open(self.index_dir / "texts.pkl", "rb") as f:
            self.texts = pickle.load(f)
        
        with open(self.index_dir / "metadata.pkl", "rb") as f:
            self.metadata = pickle.load(f)
    
    def retrieve(self, query, k=3):
        """Retrieve top-k most similar documents"""
        # Vectorize query
        query_vec = self.vectorizer.transform([query])
        
        # Compute similarities
        similarities = cosine_similarity(query_vec, self.tfidf_matrix)[0]
        
        # Get top-k indices
        top_k_idx = np.argsort(similarities)[-k:][::-1]
        
        # Return results
        results = []
        for idx in top_k_idx:
            results.append({
                "text": self.texts[idx],
                "metadata": self.metadata[idx],
                "score": float(similarities[idx])
            })
        
        return results
