import json
import os

NOTEBOOK_PATH = r"d:\FoundersCompass\founders_dataset_pipeline\train_founders_llama.ipynb"

def create_notebook():
    cells = []
    
    # Cell 1: Install Unsloth
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "%%capture\n",
            "import torch\n",
            "major_version, minor_version = torch.cuda.get_device_capability()\n",
            "# Must install separately since Colab has torch 2.2.1, which breaks unsloth\n",
            "!pip install \"unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git\"\n",
            "if major_version >= 8:\n",
            "    # Use this for new GPUs like Ampere, Hopper GPUs (RTX 30xx, RTX 40xx, A100, H100, L40)\n",
            "    !pip install --no-deps packaging ninja einops flash-attn xformers trl peft accelerate bitsandbytes\n",
            "else:\n",
            "    # Use this for older GPUs (V100, Tesla T4, RTX 20xx)\n",
            "    !pip install --no-deps xformers trl peft accelerate bitsandbytes\n",
            "pass"
        ]
    })
    
    # Cell 2: Load Model
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from unsloth import FastLanguageModel\n",
            "import torch\n",
            "max_seq_length = 2048 # Choose any! We auto support RoPE Scaling internally!\n",
            "dtype = None # None for auto detection. Float16 for Tesla T4, V100, Bfloat16 for Ampere+\n",
            "load_in_4bit = True # Use 4bit quantization to reduce memory usage. Can be False.\n",
            "\n",
            "model, tokenizer = FastLanguageModel.from_pretrained(\n",
            "    model_name = \"unsloth/llama-3-8b-bnb-4bit\",\n",
            "    max_seq_length = max_seq_length,\n",
            "    dtype = dtype,\n",
            "    load_in_4bit = load_in_4bit,\n",
            ")"
        ]
    })
    
    # Cell 3: Add LoRA adapters
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "model = FastLanguageModel.get_peft_model(\n",
            "    model,\n",
            "    r = 16, # Choose any number > 0 ! Suggested 8, 16, 32, 64, 128\n",
            "    target_modules = [\"q_proj\", \"k_proj\", \"v_proj\", \"o_proj\",\n",
            "                      \"gate_proj\", \"up_proj\", \"down_proj\",],\n",
            "    lora_alpha = 16,\n",
            "    lora_dropout = 0, # Supports any, but = 0 is optimized\n",
            "    bias = \"none\",    # Supports any, but = \"none\" is optimized\n",
            "    use_gradient_checkpointing = \"unsloth\", # True or \"unsloth\" for very long context\n",
            "    random_state = 3407,\n",
            "    use_rslora = False,  # We support rank stabilized LoRA\n",
            "    loftq_config = None, # And LoftQ\n",
            ")"
        ]
    })
    
    # Cell 4: Load Dataset (Upload instruction_dataset.jsonl first)
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from datasets import load_dataset\n",
            "\n",
            "# Upload your 'instruction_dataset.jsonl' to Colab files first!\n",
            "dataset = load_dataset(\"json\", data_files=\"instruction_dataset.jsonl\", split=\"train\")\n",
            "\n",
            "alpaca_prompt = \"\"\"Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.\n",
            "\n",
            "### Instruction:\n",
            "{}\n",
            "\n",
            "### Input:\n",
            "{}\n",
            "\n",
            "### Response:\n",
            "{}\"\"\"\n",
            "\n",
            "EOS_TOKEN = tokenizer.eos_token # Must add EOS_TOKEN\n",
            "def formatting_prompts_func(examples):\n",
            "    instructions = examples[\"instruction\"]\n",
            "    inputs       = examples[\"input\"]\n",
            "    outputs      = examples[\"output\"]\n",
            "    texts = []\n",
            "    for instruction, input, output in zip(instructions, inputs, outputs):\n",
            "        # Must add EOS_TOKEN, otherwise your generation will go on forever!\n",
            "        text = alpaca_prompt.format(instruction, input, output) + EOS_TOKEN\n",
            "        texts.append(text)\n",
            "    return { \"text\" : texts, }\n",
            "pass\n",
            "\n",
            "dataset = dataset.map(formatting_prompts_func, batched = True)"
        ]
    })
    
    # Cell 5: Train
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from trl import SFTTrainer\n",
            "from transformers import TrainingArguments\n",
            "\n",
            "trainer = SFTTrainer(\n",
            "    model = model,\n",
            "    tokenizer = tokenizer,\n",
            "    train_dataset = dataset,\n",
            "    dataset_text_field = \"text\",\n",
            "    max_seq_length = max_seq_length,\n",
            "    dataset_num_proc = 2,\n",
            "    packing = False, # Can make training 5x faster for short sequences.\n",
            "    args = TrainingArguments(\n",
            "        per_device_train_batch_size = 2,\n",
            "        gradient_accumulation_steps = 4,\n",
            "        warmup_steps = 5,\n",
            "        max_steps = 60, # Set num_train_epochs = 1 for full training\n",
            "        learning_rate = 2e-4,\n",
            "        fp16 = not torch.cuda.is_bf16_supported(),\n",
            "        bf16 = torch.cuda.is_bf16_supported(),\n",
            "        logging_steps = 1,\n",
            "        optim = \"adamw_8bit\",\n",
            "        weight_decay = 0.01,\n",
            "        lr_scheduler_type = \"linear\",\n",
            "        seed = 3407,\n",
            "        output_dir = \"outputs\",\n",
            "    ),\n",
            ")\n",
            "\n",
            "trainer.train()"
        ]
    })
    
    # Cell 6: Save GGUF (for Ollama)
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Save to GGUF\n",
            "model.save_pretrained_gguf(\"model\", tokenizer, quantization_method = \"q4_k_m\")\n",
            "# model.push_to_hub_gguf(\"hf/model\", tokenizer, quantization_method = \"q4_k_m\", token = \"...\")"
        ]
    })
    
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.10.12"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }
    
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=2)
        
    print(f"Notebook created at {NOTEBOOK_PATH}")

if __name__ == "__main__":
    create_notebook()
