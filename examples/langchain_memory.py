"""
LangChain + BECOMER — drop-in persistent memory for ConversationChain.
pip install langchain langchain-openai becomer
"""
from langchain.memory import BaseMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
from becomer import Client
from pydantic import Field
from typing import Optional


class BecomerMemory(BaseMemory):
    client: object = Field(default=None)
    memory_key: str = "history"

    def __init__(self, api_key: str, user_id: Optional[str] = None, **kwargs):
        super().__init__(**kwargs)
        self.client = Client(api_key, user_id=user_id)

    @property
    def memory_variables(self):
        return [self.memory_key]

    def load_memory_variables(self, inputs):
        query = inputs.get("input", "")
        memories = self.client.recall(query)
        return {self.memory_key: "\n".join(memories) if memories else ""}

    def save_context(self, inputs, outputs):
        self.client.store(f"User: {inputs.get('input', '')}")
        self.client.store(f"Assistant: {outputs.get('output', '')}")

    def clear(self):
        self.client.forget()


if __name__ == "__main__":
    # ── Single user ───────────────────────────────────────────────────────────
    chain = ConversationChain(
        llm=ChatOpenAI(model="gpt-4o", api_key="sk-your-openai-key"),
        memory=BecomerMemory(api_key="bk-your-api-key"),
    )
    print(chain.predict(input="My name is Sarah and I work at Stripe"))
    print(chain.predict(input="What do you know about me?"))

    # ── Multi-tenant: per-user isolated memory under one master key ───────────
    chain_alice = ConversationChain(
        llm=ChatOpenAI(model="gpt-4o", api_key="sk-your-openai-key"),
        memory=BecomerMemory(api_key="bk-your-api-key", user_id="alice-123"),
    )
    chain_bob = ConversationChain(
        llm=ChatOpenAI(model="gpt-4o", api_key="sk-your-openai-key"),
        memory=BecomerMemory(api_key="bk-your-api-key", user_id="bob-456"),
    )
    # Alice and Bob have completely separate memory stores.
