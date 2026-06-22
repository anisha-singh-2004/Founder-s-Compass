"""
Synthetic Test Set Generator for RAG Evaluation
Generates question/answer pairs from PDF chunks using Ragas
"""
import os
import sys
import json
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_core.documents import Document
from langchain_groq import ChatGroq
from ragas.testset.generator import TestsetGenerator
from ragas.testset.evolutions import simple, reasoning, multi_context
from utils.config import get_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data" / "final"
CHUNKS_FILE = DATA_DIR / "pdf_chunks.jsonl"
OUTPUT_FILE = Path(__file__).parent / "test_dataset.csv"

def load_documents():
    """Load PDF chunks as LangChain Documents"""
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

def generate_testset(num_questions=50):
    """Generate synthetic test set using Ragas"""
    config = get_config()
    
    # Load documents
    documents = load_documents()
    if not documents:
        logger.error("No documents loaded. Exiting.")
        return
    
    # Initialize LLM for generation
    logger.info("Initializing Groq LLM for test generation...")
    generator_llm = ChatGroq(
        model=config["groq_model"],
        api_key=config["groq_api_key"],
        temperature=0.7
    )
    
    critic_llm = ChatGroq(
        model=config["groq_model"],
        api_key=config["groq_api_key"],
        temperature=0.3
    )
    
    # Initialize embeddings (FastEmbed)
    from langchain_community.embeddings import FastEmbedEmbeddings
    embeddings = FastEmbedEmbeddings()
    
    # Create test set generator
    logger.info("Creating TestsetGenerator...")
    generator = TestsetGenerator.from_langchain(
        generator_llm=generator_llm,
        critic_llm=critic_llm,
        embeddings=embeddings
    )
    
    # Generate test set with different question types
    logger.info(f"Generating {num_questions} test questions...")
    logger.info("This may take several minutes...")
    
    testset = generator.generate_with_langchain_docs(
        documents=documents,
        test_size=num_questions,
        distributions={
            simple: 0.4,           # 40% simple factual questions
            reasoning: 0.4,        # 40% reasoning questions
            multi_context: 0.2     # 20% multi-context questions
        }
    )
    
    # Save to CSV
    logger.info(f"Saving test set to {OUTPUT_FILE}...")
    df = testset.to_pandas()
    df.to_csv(OUTPUT_FILE, index=False)
    
    logger.info(f"✅ Test set generated successfully!")
    logger.info(f"   Total questions: {len(df)}")
    logger.info(f"   Columns: {list(df.columns)}")
    logger.info(f"   Saved to: {OUTPUT_FILE}")
    
    # Show sample
    print("\n" + "="*80)
    print("SAMPLE QUESTIONS:")
    print("="*80)
    for idx, row in df.head(3).iterrows():
        print(f"\nQ{idx+1}: {row['question']}")
        print(f"Ground Truth: {row['ground_truth'][:200]}...")
        print(f"Evolution Type: {row['evolution_type']}")
    print("="*80)

if __name__ == "__main__":
    generate_testset(num_questions=5)
