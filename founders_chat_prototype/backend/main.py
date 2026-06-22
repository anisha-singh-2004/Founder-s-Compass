import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional

# Add parent directory to path (to import models)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Add dataset pipeline scripts to path (for RAG update)
pipeline_scripts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "founders_dataset_pipeline", "scripts")
sys.path.append(pipeline_scripts_dir)

from models.llm import get_response, get_llm
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS
from database.models import log_conversation, generate_session_id, SessionLocal, User, Conversation
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from backend.agent_graph import build_graph

# Password hashing
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# Import RAG update tools (wrapped in try-except to avoid crashing if missing)
try:
    from fetch_news_api import NewsAPIFetcher
    from update_rag_index import IncrementalRAGUpdater
except ImportError as e:
    print(f"⚠️ Warning: Could not import RAG update tools: {e}")
    NewsAPIFetcher = None
    IncrementalRAGUpdater = None

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    history: List[dict] = []
    session_id: Optional[str] = None
    user_id: Optional[int] = None

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

# Auth Endpoints
@app.post("/register")
def register(user: UserCreate):
    db = SessionLocal()
    try:
        # Check if user exists
        existing_user = db.query(User).filter(User.username == user.username).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        # Create user
        # Truncate password to 72 bytes to avoid bcrypt error
        hashed_password = get_password_hash(user.password[:72])
        db_user = User(username=user.username, password_hash=hashed_password)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"status": "success", "user_id": db_user.id, "username": db_user.username}
    except Exception as e:
        print(f"❌ Register Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.post("/login")
def login(user: UserLogin):
    db = SessionLocal()
    try:
        db_user = db.query(User).filter(User.username == user.username).first()
        if not db_user or not verify_password(user.password, db_user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        return {"status": "success", "user_id": db_user.id, "username": db_user.username}
    finally:
        db.close()

@app.get("/history/{user_id}")
def get_history(user_id: int):
    db = SessionLocal()
    try:
        # Get distinct sessions for user
        sessions = db.query(Conversation.session_id, Conversation.timestamp, Conversation.user_message)\
            .filter(Conversation.user_id == user_id)\
            .group_by(Conversation.session_id)\
            .order_by(Conversation.timestamp.desc())\
            .all()
        
        return [
            {"session_id": s.session_id, "timestamp": s.timestamp, "preview": s.user_message[:50]}
            for s in sessions
        ]
    finally:
        db.close()

@app.get("/conversation/{session_id}")
def get_conversation(session_id: str):
    db = SessionLocal()
    try:
        messages = db.query(Conversation)\
            .filter(Conversation.session_id == session_id)\
            .order_by(Conversation.timestamp.asc())\
            .all()
        
        if not messages:
            raise HTTPException(status_code=404, detail="Session not found")
            
        # Format for frontend
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({"role": "user", "content": msg.user_message})
            formatted_messages.append({
                "role": "assistant", 
                "content": msg.bot_response,
                "sources": msg.sources # Assuming sources is stored as JSON
            })
            
        return formatted_messages
    finally:
        db.close()

class FeedbackRequest(BaseModel):
    session_id: str
    message_index: int
    feedback_type: str # "up" or "down"

@app.post("/feedback")
def submit_feedback(feedback: FeedbackRequest):
    # In a real app, we would log this to a DB table
    # For now, we'll just print it
    print(f"📝 FEEDBACK: Session {feedback.session_id} | Msg {feedback.message_index} | {feedback.feedback_type}")
    return {"status": "success"}

# Global retriever
retriever = None

@app.on_event("startup")
async def startup_event():
    # Initialize Database Tables
    from database.models import Base, engine
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created.")

    global retriever
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        vector_db_dir = os.path.join(base_dir, "faiss_index_fast")
        
        if os.path.exists(vector_db_dir):
            print(f"Loading FastEmbed index from {vector_db_dir}...")
            embeddings = FastEmbedEmbeddings()
            vector_store = FAISS.load_local(
                vector_db_dir, 
                embeddings, 
                allow_dangerous_deserialization=True
            )
            retriever = vector_store.as_retriever(search_kwargs={"k": 3})
            print("RAG Retriever initialized (FastEmbed).")
            
            # Initialize Agents
            print("Initializing LangGraph Agents...")
            # Initialize LLM using config
            llm = get_llm()
            global agent_workflow
            # Use simple graph for llama3 (no tool support)
            from backend.agent_graph import build_simple_graph
            agent_workflow = build_simple_graph(llm, retriever)
            print("✅ Simple RAG System Ready (No Tools).")
        else:
            print("Index not found. RAG will be disabled.")
            print(f"   Run: python backend/rag_indexer_fast.py")
    except Exception as e:
        print(f"Failed to initialize RAG: {e}")

@app.get("/health")
async def health():
    return {
        "status": "healthy",
    }

@app.post("/update-index")
async def update_index(max_articles: int = 30):
    """
    Trigger Live RAG Update:
    1. Fetch latest news via NewsAPI
    2. Update FAISS index
    3. Reload retriever
    """
    global retriever
    
    if not NewsAPIFetcher or not IncrementalRAGUpdater:
        raise HTTPException(status_code=500, detail="RAG update tools not available (ImportError)")
        
    try:
        print("Starting manual RAG update...")
        
        # 1. Fetch News
        fetcher = NewsAPIFetcher()
        articles = fetcher.fetch_startup_news(max_results=max_articles)
        
        if not articles:
            return {"status": "success", "message": "No new articles found", "vectors_added": 0}
            
        # Save temporarily
        temp_file = fetcher.save_articles(articles, filename="temp_update_articles.json")
        
        # 2. Update Index
        # Ensure we point to the correct index path used by the backend
        base_dir = os.path.dirname(os.path.abspath(__file__))
        index_path = os.path.join(base_dir, "faiss_index_fast")
        
        updater = IncrementalRAGUpdater(index_path=index_path)
        updater.add_scraped_articles(str(temp_file))
        stats = updater.get_stats()
        
        # 3. Reload Retriever
        print("Reloading retriever...")
        embeddings = FastEmbedEmbeddings()
        vector_store = FAISS.load_local(
            index_path, 
            embeddings, 
            allow_dangerous_deserialization=True
        )
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        
        return {
            "status": "success",
            "message": f"Added {len(articles)} articles",
            "total_vectors": stats['total_vectors']
        }
        
    except Exception as e:
        print(f"Update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Generate session ID if not provided
        session_id = request.session_id or generate_session_id()
        
        # Get response (returns dict with answer and sources)
        # Get response via LangGraph
        print(f"Processing via Agents: {request.message}")
        inputs = {"messages": [HumanMessage(content=request.message)]}
        graph_response = agent_workflow.invoke(inputs)
        
        last_message = graph_response["messages"][-1]
        final_answer = last_message.content
        agent_name = last_message.name if hasattr(last_message, "name") and last_message.name else "System"
        
        # Construct result dict (compatible with frontend)
        # Extract sources from graph response
        sources_list = []
        if "documents" in graph_response:
            for doc in graph_response["documents"]:
                meta = doc.metadata
                source_name = meta.get("source", "Unknown Source")
                # If source is a URL, use it as title or try to get a title
                title = meta.get("title", source_name)
                url = meta.get("url", "")
                
                sources_list.append({
                    "source": title,
                    "content": doc.page_content[:300] + "...",
                    "url": url
                })
        
        # Fallback
        if not sources_list:
            sources_list = [{"source": "System", "content": "No specific documents cited."}]

        # Construct result dict (compatible with frontend)
        result = {
            "answer": final_answer,
            "agent": agent_name,
            "sources": sources_list
        }
        
        # Log conversation to database
        # We need to update log_conversation in models.py or do it manually here
        # Doing it manually here to support user_id
        db = SessionLocal()
        try:
            conv = Conversation(
                session_id=session_id,
                user_id=request.user_id,
                user_message=request.message,
                bot_response=result["answer"],
                sources=result.get("sources", [])
            )
            db.add(conv)
            db.commit()
        except Exception as e:
            print(f"Failed to log conversation: {e}")
        finally:
            db.close()
        
        # Add session_id to response
        result["session_id"] = session_id
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
