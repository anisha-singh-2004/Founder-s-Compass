"""
Manual RAG Evaluation Script
Evaluates RAG pipeline using LLM-as-a-Judge (bypassing Ragas library)
"""
import os
import sys
import json
import logging
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_groq import ChatGroq
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS

# Load env vars
load_dotenv(Path(__file__).parent.parent / "backend" / ".env")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
TEST_DATASET = Path(__file__).parent / "test_dataset.csv"
RESULTS_FILE = Path(__file__).parent / "evaluation_results_manual.json"
VECTOR_DB_DIR = Path(__file__).parent.parent / "backend" / "faiss_index_fast"

def get_config():
    return {
        "groq_api_key": os.getenv("GROQ_API_KEY"),
        "groq_model": os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    }

def setup_rag_pipeline():
    config = get_config()
    
    if not VECTOR_DB_DIR.exists():
        logger.error(f"Index not found at {VECTOR_DB_DIR}")
        return None, None
    
    logger.info("Loading FastEmbed Retriever...")
    embeddings = FastEmbedEmbeddings()
    vector_store = FAISS.load_local(
        str(VECTOR_DB_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    
    logger.info("Initializing Groq LLM...")
    llm = ChatGroq(
        model=config["groq_model"],
        api_key=config["groq_api_key"],
        temperature=0.0 # Low temp for evaluation
    )
    
    return retriever, llm

def evaluate_faithfulness(question, answer, context, llm):
    """Check if answer is supported by context"""
    prompt = f"""You are an impartial judge.
    
Context:
{context}

Answer:
{answer}

Task:
Does the Answer contain ONLY information found in the Context? 
If the answer contains information NOT in the context (hallucination), output 0.
If the answer is fully supported by the context, output 1.

Output ONLY the number 0 or 1.
"""
    try:
        score = llm.invoke(prompt).content.strip()
        return 1 if "1" in score else 0
    except:
        return 0

def evaluate_relevancy(question, answer, llm):
    """Check if answer addresses the question"""
    prompt = f"""You are an impartial judge.
    
Question:
{question}

Answer:
{answer}

Task:
Does the Answer directly address the Question?
Output 1 if yes, 0 if no.

Output ONLY the number 0 or 1.
"""
    try:
        score = llm.invoke(prompt).content.strip()
        return 1 if "1" in score else 0
    except:
        return 0

def evaluate_context_recall(question, ground_truth, context, llm):
    """Check if context contains the answer info (Was previously named precision)"""
    prompt = f"""You are an impartial judge.
    
Question: {question}
Ground Truth Answer: {ground_truth}

Retrieved Context:
{context}

Task:
Does the Retrieved Context contain the information needed to answer the question (as shown in Ground Truth)?
Output 1 if yes, 0 if no.

Output ONLY the number 0 or 1.
"""
    try:
        score = llm.invoke(prompt).content.strip()
        return 1 if "1" in score else 0
    except:
        return 0

def evaluate_context_precision(question, context_chunks, llm):
    """Check what proportion of chunks are relevant"""
    if not context_chunks:
        return 0
        
    relevant_count = 0
    for chunk in context_chunks:
        prompt = f"""You are an impartial judge.
        
Question: {question}
Context Chunk: {chunk}

Task:
Is this chunk relevant to answering the question?
Output 1 if yes, 0 if no.
"""
        try:
            score = llm.invoke(prompt).content.strip()
            if "1" in score:
                relevant_count += 1
        except:
            pass
            
    return relevant_count / len(context_chunks)

def evaluate_answer_correctness(question, answer, ground_truth, llm):
    """Check if answer matches ground truth"""
    prompt = f"""You are an impartial judge.
    
Question: {question}
Ground Truth: {ground_truth}
Generated Answer: {answer}

Task:
Is the Generated Answer semantically consistent with the Ground Truth?
Output 1 if yes, 0 if no.
"""
    try:
        score = llm.invoke(prompt).content.strip()
        return 1 if "1" in score else 0
    except:
        return 0

def main():
    # Load dataset
    if not TEST_DATASET.exists():
        logger.error("Test dataset not found")
        return
    
    df = pd.read_csv(TEST_DATASET)
    logger.info(f"Loaded {len(df)} test questions")
    
    # Setup RAG
    retriever, llm = setup_rag_pipeline()
    if not retriever:
        return
        
    results = []
    
    logger.info("Running evaluation...")
    for idx, row in df.iterrows():
        question = row['question']
        ground_truth = row['ground_truth']
        
        # 1. Retrieve
        docs = retriever.invoke(question)
        context_chunks = [d.page_content for d in docs]
        context_text = "\n\n".join(context_chunks)
        
        # 2. Generate Answer (Using strict prompt logic manually here to match production)
        prompt = f"""You are a strict Legal Assistant for Indian Startups. 
Answer the user's question strictly based ONLY on the provided Context below. 
If the answer is not present in the Context, say "I do not have enough information in my legal database."
Do not use your own outside knowledge.

Context:
{context_text}

Question: {question}

Answer:"""
        answer = llm.invoke(prompt).content
        
        # 3. Evaluate
        faithfulness = evaluate_faithfulness(question, answer, context_text, llm)
        relevancy = evaluate_relevancy(question, answer, llm)
        context_recall = evaluate_context_recall(question, ground_truth, context_text, llm)
        context_precision = evaluate_context_precision(question, context_chunks, llm)
        answer_correctness = evaluate_answer_correctness(question, answer, ground_truth, llm)
        
        results.append({
            "question": question,
            "faithfulness": faithfulness,
            "relevancy": relevancy,
            "context_recall": context_recall,
            "context_precision": context_precision,
            "answer_correctness": answer_correctness
        })
        
        if (idx+1) % 5 == 0:
            logger.info(f"Processed {idx+1}/{len(df)}")

    # Calculate metrics
    results_df = pd.DataFrame(results)
    metrics = {
        "faithfulness": results_df["faithfulness"].mean(),
        "answer_relevancy": results_df["relevancy"].mean(),
        "context_recall": results_df["context_recall"].mean(),
        "context_precision": results_df["context_precision"].mean(),
        "answer_correctness": results_df["answer_correctness"].mean()
    }
    
    # Save
    with open(RESULTS_FILE, "w") as f:
        json.dump(metrics, f, indent=2)
        
    print("\n" + "="*80)
    print("MANUAL EVALUATION RESULTS (LLM-as-a-Judge)")
    print("="*80)
    for k, v in metrics.items():
        print(f"{k:20s}: {v:.2f}")
    print("="*80)

if __name__ == "__main__":
    main()
