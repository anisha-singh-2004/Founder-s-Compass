import sys
import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import FastEmbedEmbeddings

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_stats():
    index_path = "d:/FoundersCompass/founders_chat_prototype/backend/faiss_index_fast"
    
    if not os.path.exists(index_path):
        print(f"❌ Index not found at {index_path}")
        return

    try:
        embeddings = FastEmbedEmbeddings()
        vector_store = FAISS.load_local(
            index_path, 
            embeddings, 
            allow_dangerous_deserialization=True
        )
        print(f"✅ Index loaded successfully")
        print(f"📊 Total Vectors: {vector_store.index.ntotal}")
        
        # Try to peek at a few doc sources to see what's in there
        # FAISS doesn't easily let you iterate all docs, but we can search for a generic term
        print("\n🔍 Sampling content sources (searching for 'legal', 'startup', 'act')...")
        for query in ["legal", "startup", "act"]:
            results = vector_store.similarity_search(query, k=3)
            for doc in results:
                print(f"   - Source: {doc.metadata.get('source', 'Unknown')} | Type: {doc.metadata.get('doc_type', 'Unknown')}")

    except Exception as e:
        print(f"❌ Error loading index: {e}")

    # Write to file to avoid truncation
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index_stats_output.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Index loaded successfully\n")
        f.write(f"Total Vectors: {vector_store.index.ntotal}\n")
        f.write("Sample content sources:\n")
        for query in ["legal", "startup", "act"]:
            results = vector_store.similarity_search(query, k=3)
            for doc in results:
                f.write(f"   - Source: {doc.metadata.get('source', 'Unknown')} | Type: {doc.metadata.get('doc_type', 'Unknown')}\n")
    print(f"Stats written to {output_path}")

if __name__ == "__main__":
    check_stats()
