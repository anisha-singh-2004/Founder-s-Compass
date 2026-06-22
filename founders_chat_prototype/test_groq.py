import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

# Load env from backend/.env
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, "backend", ".env")
load_dotenv(ENV_PATH, override=True)

def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama3-8b-8192")
    
    print(f"DEBUG: Using Model: '{model}'")
    
    if not api_key:
        print("Error: GROQ_API_KEY is missing.")
        return

    try:
        chat = ChatGroq(
            temperature=0,
            model_name=model,
            api_key=api_key
        )
        messages = [HumanMessage(content="Hello, is this working?")]
        response = chat.invoke(messages)
        print("Success!")
        print(f"Response: {response.content}")
    except Exception as e:
        with open("groq_error.txt", "w") as f:
            f.write(str(e))
        print(f"Error connecting to Groq: {e}")

if __name__ == "__main__":
    test_groq()
