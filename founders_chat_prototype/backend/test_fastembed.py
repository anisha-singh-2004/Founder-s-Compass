from fastembed import TextEmbedding

try:
    print("Initializing FastEmbed...")
    embedding_model = TextEmbedding()
    print("Embedding model initialized.")
    
    print("Generating embedding...")
    embeddings = list(embedding_model.embed(["Hello world"]))
    print(f"Success! Vector length: {len(embeddings[0])}")
except Exception as e:
    print(f"Error: {e}")
