# Generic MCP client (any language)

China-Check is a standard MCP server over **Streamable HTTP** with **no auth**.
Any MCP-compliant client can connect.

- Endpoint: `https://www.china-check.com/api/mcp/mcp`
- Protocol: JSON-RPC 2.0 over HTTP (MCP `2025-06-18`)

## Handshake

1. **POST `initialize`** to the endpoint with headers
   `Content-Type: application/json` and
   `Accept: application/json, text/event-stream`.
   - The response includes an `Mcp-Session-Id` **header**. Capture it and send it
     as `Mcp-Session-Id` on every subsequent request.
   - The body may be a single JSON object **or** an SSE stream
     (`Content-Type: text/event-stream`) whose `data:` lines carry the JSON-RPC
     messages. Handle both.
2. **POST `notifications/initialized`** (a JSON-RPC notification, no `id`).
3. **POST `tools/list`** to discover tools, and **POST `tools/call`** to invoke.

## Example JSON-RPC messages

`initialize`:

```json
{"jsonrpc":"2.0","id":1,"method":"initialize",
 "params":{"protocolVersion":"2025-06-18","capabilities":{},
           "clientInfo":{"name":"my-client","version":"1.0.0"}}}
```

`notifications/initialized`:

```json
{"jsonrpc":"2.0","method":"notifications/initialized"}
```

`tools/call`:

```json
{"jsonrpc":"2.0","id":2,"method":"tools/call",
 "params":{"name":"search_chinese_company",
           "arguments":{"query":"华为","language":"en"}}}
```

## Reading results

A `tools/call` result wraps the payload in MCP content:

```json
{"jsonrpc":"2.0","id":2,
 "result":{"content":[{"type":"text","text":"{ \"companies\": [ ... ], \"total\": 5000 }"}]}}
```

Parse `result.content[0].text` as JSON to get the payload documented in
[`../tools.md`](../tools.md). Some servers also include a parsed
`result.structuredContent` — use it when present.

## Official SDKs

Skip the raw handshake with a maintained SDK:

- **Python:** `mcp` — `from mcp.client.streamable_http import streamablehttp_client`
- **TypeScript/JS:** `@modelcontextprotocol/sdk` — `StreamableHTTPClientTransport`

See [`../../examples/`](../../examples/) for runnable versions of both, plus a
zero-dependency Python bridge that implements the raw handshake above.
