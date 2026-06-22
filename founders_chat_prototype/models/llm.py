import os
import sys
from dotenv import load_dotenv

# Add parent directory to path (removed)
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import get_config

# LangChain imports
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from flashrank import Ranker, RerankRequest

def get_llm():
    """Initialize and return the LLM based on config"""
    config = get_config()
    provider = config["model_provider"]
    
    if provider == "groq":
        return ChatGroq(
            model=config["groq_model"],
            api_key=config["groq_api_key"],
            temperature=0.7
        )
    elif provider == "ollama":
        return ChatOllama(
            model=config["ollama_model"],
            base_url=config["ollama_base_url"],
            temperature=0.7
        )
    else:
        raise ValueError(f"Unknown provider: {provider}")

def get_response(message: str, history: list = None, retriever=None):
    """Generate a response using the LLM with optional RAG and Re-ranking"""
    llm = get_llm()
    
    # Build context from RAG if available
    context = ""
    docs = []
    if retriever:
        try:
            # 1. Retrieval: Fetch more candidates (e.g., top 10)
            # We need to access the vectorstore directly to change k, or assume retriever is configured for k=10
            # For now, we'll try to use the retriever as is, but ideally we'd want k=10
            # Let's assume the retriever passed in is configurable or we accept vectorstore instead
            
            # Hack: If retriever is a VectorStoreRetriever, we can modify k temporarily
            original_k = 3
            if hasattr(retriever, "search_kwargs"):
                original_k = retriever.search_kwargs.get("k", 3)
                retriever.search_kwargs["k"] = 10
            
            initial_docs = retriever.invoke(message)
            
            # Restore k
            if hasattr(retriever, "search_kwargs"):
                retriever.search_kwargs["k"] = original_k
                
            if initial_docs:
                # 2. Re-ranking: Use FlashRank to pick top 3
                print(f"Re-ranking {len(initial_docs)} documents...")
                ranker = Ranker(model_name="ms-marco-TinyBERT-L-2-v2", cache_dir="./models/flashrank")
                
                # Format for FlashRank
                passages = [
                    {"id": str(i), "text": doc.page_content, "meta": doc.metadata} 
                    for i, doc in enumerate(initial_docs)
                ]
                
                rerank_request = RerankRequest(query=message, passages=passages)
                results = ranker.rerank(rerank_request)
                
                # Take top 3
                top_results = results[:3]
                
                # Convert back to Documents
                from langchain_core.documents import Document
                docs = [
                    Document(page_content=res["text"], metadata=res["meta"]) 
                    for res in top_results
                ]
                
                context_parts = [f"[Source: {doc.metadata.get('source', 'Unknown')}]\\n{doc.page_content}" 
                               for doc in docs]
                context = "\\n\\n".join(context_parts)
                print(f"Selected top {len(docs)} documents after re-ranking.")
                
        except Exception as e:
            print(f"RAG retrieval/re-ranking failed: {e}")
            # Fallback to simple retrieval if re-ranking fails
            try:
                docs = retriever.invoke(message)
                if docs:
                    context_parts = [f"[Source: {doc.metadata.get('source', 'Unknown')}]\\n{doc.page_content}" 
                                   for doc in docs]
                    context = "\\n\\n".join(context_parts)
            except:
                pass
    
    # Build prompt with enhanced legal guidelines
    if context:
        prompt = f"""You are Founders' Compass, an expert Legal Assistant for Indian Startups.
Your goal is to provide accurate, legally compliant, and professional advice.

GUIDELINES:
1. Answer strictly based on the provided Context below.
2. If the answer is not in the Context, say "I do not have enough information in my legal database."
3. When drafting legal resolutions or notices, ALWAYS include:
   - Relevant Statutory References (e.g., "Pursuant to Section 54 of Companies Act, 2013").
   - Mandatory Lock-in Periods (e.g., "3 years for Sweat Equity").
   - Valuation Details (e.g., "As determined by a Registered Valuer").
4. Maintain a formal, professional tone.
5. Cite specific sections and clauses from the legal documents when applicable.

Context:
{context}

Question: {message}

Helpful Answer:"""
    else:
        prompt = f"""You are Founders' Compass, an expert Legal Assistant for Indian Startups.

⚠️ **Note:** No specific legal documents are available for this query. I will provide general guidance based on my knowledge of Indian startup law.

IMPORTANT: For critical legal decisions, please consult with a qualified legal professional and refer to the actual legal documents.

Question: {message}

Answer:"""
    
    # Get response
    response = llm.invoke(prompt)
    
    # Return response with sources
    return {
        "answer": response.content,
        "sources": [{"content": doc.page_content, "metadata": doc.metadata} for doc in docs] if docs else []
    }
