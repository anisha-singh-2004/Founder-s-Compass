"""
Convert LoRA adapters to GGUF using llama.cpp (memory-efficient)
This script converts adapters without loading the full base model into RAM
"""
import subprocess
import os
from pathlib import Path

# Paths
ADAPTER_DIR = Path("d:/FoundersCompass/models/lora_adapters")
OUTPUT_FILE = Path("d:/FoundersCompass/models/founders_lora_adapter.gguf")
LLAMA_CPP = Path("d:/FoundersCompass/tools/llama.cpp")

# Convert using llama.cpp (this is memory-efficient)
cmd = [
    "python",
    str(LLAMA_CPP / "convert_lora_to_gguf.py"),
    str(ADAPTER_DIR),
    "--outfile", str(OUTPUT_FILE),
    "--outtype", "f16"
]

print("🔄 Converting LoRA adapters to GGUF...")
print(f"Command: {' '.join(cmd)}")

try:
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(result.stdout)
    print(f"✅ Conversion complete! File saved to: {OUTPUT_FILE}")
except subprocess.CalledProcessError as e:
    print(f"❌ Conversion failed:")
    print(e.stderr)
    print("\n💡 Alternative: We can use the adapters directly with Ollama's base llama3 model")
