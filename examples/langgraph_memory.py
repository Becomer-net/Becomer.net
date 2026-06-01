"""
LangGraph + BECOMER — persistent memory across graph execution runs.
pip install langgraph langchain-openai becomer
"""
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from becomer import Client


class AgentState(TypedDict):
    message: str
    context: list
    response: str
    api_key: str
    user_id: Optional[str]


def recall_node(state: AgentState) -> AgentState:
    """Load relevant memories before the LLM runs."""
    mem = Client(state["api_key"], user_id=state.get("user_id"))
    context = mem.recall(state["message"], top_k=5)
    return {**state, "context": context}


def llm_node(state: AgentState) -> AgentState:
    """Run the LLM with memory-injected context."""
    llm = ChatOpenAI(model="gpt-4o")

    system = "You are a helpful assistant."
    if state["context"]:
        system += "\n\nWhat you know about this user:\n" + "\n".join(
            f"- {m}" for m in state["context"]
        )

    response = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=state["message"]),
    ])
    return {**state, "response": response.content}


def store_node(state: AgentState) -> AgentState:
    """Persist the exchange for future sessions."""
    mem = Client(state["api_key"], user_id=state.get("user_id"))
    mem.store(f"User: {state['message']}")
    mem.store(f"Assistant: {state['response'][:300]}")
    return state


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    graph.add_node("recall", recall_node)
    graph.add_node("llm", llm_node)
    graph.add_node("store", store_node)

    graph.set_entry_point("recall")
    graph.add_edge("recall", "llm")
    graph.add_edge("llm", "store")
    graph.add_edge("store", END)

    return graph.compile()


def chat(message: str, api_key: str, user_id: Optional[str] = None) -> str:
    app = build_graph()
    result = app.invoke({
        "message": message,
        "context": [],
        "response": "",
        "api_key": api_key,
        "user_id": user_id,
    })
    return result["response"]


if __name__ == "__main__":
    # Single user
    print(chat("My name is Sarah and I work at Stripe", api_key="bk-your-api-key"))
    print(chat("What do you know about me?", api_key="bk-your-api-key"))

    # Multi-tenant: isolated memory per end-user
    print(chat("I love Rust", api_key="bk-your-api-key", user_id="alice-123"))
    print(chat("I prefer Go", api_key="bk-your-api-key", user_id="bob-456"))
    # Alice and Bob have completely separate memory stores.
