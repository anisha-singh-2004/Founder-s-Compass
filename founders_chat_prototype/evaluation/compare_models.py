"""
Compare Base vs Fine-Tuned Model
Generates responses and calculates all metrics
"""
import json
import requests
from pathlib import Path
from advanced_metrics import AdvancedMetrics
from tqdm import tqdm
import pandas as pd

class ModelComparator:
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.metrics = AdvancedMetrics()
    
    def generate_response(self, model_name: str, question: str) -> str:
        """Generate response using Ollama model"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": model_name,
                    "prompt": question,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json().get('response', '')
            else:
                return f"Error: {response.status_code}"
                
        except Exception as e:
            return f"Error: {e}"
    
    def evaluate_model(
        self,
        model_name: str,
        test_file: str,
        output_file: str
    ):
        """Generate responses and save results"""
        print(f"\n🤖 Evaluating Model: {model_name}")
        print("-"*60)
        
        # Load test data
        test_data = []
        with open(test_file, 'r', encoding='utf-8') as f:
            for line in f:
                test_data.append(json.loads(line))
        
        # Generate responses
        print(f"📝 Generating {len(test_data)} responses...")
        
        for item in tqdm(test_data, desc="Generating"):
            response = self.generate_response(model_name, item['question'])
            item['generated'] = response
        
        # Save results
        with open(output_file, 'w', encoding='utf-8') as f:
            for item in test_data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        
        print(f"✅ Saved responses to: {output_file}")
        
        return test_data
    
    def calculate_metrics(self, test_data):
        """Calculate all metrics"""
        generated = [item['generated'] for item in test_data]
        references = [item['answer'] for item in test_data]
        
        print("\n📊 Calculating Metrics...")
        
        metrics = {}
        metrics['rouge'] = self.metrics.calculate_rouge(generated, references)
        metrics['bleu'] = self.metrics.calculate_bleu(generated, references)
        metrics['bertscore'] = self.metrics.calculate_bertscore(generated, references)
        
        return metrics
    
    def compare_models(
        self,
        base_model: str = "llama3",
        finetuned_model: str = "founders-compass-finetuned",
        test_file: str = "test_dataset_for_metrics.jsonl",
        output_dir: str = "."
    ):
        """Compare two models and generate report"""
        
        print("="*60)
        print("🔬 MODEL COMPARISON REPORT")
        print("="*60)
        print(f"\nBase Model: {base_model}")
        print(f"Fine-Tuned Model: {finetuned_model}")
        print(f"Test Cases: {test_file}\n")
        
        output_dir = Path(output_dir)
        
        # Evaluate base model
        print("\n" + "="*60)
        print("STEP 1: Evaluating Base Model")
        print("="*60)
        base_results_file = output_dir / f"{base_model.replace('/', '_')}_results.jsonl"
        base_data = self.evaluate_model(base_model, test_file, str(base_results_file))
        base_metrics = self.calculate_metrics(base_data)
        
        # Evaluate fine-tuned model
        print("\n" + "="*60)
        print("STEP 2: Evaluating Fine-Tuned Model")
        print("="*60)
        ft_results_file = output_dir / f"{finetuned_model.replace('/', '_')}_results.jsonl"
        ft_data = self.evaluate_model(finetuned_model, test_file, str(ft_results_file))
        ft_metrics = self.calculate_metrics(ft_data)
        
        # Generate comparison report
        print("\n" + "="*60)
        print("STEP 3: Generating Comparison Report")
        print("="*60)
        
        report = self._generate_report(base_model, finetuned_model, base_metrics, ft_metrics)
        
        # Save report
        report_file = output_dir / "model_comparison_report.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n📄 Report saved to: {report_file}")
        
        # Print summary
        self._print_summary(base_metrics, ft_metrics)
        
        return {
            'base_metrics': base_metrics,
            'finetuned_metrics': ft_metrics,
            'report_file': str(report_file)
        }
    
    def _generate_report(self, base_model, ft_model, base_metrics, ft_metrics):
        """Generate markdown comparison report"""
        
        report = f"""# Model Comparison Report

## Models Evaluated

- **Base Model:** `{base_model}`
- **Fine-Tuned Model:** `{ft_model}`

## Metrics Summary

| Metric | Base Model | Fine-Tuned | Improvement | Status |
|--------|-----------|------------|-------------|--------|
| **ROUGE-1** | {base_metrics['rouge']['rouge1']:.3f} | {ft_metrics['rouge']['rouge1']:.3f} | {(ft_metrics['rouge']['rouge1'] - base_metrics['rouge']['rouge1']):.3f} | {'✅ Better' if ft_metrics['rouge']['rouge1'] > base_metrics['rouge']['rouge1'] else '⚠️ Worse'} |
| **ROUGE-2** | {base_metrics['rouge']['rouge2']:.3f} | {ft_metrics['rouge']['rouge2']:.3f} | {(ft_metrics['rouge']['rouge2'] - base_metrics['rouge']['rouge2']):.3f} | {'✅ Better' if ft_metrics['rouge']['rouge2'] > base_metrics['rouge']['rouge2'] else '⚠️ Worse'} |
| **ROUGE-L** | {base_metrics['rouge']['rougeL']:.3f} | {ft_metrics['rouge']['rougeL']:.3f} | {(ft_metrics['rouge']['rougeL'] - base_metrics['rouge']['rougeL']):.3f} | {'✅ Better' if ft_metrics['rouge']['rougeL'] > base_metrics['rouge']['rougeL'] else '⚠️ Worse'} |
| **BLEU** | {base_metrics['bleu']:.3f} | {ft_metrics['bleu']:.3f} | {(ft_metrics['bleu'] - base_metrics['bleu']):.3f} | {'✅ Better' if ft_metrics['bleu'] > base_metrics['bleu'] else '⚠️ Worse'} |
| **BERTScore F1** | {base_metrics['bertscore']['f1']:.3f} | {ft_metrics['bertscore']['f1']:.3f} | {(ft_metrics['bertscore']['f1'] - base_metrics['bertscore']['f1']):.3f} | {'✅ Better' if ft_metrics['bertscore']['f1'] > base_metrics['bertscore']['f1'] else '⚠️ Worse'} |

## Interpretation

### ROUGE (Recall-Oriented)
- Measures how much of the reference answer is captured
- **Target:** > 0.5 for good summarization
- **Result:** {'✅ Target achieved' if ft_metrics['rouge']['rougeL'] > 0.5 else '⚠️ Below target'}

### BLEU (Precision-Oriented)
- Measures exact phrase overlap
- **Target:** > 0.4 for legal text
- **Result:** {'✅ Target achieved' if ft_metrics['bleu'] > 0.4 else '⚠️ Below target'}

### BERTScore (Semantic Similarity)
- Captures meaning beyond word overlap
- **Target:** > 0.85 for good understanding
- **Result:** {'✅ Target achieved' if ft_metrics['bertscore']['f1'] > 0.85 else '⚠️ Below target'}

## Conclusion

{self._generate_conclusion(base_metrics, ft_metrics)}

## Next Steps

1. **If fine-tuned model is better:** Deploy to production
2. **If metrics are low:** Consider more training data or longer training
3. **If base model is better:** Review training data quality

---
*Generated by Founders' Compass Evaluation System*
"""
        return report
    
    def _generate_conclusion(self, base_metrics, ft_metrics):
        """Generate conclusion based on metrics"""
        improvements = 0
        total = 5
        
        if ft_metrics['rouge']['rouge1'] > base_metrics['rouge']['rouge1']:
            improvements += 1
        if ft_metrics['rouge']['rougeL'] > base_metrics['rouge']['rougeL']:
            improvements += 1
        if ft_metrics['bleu'] > base_metrics['bleu']:
            improvements += 1
        if ft_metrics['bertscore']['f1'] > base_metrics['bertscore']['f1']:
            improvements += 1
        
        if improvements >= 4:
            return "**✅ Fine-tuning was SUCCESSFUL!** The fine-tuned model significantly outperforms the base model across all metrics. Ready for production deployment."
        elif improvements >= 2:
            return "**⚠️ Fine-tuning showed MIXED results.** Some metrics improved, but others didn't. Consider reviewing training data quality and training for more epochs."
        else:
            return "**❌ Fine-tuning did NOT improve performance.** The base model performs better. Review training data, hyperparameters, and consider collecting more domain-specific data."
    
    def _print_summary(self, base_metrics, ft_metrics):
        """Print summary to console"""
        print("\n" + "="*60)
        print("📊 QUICK SUMMARY")
        print("="*60)
        
        print("\n🔵 Base Model:")
        print(f"   ROUGE-L: {base_metrics['rouge']['rougeL']:.3f}")
        print(f"   BLEU: {base_metrics['bleu']:.3f}")
        print(f"   BERTScore F1: {base_metrics['bertscore']['f1']:.3f}")
        
        print("\n🟢 Fine-Tuned Model:")
        print(f"   ROUGE-L: {ft_metrics['rouge']['rougeL']:.3f} ({'+' if ft_metrics['rouge']['rougeL'] > base_metrics['rouge']['rougeL'] else ''}{(ft_metrics['rouge']['rougeL'] - base_metrics['rouge']['rougeL']):.3f})")
        print(f"   BLEU: {ft_metrics['bleu']:.3f} ({'+' if ft_metrics['bleu'] > base_metrics['bleu'] else ''}{(ft_metrics['bleu'] - base_metrics['bleu']):.3f})")
        print(f"   BERTScore F1: {ft_metrics['bertscore']['f1']:.3f} ({'+' if ft_metrics['bertscore']['f1'] > base_metrics['bertscore']['f1'] else ''}{(ft_metrics['bertscore']['f1'] - base_metrics['bertscore']['f1']):.3f})")

if __name__ == "__main__":
    comparator = ModelComparator()
    
    results = comparator.compare_models(
        base_model="llama3",
        finetuned_model="founders-compass-finetuned",
        test_file="test_dataset_for_metrics.jsonl",
        output_dir="."
    )
    
    print("\n🎉 Comparison complete!")
    print(f"📄 View full report: {results['report_file']}")
