from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

llm = ChatOllama(model="founders-compass:latest", temperature=0)

try:
    agent = create_react_agent(llm, tools=[add])
    print("Agent created successfully.")
    response = agent.invoke({"messages": [("human", "What is 2 + 2?")]})
    print("Response:", response["messages"][-1].content)
except Exception as e:
    print(f"Error: {e}")
