"""
AutoGen + BECOMER — persistent memory for multi-agent conversations.
pip install pyautogen becomer
"""
import autogen
from becomer import Client
from typing import Optional


def make_agents_with_memory(api_key: str, user_id: Optional[str] = None):
    """
    Returns configured AutoGen agents with BECOMER memory injected into
    the system prompt. Pass user_id for per-user isolation in multi-tenant apps.
    """
    mem = Client(api_key, user_id=user_id)
    return mem, autogen.config_list_from_json


def chat_with_memory(
    message: str,
    api_key: str,
    openai_api_key: str,
    user_id: Optional[str] = None,
) -> str:
    mem = Client(api_key, user_id=user_id)

    # 1. Recall relevant context before the conversation
    context = mem.recall(message, top_k=5)
    context_str = "\n".join(f"- {m}" for m in context) if context else ""

    system_message = "You are a helpful AI assistant."
    if context_str:
        system_message += f"\n\nWhat you know about this user:\n{context_str}"

    config_list = [{"model": "gpt-4o", "api_key": openai_api_key}]

    assistant = autogen.AssistantAgent(
        name="assistant",
        llm_config={"config_list": config_list},
        system_message=system_message,
    )

    user_proxy = autogen.UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=1,
        code_execution_config=False,
    )

    # 2. Run the conversation
    user_proxy.initiate_chat(assistant, message=message)
    reply = user_proxy.last_message()["content"]

    # 3. Store the exchange for future sessions
    mem.store(f"User: {message}")
    mem.store(f"Assistant: {reply[:300]}")

    return reply


if __name__ == "__main__":
    # Single user
    reply = chat_with_memory(
        message="I'm building a SaaS product — what should I focus on for launch?",
        api_key="bk-your-api-key",
        openai_api_key="sk-your-openai-key",
    )
    print(reply)

    # Multi-tenant: isolated memory per end-user
    # reply_alice = chat_with_memory("...", api_key="bk-your-api-key",
    #                                openai_api_key="sk-...", user_id="alice-123")
