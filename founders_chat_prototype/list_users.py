from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import User

DATABASE_URL = "sqlite:///d:/FoundersCompass/founders_chat_prototype/chat_history.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def list_users():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        print(f"Found {len(users)} users:")
        for u in users:
            print(f"- ID: {u.id}, Username: {u.username}, Created: {u.created_at}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    list_users()
