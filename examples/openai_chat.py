"""
OpenAI + BECOMER — persistent memory across conversations.
pip install openai becomer
"""
import openai
from becomer import Client

openai_client = openai.OpenAI(api_key="sk-your-openai-key")


def chat(user_message: str, mem: Client) -> str:
    context = mem.recall(user_message)

    system = "You are a helpful assistant."
    if context:
        system += "\n\nWhat you remember about this user:\n" + "\n".join(f"- {m}" for m in context)

    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_message},
        ]
    )
    reply = response.choices[0].message.content

    mem.store(f"User: {user_message}")
    mem.store(f"Assistant: {reply}")

    return reply


if __name__ == "__main__":
    # ── Single user ───────────────────────────────────────────────────────────
    mem = Client("bk-your-api-key")
    print(chat("My name is Sarah and I'm building a payments dashboard", mem))
    print(chat("What stack should I use?", mem))

    # ── Multi-tenant: one key per app, memories isolated per end-user ─────────
    mem_alice = Client("bk-your-api-key", user_id="alice-123")
    mem_bob   = Client("bk-your-api-key", user_id="bob-456")

    print(chat("I prefer functional programming", mem_alice))
    print(chat("I prefer OOP and Java", mem_bob))
    # Alice and Bob have completely separate memory stores.
