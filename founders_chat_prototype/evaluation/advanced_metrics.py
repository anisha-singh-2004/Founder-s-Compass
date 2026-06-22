"""
Advanced NLP Evaluation Metrics for Legal Bot
Calculates: Perplexity, ROUGE, BLEU, BERTScore
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from rouge_score import rouge_scorer
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from bert_score import score as bert_score
import numpy as np
from typing import List, Dict
import json
from pathlib import Path

class AdvancedMetrics:
    def __init__(self, model_name: str = "founders-compass-finetuned"):
        """
        Initialize metrics calculator
        
        Args:
            model_name: Ollama model name or HuggingFace model path
        """
        self.model_name = model_name
        self.rouge_scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
        self.smoothing = SmoothingFunction().method1
        
    def calculate_perplexity(
        self,
        model_path: str,
        test_texts: List[str]
    ) -> float:
        """
        Calculate perplexity on legal text
        Lower perplexity = model is more confident/fluent
        
        Args:
            model_path: Path to HuggingFace model
            test_texts: List of legal text samples
        """
        print("📊 Calculating Perplexity...")
        
        try:
            tokenizer = AutoTokenizer.from_pretrained(model_path)
            model = AutoModelForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float16,
                device_map="auto"
            )
            model.eval()
            
            total_loss = 0
            total_tokens = 0
            
            with torch.no_grad():
                for text in test_texts:
                    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
                    inputs = {k: v.to(model.device) for k, v in inputs.items()}
                    
                    outputs = model(**inputs, labels=inputs["input_ids"])
                    total_loss += outputs.loss.item() * inputs["input_ids"].size(1)
                    total_tokens += inputs["input_ids"].size(1)
            
            avg_loss = total_loss / total_tokens
            perplexity = np.exp(avg_loss)
            
            print(f"  ✅ Perplexity: {perplexity:.2f}")
            return perplexity
            
        except Exception as e:
            print(f"  ❌ Error calculating perplexity: {e}")
            return None
    
    def calculate_rouge(
        self,
        generated: List[str],
        references: List[str]
    ) -> Dict[str, float]:
        """
        Calculate ROUGE scores (Recall-Oriented)
        Measures how much of the reference is captured
        
        Args:
            generated: Model-generated answers
            references: Gold standard answers
        """
        print("📊 Calculating ROUGE...")
        
        rouge_scores = {
            'rouge1': [],
            'rouge2': [],
            'rougeL': []
        }
        
        for gen, ref in zip(generated, references):
            scores = self.rouge_scorer.score(ref, gen)
            rouge_scores['rouge1'].append(scores['rouge1'].fmeasure)
            rouge_scores['rouge2'].append(scores['rouge2'].fmeasure)
            rouge_scores['rougeL'].append(scores['rougeL'].fmeasure)
        
        avg_scores = {
            'rouge1': np.mean(rouge_scores['rouge1']),
            'rouge2': np.mean(rouge_scores['rouge2']),
            'rougeL': np.mean(rouge_scores['rougeL'])
        }
        
        print(f"  ✅ ROUGE-1: {avg_scores['rouge1']:.3f}")
        print(f"  ✅ ROUGE-2: {avg_scores['rouge2']:.3f}")
        print(f"  ✅ ROUGE-L: {avg_scores['rougeL']:.3f}")
        
        return avg_scores
    
    def calculate_bleu(
        self,
        generated: List[str],
        references: List[str]
    ) -> float:
        """
        Calculate BLEU score (Precision-Oriented)
        Measures exact phrase overlap
        
        Args:
            generated: Model-generated answers
            references: Gold standard answers
        """
        print("📊 Calculating BLEU...")
        
        bleu_scores = []
        
        for gen, ref in zip(generated, references):
            # Tokenize
            gen_tokens = gen.split()
            ref_tokens = [ref.split()]  # BLEU expects list of references
            
            # Calculate BLEU
            score = sentence_bleu(ref_tokens, gen_tokens, smoothing_function=self.smoothing)
            bleu_scores.append(score)
        
        avg_bleu = np.mean(bleu_scores)
        print(f"  ✅ BLEU: {avg_bleu:.3f}")
        
        return avg_bleu
    
    def calculate_bertscore(
        self,
        generated: List[str],
        references: List[str]
    ) -> Dict[str, float]:
        """
        Calculate BERTScore (Semantic Similarity)
        Captures meaning even with different words
        
        Args:
            generated: Model-generated answers
            references: Gold standard answers
        """
        print("📊 Calculating BERTScore...")
        
        try:
            P, R, F1 = bert_score(
                generated,
                references,
                lang="en",
                verbose=False,
                device="cuda" if torch.cuda.is_available() else "cpu"
            )
            
            scores = {
                'precision': P.mean().item(),
                'recall': R.mean().item(),
                'f1': F1.mean().item()
            }
            
            print(f"  ✅ BERTScore F1: {scores['f1']:.3f}")
            print(f"  ✅ BERTScore Precision: {scores['precision']:.3f}")
            print(f"  ✅ BERTScore Recall: {scores['recall']:.3f}")
            
            return scores
            
        except Exception as e:
            print(f"  ❌ Error calculating BERTScore: {e}")
            return None
    
    def evaluate_model(
        self,
        test_file: str,
        model_path: str = None,
        output_file: str = "advanced_metrics.json"
    ):
        """
        Run all metrics on a test dataset
        
        Args:
            test_file: Path to test dataset (JSONL with 'question', 'answer', 'generated')
            model_path: Path to model for perplexity (optional)
            output_file: Where to save results
        """
        print("="*60)
        print("🎯 Advanced Metrics Evaluation")
        print("="*60)
        
        # Load test data
        test_data = []
        with open(test_file, 'r') as f:
            for line in f:
                test_data.append(json.loads(line))
        
        generated = [d['generated'] for d in test_data]
        references = [d['answer'] for d in test_data]
        
        # Calculate metrics
        results = {}
        
        # ROUGE
        results['rouge'] = self.calculate_rouge(generated, references)
        
        # BLEU
        results['bleu'] = self.calculate_bleu(generated, references)
        
        # BERTScore
        results['bertscore'] = self.calculate_bertscore(generated, references)
        
        # Perplexity (if model path provided)
        if model_path:
            legal_texts = [d['answer'] for d in test_data]
            results['perplexity'] = self.calculate_perplexity(model_path, legal_texts)
        
        # Save results
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Results saved to {output_file}")
        
        # Print summary
        print("\n" + "="*60)
        print("📊 SUMMARY")
        print("="*60)
        print(f"Perplexity: {results.get('perplexity', 'N/A')}")
        print(f"ROUGE-L: {results['rouge']['rougeL']:.3f}")
        print(f"BLEU: {results['bleu']:.3f}")
        print(f"BERTScore F1: {results['bertscore']['f1']:.3f}")
        
        return results

if __name__ == "__main__":
    # Example usage
    metrics = AdvancedMetrics()
    
    # Example data
    generated = [
        "Startups in India can claim tax benefits under Section 80-IAC of the Income Tax Act.",
        "The Companies Act 2013 requires annual filings for all registered companies."
    ]
    
    references = [
        "Under Section 80-IAC, eligible startups can claim 100% tax exemption for 3 consecutive years.",
        "All companies must file annual returns as per the Companies Act 2013."
    ]
    
    # Calculate metrics
    print("\n🧪 Testing Metrics on Sample Data:\n")
    metrics.calculate_rouge(generated, references)
    metrics.calculate_bleu(generated, references)
    metrics.calculate_bertscore(generated, references)
