import requests
import logging
import time
from typing import List
from langchain_core.embeddings import Embeddings

logger = logging.getLogger(__name__)

class CustomHFEmbeddings(Embeddings):
    def __init__(self, api_key, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.api_url = f"https://api-inference.huggingface.co/models/{model_name}"
        self.headers = {"Authorization": f"Bearer {api_key}"}

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents using HF Inference API"""
        embeddings = []
        batch_size = 32
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            try:
                response = requests.post(
                    self.api_url, 
                    headers=self.headers, 
                    json={"inputs": batch, "options": {"wait_for_model": True}}
                )
                
                if response.status_code != 200:
                    logger.error(f"API Error: {response.status_code} - {response.text}")
                    # Handle model loading
                    if "estimated_time" in response.text:
                        wait_time = response.json().get("estimated_time", 10)
                        logger.info(f"Model loading, waiting {wait_time}s...")
                        time.sleep(wait_time)
                        # Retry
                        response = requests.post(
                            self.api_url, 
                            headers=self.headers, 
                            json={"inputs": batch, "options": {"wait_for_model": True}}
                        )
                
                result = response.json()
                
                # Validation
                if isinstance(result, list):
                    if not result:
                        logger.warning("Empty result from API")
                        embeddings.extend([[] for _ in batch]) # Pad with empty? Or skip?
                    elif isinstance(result[0], list):
                        embeddings.extend(result)
                    else:
                        # Maybe it returned a single embedding for a batch of 1?
                        # Or it's a list of floats (single embedding) but we sent a list?
                        # API usually returns list of lists for list input.
                        logger.warning(f"Unexpected list format: {result[:5]}...")
                        # If it's just one embedding (list of floats), wrap it
                        if isinstance(result[0], float):
                             embeddings.append(result)
                        else:
                             embeddings.extend([[] for _ in batch])
                elif isinstance(result, dict) and "error" in result:
                    logger.error(f"API returned error: {result['error']}")
                    embeddings.extend([[] for _ in batch])
                else:
                    logger.error(f"Unexpected response format: {type(result)}")
                    embeddings.extend([[] for _ in batch])
                    
            except Exception as e:
                logger.error(f"Request failed: {e}")
                embeddings.extend([[] for _ in batch])
                
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        """Embed a single query"""
        try:
            response = requests.post(
                self.api_url, 
                headers=self.headers, 
                json={"inputs": text, "options": {"wait_for_model": True}}
            )
            result = response.json()
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "error" in result:
                logger.error(f"Query error: {result['error']}")
                return []
            return []
        except Exception as e:
            logger.error(f"Query embedding failed: {e}")
            return []
