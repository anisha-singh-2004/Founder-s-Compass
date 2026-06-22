# Advanced Evaluation Metrics Guide

## 📊 Metrics Overview

| Metric | What it Measures | Why Use It for Legal Bot? | Range |
|--------|------------------|---------------------------|-------|
| **Perplexity** | Fluency: How "surprised" is the model by legal text? | Proves your model learned the "Legal Jargon" and style of Indian laws | Lower is better (1-100+) |
| **ROUGE** | Recall: How much of the "Gold Answer" is present in output? | Essential for Summarization (e.g., "Summarize Section 45") | 0-1 (higher is better) |
| **BLEU** | Precision: How many words/phrases overlap exactly? | Useful for Drafting where specific legal phrasing must be exact | 0-1 (higher is better) |
| **BERTScore** | Meaning: Semantic similarity (better than word overlap) | Ensures model captured intent of law, even with different words | 0-1 (higher is better) |

## 🚀 Quick Start

### 1. Basic Usage
```python
from advanced_metrics import AdvancedMetrics

metrics = AdvancedMetrics()

# Your model's outputs
generated = [
    "Startups can claim tax benefits under Section 80-IAC.",
    "Companies must file annual returns per Companies Act 2013."
]

# Gold standard answers
references = [
    "Under Section 80-IAC, eligible startups can claim 100% tax exemption.",
    "All companies must file annual returns as per the Companies Act 2013."
]

# Calculate metrics
rouge_scores = metrics.calculate_rouge(generated, references)
bleu_score = metrics.calculate_bleu(generated, references)
bert_scores = metrics.calculate_bertscore(generated, references)
```

### 2. Full Evaluation
```python
# Evaluate on test dataset
metrics.evaluate_model(
    test_file="test_dataset.jsonl",
    model_path="d:/FoundersCompass/models/lora_adapters",  # For perplexity
    output_file="metrics_results.json"
)
```

## 📋 Test Dataset Format

Create `test_dataset.jsonl`:
```jsonl
{"question": "What are tax benefits for startups?", "answer": "Under Section 80-IAC...", "generated": "Startups can claim..."}
{"question": "What is Companies Act 2013?", "answer": "The Companies Act 2013...", "generated": "Companies Act 2013..."}
```

## 📈 Interpreting Results

### Perplexity
- **< 20**: Excellent (model is very fluent in legal language)
- **20-50**: Good (understands legal text well)
- **50-100**: Fair (some confusion with legal jargon)
- **> 100**: Poor (struggles with legal language)

### ROUGE (Recall-Oriented)
- **ROUGE-1**: Unigram overlap (individual words)
- **ROUGE-2**: Bigram overlap (2-word phrases)
- **ROUGE-L**: Longest common subsequence

**Targets:**
- ROUGE-L > 0.5: Good summarization
- ROUGE-L > 0.7: Excellent summarization

### BLEU (Precision-Oriented)
- **> 0.5**: Good for legal drafting
- **> 0.7**: Excellent (very precise phrasing)

### BERTScore (Semantic)
- **F1 > 0.8**: Good semantic understanding
- **F1 > 0.9**: Excellent (captures legal intent perfectly)

## 🎯 Use Cases

### 1. Summarization Task
**Best Metrics:** ROUGE, BERTScore
```python
# Test: "Summarize Section 45 of Companies Act"
# High ROUGE = Captured all key points
# High BERTScore = Captured the meaning
```

### 2. Legal Drafting
**Best Metrics:** BLEU, Perplexity
```python
# Test: "Draft a board resolution for..."
# High BLEU = Exact legal phrasing
# Low Perplexity = Fluent legal language
```

### 3. Q&A
**Best Metrics:** BERTScore, ROUGE
```python
# Test: "What are director liabilities?"
# High BERTScore = Correct meaning
# High ROUGE = Complete answer
```

## 🔧 Advanced Usage

### Compare Models
```python
# Evaluate base model
base_metrics = AdvancedMetrics("llama3")
base_results = base_metrics.evaluate_model("test.jsonl")

# Evaluate fine-tuned model
ft_metrics = AdvancedMetrics("founders-compass-finetuned")
ft_results = ft_metrics.evaluate_model("test.jsonl")

# Compare
print(f"BLEU Improvement: {ft_results['bleu'] - base_results['bleu']:.3f}")
```

### Track Progress Over Time
```python
import pandas as pd

# After each training epoch
results = []
for epoch in [1, 2, 3]:
    metrics = evaluate_model(f"checkpoint_epoch_{epoch}")
    results.append(metrics)

df = pd.DataFrame(results)
df.plot(y=['rouge', 'bleu', 'bertscore'])
```

## 📊 Expected Scores for Legal Bot

Based on legal NLP benchmarks:

| Metric | Base LLaMA-3 | After Fine-Tuning | Target |
|--------|--------------|-------------------|--------|
| Perplexity | 40-60 | 15-25 | < 20 |
| ROUGE-L | 0.3-0.4 | 0.5-0.7 | > 0.6 |
| BLEU | 0.2-0.3 | 0.4-0.6 | > 0.5 |
| BERTScore F1 | 0.75-0.80 | 0.85-0.92 | > 0.85 |

## 🛠️ Troubleshooting

### "Model download is slow"
BERTScore downloads a 1.4GB model first time. Be patient or use:
```python
# Use smaller model
bert_score(..., model_type="microsoft/deberta-base-mnli")
```

### "CUDA out of memory"
```python
# Use CPU for BERTScore
bert_score(..., device="cpu")
```

### "NLTK data not found"
```python
import nltk
nltk.download('punkt')
nltk.download('wordnet')
```

## 📚 References

- ROUGE: https://aclanthology.org/W04-1013/
- BLEU: https://aclanthology.org/P02-1040/
- BERTScore: https://arxiv.org/abs/1904.09675
- Perplexity: https://huggingface.co/docs/transformers/perplexity
