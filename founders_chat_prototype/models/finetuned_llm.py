"""
LLM wrapper that loads LoRA adapters directly using PEFT
This allows us to use the fine-tuned model without GGUF conversion
"""
from peft import PeftModel, PeftConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from pathlib import Path

class FineTunedLLM:
    def __init__(self, adapter_path: str):
        """
        Load base model and apply LoRA adapters
        
        Args:
            adapter_path: Path to the lora_adapters directory
        """
        self.adapter_path = Path(adapter_path)
        
        print(f"🔄 Loading base model and adapters from {adapter_path}...")
        
        # Load config to get base model name
        config = PeftConfig.from_pretrained(adapter_path)
        
        # Load base model (4-bit for memory efficiency)
        self.model = AutoModelForCausalLM.from_pretrained(
            config.base_model_name_or_path,
            load_in_4bit=True,
            device_map="auto",
            torch_dtype=torch.float16,
        )
        
        # Load and apply LoRA adapters
        self.model = PeftModel.from_pretrained(self.model, adapter_path)
        self.model.eval()  # Set to evaluation mode
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(adapter_path)
        
        print("✅ Fine-tuned model loaded successfully!")
    
    def generate(self, prompt: str, max_length: int = 512) -> str:
        """Generate response using the fine-tuned model"""
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=max_length,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
            )
        
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Remove the prompt from the response
        response = response[len(prompt):].strip()
        return response

# Usage example
if __name__ == "__main__":
    llm = FineTunedLLM("d:/FoundersCompass/models/lora_adapters")
    
    prompt = "What are the tax benefits for startups in India?"
    response = llm.generate(prompt)
    print(f"Q: {prompt}")
    print(f"A: {response}")
