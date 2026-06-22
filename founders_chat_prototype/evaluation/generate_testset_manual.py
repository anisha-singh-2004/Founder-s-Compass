"""
Manual Test Set Generator
Generates Q&A pairs using LLM directly (bypassing Ragas generator dependencies)
"""
import os
import sys
import json
import logging
import random
import pandas as pd
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_groq import ChatGroq
from langchain_core.documents import Document
from dotenv import load_dotenv

# Load env vars
load_dotenv(Path(__file__).parent.parent / "backend" / ".env")

def get_config():
    return {
        "groq_api_key": os.getenv("GROQ_API_KEY"),
        "groq_model": os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    }

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data" / "final"
CHUNKS_FILE = DATA_DIR / "pdf_chunks.jsonl"
OUTPUT_FILE = Path(__file__).parent / "test_dataset.csv"

def load_chunks():
    """Load PDF chunks"""
    if not CHUNKS_FILE.exists():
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
    
    logger.info(f"Loaded {len(documents)} documents")
    return documents

def generate_qa_pair(doc, llm):
    """Generate a Q&A pair for a document"""
    prompt = f"""You are an expert at creating evaluation datasets.
    
Context:
{doc.page_content}

Task:
1. Create a clear, specific question that can be answered using ONLY the context above.
2. Provide the correct answer based ONLY on the context.

Format your response exactly like this:
QUESTION: [Your question here]
ANSWER: [Your answer here]
"""
    try:
        response = llm.invoke(prompt).content
        
        # Parse response
        question = ""
        answer = ""
        
        lines = response.strip().split("\n")
        for line in lines:
            if line.startswith("QUESTION:"):
                question = line.replace("QUESTION:", "").strip()
            elif line.startswith("ANSWER:"):
                answer = line.replace("ANSWER:", "").strip()
        
        if question and answer:
            return {
                "question": question,
                "ground_truth": answer,
                "evolution_type": "simple",
                "metadata": json.dumps(doc.metadata)
            }
    except Exception as e:
        logger.error(f"Generation failed: {e}")
    
    return None

def main(num_questions=5):
    config = get_config()
    
    # Load docs
    documents = load_chunks()
    if not documents:
        return

    # Initialize LLM
    logger.info("Initializing Groq LLM...")
    llm = ChatGroq(
        model=config["groq_model"],
        api_key=config["groq_api_key"],
        temperature=0.7
    )
    
    # Select random docs
    selected_docs = random.sample(documents, min(num_questions, len(documents)))
    
    dataset = []
    logger.info(f"Generating {len(selected_docs)} Q&A pairs...")
    
    for i, doc in enumerate(selected_docs):
        logger.info(f"Processing {i+1}/{len(selected_docs)}...")
        qa = generate_qa_pair(doc, llm)
        if qa:
            dataset.append(qa)
            
    # Save
    df = pd.DataFrame(dataset)
    df.to_csv(OUTPUT_FILE, index=False)
    logger.info(f"✅ Saved {len(df)} pairs to {OUTPUT_FILE}")
    print(df.head())

if __name__ == "__main__":
    main(num_questions=5)
