import functools
import operator
from typing import Sequence, TypedDict, Annotated, List, Union, Any

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers.openai_functions import JsonOutputFunctionsParser
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import create_react_agent

# Define the Agent State
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next: str

def agent_node(state, agent, name):
    """Helper to run an agent node"""
    result = agent.invoke(state)
    # result is the final state of the agent's graph
    # We want to extract the last message (the answer)
    last_message = result["messages"][-1]
    return {"messages": [HumanMessage(content=last_message.content, name=name)]}

# --- Graph Construction ---
def build_graph(llm, retriever):
    """Builds the LangGraph with the provided LLM and Retriever"""
    
    # 1. Define Tools with the actual retriever
    @tool
    def legal_tool(query: str):
        """Search the Indian Companies Act, LLP Act, and legal precedents."""
        docs = retriever.invoke(query)
        return "\n\n".join([d.page_content for d in docs])

    @tool
    def financial_tool(query: str):
        """Search for tax laws, startup funding schemes, and financial regulations."""
        docs = retriever.invoke(query)
        return "\n\n".join([d.page_content for d in docs])

    # 2. Create Agents using LangGraph Prebuilt
    # Note: create_react_agent returns a CompiledGraph
    legal_agent = create_react_agent(
        llm, 
        tools=[legal_tool]
    )
    
    financial_agent = create_react_agent(
        llm, 
        tools=[financial_tool]
    )
    
    legal_node_func = functools.partial(agent_node, agent=legal_agent, name="Legal_Agent")
    financial_node_func = functools.partial(agent_node, agent=financial_agent, name="Financial_Agent")
    
    # 3. Create Supervisor
    supervisor_chain = (
        ChatPromptTemplate.from_messages([
            ("system", "You are a supervisor. You must decide which agent to call next: 'Legal_Agent' or 'Financial_Agent'. If the query is answered or general, reply 'FINISH'.\n\nRespond in JSON: {{'next': 'AGENT_NAME'}}"),
            MessagesPlaceholder(variable_name="messages"),
        ])
        | llm
        | (lambda x: {"next": "Legal_Agent" if "legal" in x.content.lower() or "act" in x.content.lower() else "Financial_Agent" if "tax" in x.content.lower() or "fund" in x.content.lower() else "FINISH"}) 
    )
    
    # 4. Define Graph
    workflow = StateGraph(AgentState)
    
    workflow.add_node("Supervisor", supervisor_chain)
    workflow.add_node("Legal_Agent", legal_node_func)
    workflow.add_node("Financial_Agent", financial_node_func)
    
    workflow.add_edge("Legal_Agent", "Supervisor")
    workflow.add_edge("Financial_Agent", "Supervisor")
    
    workflow.set_entry_point("Supervisor")
    
    workflow.add_conditional_edges(
        "Supervisor",
        lambda x: x["next"],
        {
            "Legal_Agent": "Legal_Agent",
            "Financial_Agent": "Financial_Agent",
            "FINISH": END
        }
    )
    
    return workflow.compile()

class SimpleState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    context: str
    question: str
    documents: List[Any]

def build_simple_graph(llm, retriever):
    """Builds a simple RAG graph without tools/agents"""
    
    # Simple RAG Chain
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant for Indian startup founders. Answer the question based on the provided context.\n\nContext:\n{context}"),
        ("human", "{question}")
    ])
    
    def retrieve(state):
        last_message = state["messages"][-1]
        question = last_message.content
        docs = retriever.invoke(question)
        context = "\n\n".join([d.page_content for d in docs])
        return {"context": context, "question": question, "documents": docs}
        
    def generate(state):
        chain = prompt | llm
        response = chain.invoke({"context": state["context"], "question": state["question"]})
        return {"messages": [response]}

    # Define Graph
    workflow = StateGraph(SimpleState)
    
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate)
    
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    
    return workflow.compile()
