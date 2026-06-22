import os
from dotenv import load_dotenv

# Load environment variables from backend/.env
# Assuming this is run from the root or we find the .env relative to this file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, "backend", ".env")
load_dotenv(ENV_PATH)

class Config:
    MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama") # ollama or groq
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "founders-compass:latest")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")

def get_config():
    return {
        "model_provider": Config.MODEL_PROVIDER,
        "ollama_base_url": Config.OLLAMA_BASE_URL,
        "ollama_model": Config.OLLAMA_MODEL,
        "groq_api_key": Config.GROQ_API_KEY,
        "groq_model": Config.GROQ_MODEL
    }
