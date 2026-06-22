"""
Database models for conversation logging
Uses SQLite for simplicity (can upgrade to PostgreSQL later)
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    """Store user credentials"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    conversations = relationship("Conversation", back_populates="user")

class Conversation(Base):
    """Store conversation history"""
    __tablename__ = 'conversations'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), nullable=False, index=True)  # UUID for each chat session
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)  # Nullable for guest users
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    user_message = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=False)
    sources = Column(JSON, nullable=True)  # Store RAG sources as JSON
    
    user = relationship("User", back_populates="conversations")
    
    def __repr__(self):
        return f"<Conversation(session={self.session_id}, time={self.timestamp})>"

# Database setup
DATABASE_URL = "sqlite:///d:/FoundersCompass/founders_chat_prototype/chat_history.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database (create tables)"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def log_conversation(session_id: str, user_msg: str, bot_response: str, sources: list = None):
    """Log a conversation turn to database"""
    db = SessionLocal()
    try:
        conv = Conversation(
            session_id=session_id,
            user_message=user_msg,
            bot_response=bot_response,
            sources=sources
        )
        db.add(conv)
        db.commit()
        return conv.id
    except Exception as e:
        db.rollback()
        print(f"Error logging conversation: {e}")
        return None
    finally:
        db.close()

def get_conversation_history(session_id: str, limit: int = 10):
    """Get recent conversation history for a session"""
    db = SessionLocal()
    try:
        conversations = db.query(Conversation).filter(
            Conversation.session_id == session_id
        ).order_by(Conversation.timestamp.desc()).limit(limit).all()
        return list(reversed(conversations))  # Return in chronological order
    finally:
        db.close()

def generate_session_id():
    """Generate a unique session ID"""
    return str(uuid.uuid4())

if __name__ == "__main__":
    # Initialize database
    init_db()
    print("Database ready!")
