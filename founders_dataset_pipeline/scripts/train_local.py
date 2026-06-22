import os
import torch
import logging
from pathlib import Path
from dotenv import load_dotenv
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR.parent / "data" / "final"
DATASET_FILE = DATA_DIR / "instruction_dataset.jsonl"
OUTPUT_DIR = BASE_DIR.parent / "models" / "adapters"
ENV_PATH = BASE_DIR.parent / "founders_chat_prototype" / "backend" / ".env"

# Load Env
load_dotenv(ENV_PATH)
HF_TOKEN = os.getenv("HF_TOKEN")

# Global tokenizer placeholder
tokenizer = None

def format_prompts(example):
    output_texts = []
    for i in range(len(example['instruction'])):
        text = f"### Instruction:\n{example['instruction'][i]}\n\n### Input:\n{example['input'][i]}\n\n### Response:\n{example['output'][i]}"
        if tokenizer:
            text += tokenizer.eos_token
        output_texts.append(text)
    return output_texts

def train():
    global tokenizer
    logger.info("🚀 Starting Local Fine-Tuning...")
    
    if not torch.cuda.is_available():
        logger.error("❌ CUDA not available. Aborting.")
        return

    logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
    
    # 1. Load Dataset
    logger.info(f"Loading dataset from {DATASET_FILE}...")
    dataset = load_dataset("json", data_files=str(DATASET_FILE), split="train")
    
    # 2. Configure Quantization
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    
    # 3. Load Model
    model_name = "unsloth/llama-3-8b-bnb-4bit" # Pre-quantized model
    logger.info(f"Loading model: {model_name}...")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        token=HF_TOKEN
    )
    
    tokenizer = AutoTokenizer.from_pretrained(model_name, token=HF_TOKEN)
    tokenizer.pad_token = tokenizer.eos_token
    
    # Prepare for LoRA
    model = prepare_model_for_kbit_training(model)
    
    peft_config = LoraConfig(
        r=16,
        lora_alpha=16,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    )
    
    model = get_peft_model(model, peft_config)
    model.print_trainable_parameters()
    
    # 4. Training Arguments
    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        per_device_train_batch_size=2, # Low batch size for 8GB VRAM
        gradient_accumulation_steps=4,
        warmup_steps=5,
        max_steps=60, # Short run for testing/demo. Increase for real training.
        learning_rate=2e-4,
        fp16=True,
        logging_steps=1,
        optim="paged_adamw_8bit",
        save_strategy="steps",
        save_steps=20,
    )
    
    # 5. Trainer
    logger.info("Initializing Trainer...")
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        dataset_text_field="text", # We need to format dataset first!
        max_seq_length=2048,
        tokenizer=tokenizer,
        args=training_args,
        formatting_func=format_prompts,
    )
    
    logger.info("🔥 Training Started!")
    trainer.train()
    
    logger.info("✅ Training Complete!")
    trainer.save_model(str(OUTPUT_DIR))
    logger.info(f"Adapters saved to {OUTPUT_DIR}")

# Fix for formatting_func requiring tokenizer global or passed differently
# Actually SFTTrainer formatting_func receives examples.
# I need to define format_prompts properly or use a lambda.
# But tokenizer is local. I'll make tokenizer global or pass it.
# Re-writing format_prompts to be robust.

if __name__ == "__main__":
    train()
