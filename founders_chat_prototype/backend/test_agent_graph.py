import sys
import os
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent_graph import build_graph

def test_graph():
    print("🚀 Initializing Test...")
    
    # 1. Load Retriever
    base_dir = os.path.dirname(os.path.abspath(__file__))
    vector_db_dir = os.path.join(base_dir, "faiss_index_fast")
    
    if os.path.exists(vector_db_dir):
        print("Loading FAISS index...")
        embeddings = FastEmbedEmbeddings()
        vector_store = FAISS.load_local(
            vector_db_dir, 
            embeddings, 
            allow_dangerous_deserialization=True
        )
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    else:
        print("❌ Index not found. Using dummy retriever.")
        class DummyRetriever:
            def get_relevant_documents(self, query):
                return []
        retriever = DummyRetriever()

    # 2. Build Graph
    print("Building Graph...")
    llm = ChatOllama(model="llama3.1", temperature=0)
    graph = build_graph(llm, retriever)
    
    # 3. Test Queries
    queries = [
        "How do I incorporate a private limited company?", # Should go to Legal
        "What is the tax rate for startups?" # Should go to Financial
    ]
    
    for q in queries:
        print(f"\n❓ Query: {q}")
        inputs = {"messages": [HumanMessage(content=q)]}
        try:
            response = graph.invoke(inputs)
            final_msg = response["messages"][-1]
            print(f"🤖 Agent Response ({final_msg.name}): {final_msg.content[:100]}...")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_graph()
