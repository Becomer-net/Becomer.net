"""
Quickstart — store and recall memories.
Get your free API key at https://becomer.net
"""
from becomer import Client

# ── Single user ───────────────────────────────────────────────────────────────
mem = Client("bk-your-api-key")

mem.store("My name is Sarah and I work at Stripe")
mem.store("I prefer concise answers and I use Python 3.12")
mem.store("Currently building a payments dashboard in React")

results = mem.recall("who is the user?")
for m in results:
    print(m)
# → My name is Sarah and I work at Stripe
# → I prefer concise answers and I use Python 3.12
# → Currently building a payments dashboard in React


# ── Multi-tenant (one key, many users) ───────────────────────────────────────
# Pass user_id to isolate memories per end-user under one master key.

mem_alice = Client("bk-your-api-key", user_id="alice-123")
mem_alice.store("Alice prefers TypeScript and works at Google")

mem_bob = Client("bk-your-api-key", user_id="bob-456")
mem_bob.store("Bob prefers Python and is a freelancer")

print(mem_alice.recall("work preferences"))  # → Alice's memories only
print(mem_bob.recall("work preferences"))    # → Bob's memories only

# Or override per-call:
mem = Client("bk-your-api-key")
mem.store("Charlie loves Rust", user_id="charlie-789")
print(mem.recall("languages", user_id="charlie-789"))
