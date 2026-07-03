# Claude Code & Claude Desktop

The China-Check MCP server is a remote **Streamable HTTP** server with **no auth**.

- URL: `https://www.china-check.com/api/mcp/mcp`

## Claude Code (CLI)

Add the server:

```bash
claude mcp add --transport http china-check https://www.china-check.com/api/mcp/mcp
```

List servers / confirm the tools loaded:

```bash
claude mcp list
```

You should see `china-check` exposing `search_chinese_company` and
`get_company_snapshot`. Remove it any time with:

```bash
claude mcp remove china-check
```

### Scope (optional)

By default the server is added to your user config. To share it with a repo,
add it at project scope so it lands in `.mcp.json`:

```bash
claude mcp add --transport http --scope project china-check https://www.china-check.com/api/mcp/mcp
```

Then try:

> "Use china-check to look up 比亚迪 and summarize its registration snapshot."

## Claude Desktop

Claude Desktop reaches remote MCP servers through the
[`mcp-remote`](https://www.npmjs.com/package/mcp-remote) stdio bridge (requires
Node.js for `npx`).

1. Settings → Developer → **Edit Config** (opens `claude_desktop_config.json`).
2. Merge in (or copy `config/claude_desktop_config.json` from this repo):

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

3. Fully quit and reopen Claude Desktop. The 🔌 tools indicator should list the
   two China-Check tools.

### Troubleshooting

- **Tools don't appear:** ensure Node.js is installed (`node -v`), then restart
  Claude Desktop. First run of `npx -y mcp-remote` downloads the bridge.
- **Corporate proxy / TLS:** `mcp-remote` honors standard `HTTPS_PROXY` env vars.
- **Native remote support:** if your Claude Desktop build supports adding remote
  MCP servers by URL directly (Connectors), you can use the URL without the
  `mcp-remote` bridge.
