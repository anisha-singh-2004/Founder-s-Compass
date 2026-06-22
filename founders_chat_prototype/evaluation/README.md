# RAG Evaluation System

This directory contains scripts for evaluating the RAG (Retrieval Augmented Generation) pipeline using industry-standard metrics from the **Ragas** framework.

## Overview

The evaluation system measures four key metrics:

| Metric | Description | Needs Ground Truth? |
|--------|-------------|---------------------|
| **Faithfulness** | Checks if the LLM answer is derived only from retrieved context (no hallucinations) | ❌ No |
| **Answer Relevancy** | Measures if the answer directly addresses the user's question | ❌ No |
| **Context Precision** | Evaluates if FAISS retrieves relevant chunks in top-k results | ✅ Yes |
| **Context Recall** | Checks if all necessary information was retrieved | ✅ Yes |

## Files

- `generate_testset.py` - Generates synthetic Q&A pairs from PDF chunks
- `run_evaluation.py` - Evaluates RAG pipeline and outputs metrics
- `test_dataset.csv` - Generated test questions (created by generate_testset.py)
- `evaluation_results.json` - Evaluation scores (created by run_evaluation.py)

## Usage

### Step 1: Generate Test Dataset

First, create synthetic test questions from your PDF chunks:

```bash
python evaluation/generate_testset.py
```

This will:
- Load `data/final/pdf_chunks.jsonl`
- Use Groq LLM to generate 50 questions with ground truth answers
- Create different question types (simple, reasoning, multi-context)
- Save to `evaluation/test_dataset.csv`

**Time:** ~5-10 minutes (depends on Groq API speed)

### Step 2: Run Evaluation

Evaluate your RAG pipeline against the test set:

```bash
python evaluation/run_evaluation.py
```

This will:
- Load the test dataset
- Initialize FAISS vector store and Groq LLM
- Generate answers for each question using your RAG pipeline
- Calculate Ragas metrics
- Display results in terminal and save to `evaluation_results.json`

**Time:** ~10-15 minutes for 20 samples

## Interpreting Results

Scores range from 0.0 to 1.0 (higher is better):

- **0.8 - 1.0**: ✅ Excellent
- **0.6 - 0.8**: ⚠️  Good, but room for improvement
- **< 0.6**: ❌ Needs significant improvement

### What to do if scores are low:

| Low Metric | Possible Causes | Solutions |
|------------|----------------|-----------|
| Faithfulness | LLM hallucinating | Use stricter prompts, lower temperature |
| Answer Relevancy | LLM rambling | Improve prompt engineering, use more focused context |
| Context Precision | FAISS retrieving irrelevant chunks | Try different embedding models, adjust chunk size |
| Context Recall | Missing important information | Increase `k` in retrieval, improve chunking strategy |

## Configuration

Edit the scripts to customize:

- **Number of test questions**: Change `num_questions` in `generate_testset.py`
- **Number of samples to evaluate**: Change `max_samples` in `run_evaluation.py`
- **Retrieval top-k**: Modify `search_kwargs={"k": 3}` in `run_evaluation.py`
- **Question distribution**: Adjust `distributions` in `generate_testset.py`

## Requirements

All dependencies are already installed in your virtual environment:
- `ragas`
- `datasets`
- `langchain-groq`
- `langchain-huggingface`
- `faiss-cpu`
- `sentence-transformers`
