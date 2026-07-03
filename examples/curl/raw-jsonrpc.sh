#!/usr/bin/env bash
# Raw MCP Streamable HTTP against China-Check with nothing but curl.
#
#   ./raw-jsonrpc.sh
#
# Sequence: initialize -> notifications/initialized -> tools/call.
# The session id comes back in the `Mcp-Session-Id` response header of the
# initialize call and must be echoed on every following request. Responses may
# be JSON or SSE (text/event-stream) depending on the server.

set -euo pipefail

URL="https://www.china-check.com/api/mcp/mcp"
ACCEPT="application/json, text/event-stream"

echo "== initialize =="
# -D - dumps response headers so we can grab the session id.
INIT_HEADERS="$(mktemp)"
curl -sS -D "$INIT_HEADERS" -o /dev/null -X POST "$URL" \
  -H "Content-Type: application/json" \
  -H "Accept: $ACCEPT" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl-demo","version":"1.0.0"}}}'

SESSION_ID="$(grep -i '^mcp-session-id:' "$INIT_HEADERS" | tr -d '\r' | awk '{print $2}')"
rm -f "$INIT_HEADERS"
echo "session: ${SESSION_ID:-<none>}"

AUTH_HEADERS=(-H "Content-Type: application/json" -H "Accept: $ACCEPT")
if [ -n "${SESSION_ID:-}" ]; then
  AUTH_HEADERS+=(-H "Mcp-Session-Id: $SESSION_ID" -H "MCP-Protocol-Version: 2025-06-18")
fi

echo
echo "== notifications/initialized =="
curl -sS -o /dev/null -w "http %{http_code}\n" -X POST "$URL" "${AUTH_HEADERS[@]}" \
  -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'

echo
echo "== tools/list =="
curl -sS -X POST "$URL" "${AUTH_HEADERS[@]}" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
echo

echo
echo "== tools/call: search_chinese_company =="
curl -sS -X POST "$URL" "${AUTH_HEADERS[@]}" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_chinese_company","arguments":{"query":"华为","language":"en"}}}'
echo

echo
echo "== tools/call: get_company_snapshot (query only) =="
curl -sS -X POST "$URL" "${AUTH_HEADERS[@]}" \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_company_snapshot","arguments":{"query":"阿里巴巴","language":"en"}}}'
echo

# Note: the JSON payload is inside result.content[0].text (a JSON string).
# If a response arrives as SSE, the JSON-RPC message is on a `data:` line.
