# OpenClaw & autonomous-agent runtimes

OpenClaw-style autonomous agents consume external capabilities as MCP servers or
as callable tools. China-Check works with either approach — it's a remote
Streamable-HTTP MCP server with **no auth**.

- URL: `https://www.china-check.com/api/mcp/mcp`
- Tools: `search_chinese_company`, `get_company_snapshot`

Configuration UIs and file locations vary between runtimes and versions, so the
two patterns below are written to adapt to whatever your build supports. If your
exact keys differ, the shape is the same: **register a remote HTTP MCP server at
the URL, no credentials.**

## Pattern A — native MCP server registration (preferred)

If your runtime can add MCP servers, register a Streamable-HTTP server:

```json
{
  "mcpServers": {
    "china-check": {
      "type": "http",
      "url": "https://www.china-check.com/api/mcp/mcp"
    }
  }
}
```

The runtime performs `initialize` → `tools/list` → `tools/call` for you and the
two tools become available to the agent. Nothing else to configure.

If the runtime only accepts **stdio** MCP servers, wrap the remote server with
the [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) bridge (needs
Node.js):

```json
{
  "mcpServers": {
    "china-check": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://www.china-check.com/api/mcp/mcp"]
    }
  }
}
```

## Pattern B — expose as plain tools (no MCP client in the runtime)

If the runtime calls Python/JS functions or OpenAI-style tools instead of MCP,
give the model the tool definitions in [`../../schemas/openai-tools.json`](../../schemas/openai-tools.json)
and route the calls through the bundled bridge, which talks raw JSON-RPC to the
endpoint with only `httpx`:

```python
from bridge import search_chinese_company, get_company_snapshot  # examples/python/bridge.py

hits = search_chinese_company("华为", language="en")
company_id = hits["companies"][0]["companyId"]
snap = get_company_snapshot(company_id=company_id, language="en")
print(snap["snapshot"]["registrationStatus"])
```

Register those two functions as the agent's tools and you're done — see
[`hermes.md`](hermes.md) for a full dispatch-loop example that applies to any
function-calling agent.

## Sanity check

Once connected, ask the agent:

> "Look up 宁德时代 with china-check and tell me its status, legal representative,
> and registered capital."

You should get a snapshot back with `registrationStatus`, `legalRepresentative`,
and `registeredCapital` populated.
