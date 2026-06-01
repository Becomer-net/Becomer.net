"""
Anthropic Claude + BECOMER — persistent memory across conversations.
pip install anthropic becomer
"""
import anthropic
from becomer import Client

claude = anthropic.Anthropic(api_key="sk-ant-your-key")


def chat(user_message: str, mem: Client) -> str:
    context = mem.recall(user_message)

    system = "You are a helpful assistant."
    if context:
        system += "\n\nWhat you remember about this user:\n" + "\n".join(f"- {m}" for m in context)

    response = claude.messages.create(
        model="claude-opus-4-8",
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    reply = response.content[0].text

    mem.store(f"User: {user_message}")
    mem.store(f"Assistant: {reply}")

    return reply


if __name__ == "__main__":
    # ── Single user ───────────────────────────────────────────────────────────
    mem = Client("bk-your-api-key")
    print(chat("I'm Aravind, I'm building an AI memory product", mem))
    print(chat("What should I focus on for launch?", mem))

    # ── Multi-tenant: one key per app, memories isolated per end-user ─────────
    mem_alice = Client("bk-your-api-key", user_id="alice-123")
    mem_bob   = Client("bk-your-api-key", user_id="bob-456")

    print(chat("I love Rust and systems programming", mem_alice))
    print(chat("I'm a data scientist, I use Python daily", mem_bob))
    # Alice and Bob have completely separate memory stores.
