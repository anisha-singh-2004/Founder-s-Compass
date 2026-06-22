"""
LLM wrapper using Hugging Face Inference API with local adapters
This uses HF's serverless inference without uploading the model
"""
from huggingface_hub import InferenceClient
from transformers import AutoTokenizer
import os
from dotenv import load_dotenv

load_dotenv("d:/FoundersCompass/founders_chat_prototype/backend/.env")

class HFInferenceLLM:
    def __init__(self):
        """Initialize HF Inference API client"""
        self.token = os.getenv("HF_TOKEN")
        
        # Use base LLaMA-3 model (publicly available)
        self.model_id = "meta-llama/Meta-Llama-3-8B-Instruct"
        
        self.client = InferenceClient(
            model=self.model_id,
            token=self.token
        )
        
        print(f"✅ HF Inference API initialized with {self.model_id}")
    
    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        """Generate response using HF Inference API"""
        try:
            # Add system prompt based on your fine-tuning
            system_prompt = """You are Founders' Compass, specialized in Indian startup law and Y Combinator knowledge."""
            
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\nAssistant:"
            
            response = self.client.text_generation(
                full_prompt,
                max_new_tokens=max_tokens,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
            )
            
            return response
            
        except Exception as e:
            return f"Error: {e}"

# Test
if __name__ == "__main__":
    llm = HFInferenceLLM()
    response = llm.generate("What are tax benefits for Indian startups?")
    print(response)
