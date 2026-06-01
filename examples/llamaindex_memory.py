"""
LlamaIndex + BECOMER — persistent memory across query engine sessions.
pip install llama-index becomer
"""
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from becomer import Client
from typing import Optional


class BecomerMemoryMixin:
    """
    Mixin that injects BECOMER recall into any LlamaIndex query engine call
    and stores the exchange for future sessions.
    """

    def __init__(self, engine, api_key: str, user_id: Optional[str] = None):
        self.engine = engine
        self.mem = Client(api_key, user_id=user_id)

    def query(self, user_input: str) -> str:
        # 1. Load long-term context before querying
        context = self.mem.recall(user_input, top_k=5)
        if context:
            Settings.system_prompt = "What you know about this user:\n" + "\n".join(context)

        # 2. Run the query engine
        response = self.engine.query(user_input)

        # 3. Persist what was learned
        self.mem.store(f"User asked: {user_input}. Answer: {str(response)[:300]}")

        return str(response)


if __name__ == "__main__":
    # Build a simple index (replace with your own documents)
    # docs = SimpleDirectoryReader("./data").load_data()
    # index = VectorStoreIndex.from_documents(docs)
    # engine = index.as_query_engine()

    # Wrap with BECOMER memory
    # mem_engine = BecomerMemoryMixin(engine, api_key="bk-your-api-key")
    # print(mem_engine.query("What is the refund policy?"))
    # print(mem_engine.query("I asked about refunds last time — any updates?"))

    # Multi-tenant: one engine per user
    # mem_alice = BecomerMemoryMixin(engine, api_key="bk-your-api-key", user_id="alice-123")
    # mem_bob   = BecomerMemoryMixin(engine, api_key="bk-your-api-key", user_id="bob-456")
    pass
