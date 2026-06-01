import urllib.request
import urllib.error
import json
from typing import Optional

BASE_URL = "https://becomer.net"


class BecomerError(Exception):
    pass


class Client:
    def __init__(self, api_key: str, user_id: Optional[str] = None, base_url: str = BASE_URL):
        if not api_key:
            raise BecomerError("api_key is required")
        self._key = api_key
        self._user_id = user_id or None
        self._base = base_url.rstrip("/")

    def _request(self, method: str, path: str, body: Optional[dict] = None) -> dict:
        url = self._base + path
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self._key}",
                "Content-Type": "application/json",
            },
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            raise BecomerError(f"HTTP {e.code}: {e.read().decode()}") from e
        except Exception as e:
            raise BecomerError(str(e)) from e

    def _body(self, base: dict, user_id: Optional[str] = None) -> dict:
        uid = user_id or self._user_id
        if uid:
            return {**base, "user_id": uid}
        return base

    def store(self, content: str, user_id: Optional[str] = None) -> dict:
        """Store a memory. Pass user_id to namespace under a sub-user."""
        return self._request("POST", "/v1/store", self._body({"content": content}, user_id))

    def recall(self, query: str, top_k: int = 5, user_id: Optional[str] = None) -> list:
        """Recall relevant memories for a query."""
        result = self._request("POST", "/v1/recall", self._body({"query": query, "top_k": top_k}, user_id))
        return result.get("memories", [])

    def forget(self, user_id: Optional[str] = None) -> dict:
        """Delete all memories. Pass user_id to wipe only that sub-user's memories."""
        return self._request("POST", "/v1/forget", self._body({"forget_all": True}, user_id))

    def sync(self, user_id: Optional[str] = None) -> dict:
        """Consolidate working memory into long-term storage."""
        return self._request("POST", "/v1/sync", self._body({}, user_id))
