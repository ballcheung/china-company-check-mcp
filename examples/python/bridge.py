"""Zero-SDK China-Check bridge — raw MCP Streamable HTTP over `httpx`.

    pip install httpx

Exposes two plain functions any agent framework can register as tools:

    search_chinese_company(query, language="en") -> dict
    get_company_snapshot(companyId=None, query=None, language="en") -> dict

Both return the parsed JSON payload documented in ../../docs/tools.md.

Use this when your runtime can't (or won't) run an MCP client. It implements the
`initialize -> notifications/initialized -> tools/call` handshake, carries the
`Mcp-Session-Id`, and parses either JSON or SSE (`text/event-stream`) responses.
For most apps the official `mcp` SDK (see quickstart.py) is simpler; this is the
dependency-light fallback.
"""

from __future__ import annotations

import json
from typing import Any, Optional

import httpx

URL = "https://www.china-check.com/api/mcp/mcp"
PROTOCOL_VERSION = "2025-06-18"
_ACCEPT = "application/json, text/event-stream"


class ChinaCheckClient:
    def __init__(self, url: str = URL, timeout: float = 30.0) -> None:
        self._url = url
        self._http = httpx.Client(timeout=timeout)
        self._session_id: Optional[str] = None
        self._protocol_version: str = PROTOCOL_VERSION
        self._next_id = 0
        self._initialized = False

    # --- low level ---------------------------------------------------------

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json", "Accept": _ACCEPT}
        if self._session_id:
            h["Mcp-Session-Id"] = self._session_id
            h["MCP-Protocol-Version"] = self._protocol_version
        return h

    def _rpc_id(self) -> int:
        self._next_id += 1
        return self._next_id

    @staticmethod
    def _parse_body(resp: httpx.Response) -> list[dict[str, Any]]:
        """Return the JSON-RPC messages in a response (JSON or SSE)."""
        ctype = resp.headers.get("content-type", "")
        if "text/event-stream" in ctype:
            messages = []
            for line in resp.text.splitlines():
                line = line.strip()
                if line.startswith("data:"):
                    data = line[len("data:"):].strip()
                    if data and data != "[DONE]":
                        try:
                            messages.append(json.loads(data))
                        except json.JSONDecodeError:
                            pass
            return messages
        if not resp.text.strip():
            return []
        return [resp.json()]

    def _request(self, method: str, params: Optional[dict] = None) -> dict[str, Any]:
        rid = self._rpc_id()
        body = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            body["params"] = params
        resp = self._http.post(self._url, headers=self._headers(), json=body)
        # Capture / refresh the session id from the initialize response.
        sid = resp.headers.get("mcp-session-id") or resp.headers.get("Mcp-Session-Id")
        if sid:
            self._session_id = sid
        resp.raise_for_status()
        for msg in self._parse_body(resp):
            if msg.get("id") == rid:
                if "error" in msg:
                    raise RuntimeError(f"MCP error for {method}: {msg['error']}")
                return msg.get("result", {})
        raise RuntimeError(f"no JSON-RPC response with id={rid} for {method}")

    def _notify(self, method: str, params: Optional[dict] = None) -> None:
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        resp = self._http.post(self._url, headers=self._headers(), json=body)
        resp.raise_for_status()

    # --- handshake ---------------------------------------------------------

    def ensure_initialized(self) -> None:
        if self._initialized:
            return
        result = self._request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "china-check-bridge", "version": "1.0.0"},
            },
        )
        self._protocol_version = result.get("protocolVersion", PROTOCOL_VERSION)
        self._notify("notifications/initialized")
        self._initialized = True

    # --- tools -------------------------------------------------------------

    def call_tool(self, name: str, arguments: dict) -> dict[str, Any]:
        self.ensure_initialized()
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        # Prefer structuredContent; fall back to the first text content block.
        if isinstance(result.get("structuredContent"), (dict, list)):
            return result["structuredContent"]
        for block in result.get("content", []):
            if block.get("type") == "text":
                return json.loads(block["text"])
        return result

    def close(self) -> None:
        self._http.close()


# --- module-level convenience (shared client) ------------------------------

_client: Optional[ChinaCheckClient] = None


def _shared() -> ChinaCheckClient:
    global _client
    if _client is None:
        _client = ChinaCheckClient()
    return _client


def search_chinese_company(query: str, language: str = "en") -> dict[str, Any]:
    return _shared().call_tool(
        "search_chinese_company", {"query": query, "language": language}
    )


def get_company_snapshot(
    companyId: Optional[str] = None,
    query: Optional[str] = None,
    language: str = "en",
) -> dict[str, Any]:
    if not companyId and not query:
        raise ValueError("provide companyId or query")
    args: dict[str, Any] = {"language": language}
    if companyId:
        args["companyId"] = companyId
    if query:
        args["query"] = query
    return _shared().call_tool("get_company_snapshot", args)


if __name__ == "__main__":
    hits = search_chinese_company("华为", language="en")
    print("matches:", len(hits["companies"]), "total:", hits["total"])
    cid = hits["companies"][0]["companyId"]
    snap = get_company_snapshot(companyId=cid, language="en")
    s = snap["snapshot"]
    print(s["companyName"], "|", s["registrationStatus"], "|", s["creditCode"])
