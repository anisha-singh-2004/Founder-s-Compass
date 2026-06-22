"""
RAG Evaluation Script
Evaluates the RAG pipeline using Ragas metrics
"""
import os
import sys
import json
import logging
from pathlib import Path
import pandas as pd

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from utils.config import get_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
TEST_DATASET = Path(__file__).parent / "test_dataset.csv"
RESULTS_FILE = Path(__file__).parent / "evaluation_results.json"
VECTOR_DB_DIR = Path(__file__).parent.parent / "backend" / "faiss_index"

def load_test_dataset():
    """Load the synthetic test dataset"""
    if not TEST_DATASET.exists():
        logger.error(f"Test dataset not found at {TEST_DATASET}")
        logger.error("Please run generate_testset.py first!")
        return None
    
    df = pd.read_csv(TEST_DATASET)
    logger.info(f"Loaded {len(df)} test questions")
    return df

from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS

def setup_rag_pipeline():
    """Initialize the RAG pipeline (same as production)"""
    config = get_config()
    
    # Load vector store
    base_dir = Path(__file__).parent.parent / "backend"
    vector_db_dir = base_dir / "faiss_index_fast"
    
    if not vector_db_dir.exists():
        logger.error(f"Index not found at {vector_db_dir}")
        return None, None
    
    logger.info("Loading FastEmbed Retriever...")
    embeddings = FastEmbedEmbeddings()
    vector_store = FAISS.load_local(
        str(vector_db_dir),
        embeddings,
        allow_dangerous_deserialization=True
    )
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    
    # Initialize LLM
    logger.info("Initializing Groq LLM...")
    llm = ChatGroq(
        model=config["groq_model"],
        api_key=config["groq_api_key"],
        temperature=0.3
    )
    
    return retriever, llm

def generate_answers(test_df, retriever, llm, max_samples=None):
    """Generate answers using the RAG pipeline"""
    if max_samples:
        test_df = test_df.head(max_samples)
    
    questions = []
    answers = []
    contexts = []
    ground_truths = []
    
    logger.info(f"Generating answers for {len(test_df)} questions...")
    
    for idx, row in test_df.iterrows():
        question = row['question']
        ground_truth = row['ground_truth']
        
        # Retrieve context
        docs = retriever.get_relevant_documents(question)
        context_list = [doc.page_content for doc in docs]
        
        # Generate answer
        context_str = "\n\n".join(context_list)
        prompt = f"""You are a helpful AI assistant for founders and entrepreneurs.

Context from knowledge base:
{context_str}

Question: {question}

Provide a clear, accurate answer based ONLY on the context above. If the context doesn't contain enough information, say so.

Answer:"""
        
        response = llm.invoke(prompt)
        answer = response.content
        
        # Store results
        questions.append(question)
        answers.append(answer)
        contexts.append(context_list)
        ground_truths.append(ground_truth)
        
        if (idx + 1) % 10 == 0:
            logger.info(f"Processed {idx + 1}/{len(test_df)} questions...")
    
    return {
        "question": questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truth": ground_truths
    }

def run_evaluation(data_dict):
    """Run Ragas evaluation"""
    logger.info("Creating evaluation dataset...")
    dataset = Dataset.from_dict(data_dict)
    
    # Initialize embeddings for metrics
    from langchain_community.embeddings import FastEmbedEmbeddings
    embeddings = FastEmbedEmbeddings()
    
    logger.info("Running Ragas evaluation...")
    logger.info("Metrics: Faithfulness, Answer Relevancy, Context Precision, Context Recall")
    
    results = evaluate(
        dataset=dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ],
        embeddings=embeddings # Pass FastEmbed embeddings
    )
    
    return results

def save_results(results, data_dict):
    """Save evaluation results"""
    # Convert to dict
    results_dict = {
        "overall_scores": {
            "faithfulness": float(results["faithfulness"]),
            "answer_relevancy": float(results["answer_relevancy"]),
            "context_precision": float(results["context_precision"]),
            "context_recall": float(results["context_recall"]),
        },
        "num_samples": len(data_dict["question"])
    }
    
    # Save JSON
    with open(RESULTS_FILE, "w") as f:
        json.dump(results_dict, f, indent=2)
    
    logger.info(f"Results saved to {RESULTS_FILE}")
    
    # Print results
    print("\n" + "="*80)
    print("RAG EVALUATION RESULTS")
    print("="*80)
    print(f"Number of test samples: {results_dict['num_samples']}")
    print("\nMetric Scores (0.0 - 1.0):")
    print("-" * 80)
    for metric, score in results_dict["overall_scores"].items():
        bar_length = int(score * 50)
        bar = "█" * bar_length + "░" * (50 - bar_length)
        print(f"{metric:20s}: {score:.3f} {bar}")
    print("="*80)
    
    # Interpretation
    print("\nINTERPRETATION:")
    print("-" * 80)
    print(f"✓ Faithfulness ({results_dict['overall_scores']['faithfulness']:.3f}): "
          f"{'✅ Excellent' if results_dict['overall_scores']['faithfulness'] > 0.8 else '⚠️  Needs improvement'} "
          f"- Measures if answers are grounded in retrieved context")
    print(f"✓ Answer Relevancy ({results_dict['overall_scores']['answer_relevancy']:.3f}): "
          f"{'✅ Excellent' if results_dict['overall_scores']['answer_relevancy'] > 0.8 else '⚠️  Needs improvement'} "
          f"- Measures if answers directly address the question")
    print(f"✓ Context Precision ({results_dict['overall_scores']['context_precision']:.3f}): "
          f"{'✅ Excellent' if results_dict['overall_scores']['context_precision'] > 0.8 else '⚠️  Needs improvement'} "
          f"- Measures if top-k retrieved chunks are relevant")
    print(f"✓ Context Recall ({results_dict['overall_scores']['context_recall']:.3f}): "
          f"{'✅ Excellent' if results_dict['overall_scores']['context_recall'] > 0.8 else '⚠️  Needs improvement'} "
          f"- Measures if all necessary information was retrieved")
    print("="*80)

def main(max_samples=None):
    """Main evaluation pipeline"""
    # Load test dataset
    test_df = load_test_dataset()
    if test_df is None:
        return
    
    # Setup RAG
    retriever, llm = setup_rag_pipeline()
    if retriever is None or llm is None:
        return
    
    # Generate answers
    data_dict = generate_answers(test_df, retriever, llm, max_samples)
    
    # Run evaluation
    results = run_evaluation(data_dict)
    
    # Save and display results
    save_results(results, data_dict)

if __name__ == "__main__":
    # Run on subset for quick testing (remove max_samples for full eval)
    main(max_samples=20)  # Start with 20 samples for speed
