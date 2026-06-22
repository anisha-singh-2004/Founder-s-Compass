import os
import sys
# import numpy as np # Removed to avoid import error if not explicitly needed
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def generate_samples():
    output_file = "d:/FoundersCompass/samples.txt"
    with open(output_file, "w", encoding="utf-8") as f:
        def log(msg):
            print(msg)
            f.write(msg + "\n")

        log("="*60)
        log("RAG PIPELINE DATA SAMPLES")
        log("="*60)

        # 1. Raw Data & Chunking
        log("\n" + "-"*30)
        log("1. DATA CHUNKING")
        log("-"*30)
        
        raw_text = """The Companies Act 2013 is an Act of the Parliament of India on Indian company law which regulates incorporation of a company, responsibilities of a company, directors, dissolution of a company. The 2013 Act is divided into 29 chapters containing 470 sections as against 658 Sections in the Companies Act, 1956 and has 7 schedules."""
        
        log(f"Raw Text ({len(raw_text)} chars):\n{raw_text}\n")
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=200,
            chunk_overlap=20,
            length_function=len,
        )
        chunks = text_splitter.split_text(raw_text)
        
        log(f"Chunking Strategy: RecursiveCharacterTextSplitter (Size=200, Overlap=20)")
        log(f"Generated {len(chunks)} Chunks:")
        for i, chunk in enumerate(chunks):
            log(f"   [Chunk {i+1}] ({len(chunk)} chars): \"{chunk}\"")

        # 2. Embeddings
        log("\n" + "-"*30)
        log("2. VECTOR EMBEDDINGS")
        log("-"*30)
        
        log("Initializing FastEmbed (BAAI/bge-small-en-v1.5)...")
        embeddings = FastEmbedEmbeddings()
        
        sample_text = chunks[0]
        vector = embeddings.embed_query(sample_text)
        
        log(f"Input Text: \"{sample_text[:50]}...\"")
        log(f"Vector Dimensions: {len(vector)}")
        # Convert to list if it's a numpy array to avoid printing 'array([...])'
        vector_list = vector.tolist() if hasattr(vector, 'tolist') else vector
        log(f"Sample Vector Values (First 5): {vector_list[:5]}")
        log(f"Sample Vector Values (Last 5):  {vector_list[-5:]}")

        # 3. FAISS Vector Store
        log("\n" + "-"*30)
        log("3. FAISS VECTOR STORE")
        log("-"*30)
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        vector_db_dir = os.path.join(base_dir, "faiss_index_fast")
        
        if os.path.exists(vector_db_dir):
            log(f"Loading Index from: {vector_db_dir}")
            try:
                vector_store = FAISS.load_local(
                    vector_db_dir, 
                    embeddings, 
                    allow_dangerous_deserialization=True
                )
                log(f"Index Loaded Successfully")
                log(f"Total Vectors in Store: {vector_store.index.ntotal}")
            except Exception as e:
                log(f"Failed to load index: {e}")
                return
        else:
            log(f"Index not found at {vector_db_dir}")
            return

        # 4. Retrieval
        log("\n" + "-"*30)
        log("4. RETRIEVAL (RAG)")
        log("-"*30)
        
        query = "What is a One Person Company?"
        log(f"User Query: \"{query}\"")
        
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        docs = retriever.invoke(query)
        
        log(f"Retrieved {len(docs)} Documents:")
        for i, doc in enumerate(docs):
            log(f"\n   [Result {i+1}]")
            log(f"   Score/Distance: (Implicit in retrieval rank)")
            log(f"   Source: {doc.metadata.get('source', 'Unknown')}")
            log(f"   Content: \"{doc.page_content[:150]}...\"")

        # 5. Reranking (Placeholder)
        log("\n" + "-"*30)
        log("5. RERANKING")
        log("-"*30)
        log("(Reranking logic not currently active in simple pipeline)")
        log("   If FlashRank were active, it would re-order the above 3 results based on cross-encoder scores.")

if __name__ == "__main__":
    generate_samples()
