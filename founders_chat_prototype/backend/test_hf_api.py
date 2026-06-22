import os
from langchain_community.embeddings import HuggingFaceInferenceAPIEmbeddings
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
print(f"Token: {hf_token[:4]}...{hf_token[-4:]}")

embeddings = HuggingFaceInferenceAPIEmbeddings(
    api_key=hf_token,
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

try:
    print("Generating embedding...")
    vector = embeddings.embed_query("Hello world")
    print(f"Success! Vector length: {len(vector)}")
except Exception as e:
    print(f"Error: {e}")
