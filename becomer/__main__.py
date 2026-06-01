"""
BECOMER MCP server — exposes store/recall/forget as MCP tools.

Usage in mcp.json:
  {
    "mcpServers": {
      "becomer": {
        "command": "python",
        "args": ["-m", "becomer"],
        "env": { "BECOMER_API_KEY": "YOUR_API_KEY" }
      }
    }
  }
"""
import os
import sys
import json

from .client import Client, BecomerError

TOOLS = [
    {
        "name": "store",
        "description": "Store a memory in BECOMER. Call this when you learn something worth remembering about the user.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "The memory to store."}
            },
            "required": ["content"],
        },
    },
    {
        "name": "recall",
        "description": "Recall relevant memories from BECOMER for a query.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to search for in memory."},
                "top_k": {"type": "integer", "description": "Number of memories to return (default 5).", "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "forget",
        "description": "Delete all memories stored under this API key.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def send(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def handle(msg: dict, client: Client) -> dict:
    method = msg.get("method", "")
    mid = msg.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "becomer", "version": "0.1.0"},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = msg["params"]["name"]
        args = msg["params"].get("arguments", {})
        try:
            if name == "store":
                result = client.store(args["content"])
                text = "Memory stored."
            elif name == "recall":
                memories = client.recall(args["query"], args.get("top_k", 5))
                text = "\n".join(f"- {m}" for m in memories) if memories else "No relevant memories found."
            elif name == "forget":
                client.forget()
                text = "All memories deleted."
            else:
                text = f"Unknown tool: {name}"
        except BecomerError as e:
            text = f"Error: {e}"

        return {
            "jsonrpc": "2.0", "id": mid,
            "result": {"content": [{"type": "text", "text": text}]},
        }

    return {"jsonrpc": "2.0", "id": mid, "result": {}}


def main() -> None:
    api_key = os.environ.get("BECOMER_API_KEY", "")
    if not api_key:
        sys.stderr.write("BECOMER_API_KEY environment variable not set\n")
        sys.exit(1)

    user_id = os.environ.get("BECOMER_USER_ID") or None
    client = Client(api_key, user_id=user_id)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            response = handle(msg, client)
            send(response)
        except Exception as e:
            sys.stderr.write(f"Error: {e}\n")


if __name__ == "__main__":
    main()
