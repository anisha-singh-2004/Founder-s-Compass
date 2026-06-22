import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.llm import get_response
from langchain_core.documents import Document

# Mock Retriever
class MockRetriever:
    def invoke(self, query):
        # Return 5 docs, where the last one is actually the most relevant
        return [
            Document(page_content="This is irrelevant doc 1", metadata={"source": "doc1"}),
            Document(page_content="This is irrelevant doc 2", metadata={"source": "doc2"}),
            Document(page_content="This is irrelevant doc 3", metadata={"source": "doc3"}),
            Document(page_content="This is irrelevant doc 4", metadata={"source": "doc4"}),
            Document(page_content="The Companies Act 2013 defines a startup as...", metadata={"source": "relevant_doc"}),
        ]

def test_reranking():
    print("🚀 Testing Re-ranking...")
    
    retriever = MockRetriever()
    
    # We can't easily assert the output without running the LLM, 
    # but we can check if the code runs without error and prints the "Re-ranking" logs.
    # For a true unit test, we'd mock FlashRank, but here we want to see if it integrates.
    
    try:
        # This will trigger the re-ranking logic in get_response
        # We pass a dummy message
        response = get_response("What is a startup?", retriever=retriever)
        
        print("✅ Function executed successfully")
        print("Check console logs for 'Re-ranking' messages")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_reranking()
