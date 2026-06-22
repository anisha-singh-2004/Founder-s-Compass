import os
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS

def check_metadata():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    vector_db_dir = os.path.join(base_dir, "backend", "faiss_index_fast")
    
    if not os.path.exists(vector_db_dir):
        print(f"Index not found at {vector_db_dir}")
        return

    print(f"Loading index from {vector_db_dir}...")
    embeddings = FastEmbedEmbeddings()
    vector_store = FAISS.load_local(
        vector_db_dir, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    
    query = "incorporate private limited company"
    print(f"\nQuerying: '{query}'")
    docs = vector_store.similarity_search(query, k=3)
    
    print("\n--- Results Metadata ---")
    for i, doc in enumerate(docs):
        print(f"\nResult {i+1}:")
        print(f"Content Preview: {doc.page_content[:100]}...")
        print("Metadata keys:", doc.metadata.keys())
        print("Metadata content:", doc.metadata)

if __name__ == "__main__":
    check_metadata()
