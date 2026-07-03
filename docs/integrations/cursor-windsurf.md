# Cursor / Windsurf / VS Code

These editors support remote MCP servers over Streamable HTTP. Use the URL with
no credentials.

- URL: `https://www.china-check.com/api/mcp/mcp`

## Cursor

Add to `.cursor/mcp.json` (project) or `~/.cursor/mcp.json` (global):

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

Open Settings → MCP to confirm the server is connected and the two tools are
listed. Enable them for the agent.

## Windsurf

Add the same server in Windsurf's MCP settings (Cascade → MCP servers → Add), or
edit `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "china-check": {
      "serverUrl": "https://www.china-check.com/api/mcp/mcp"
    }
  }
}
```

> Key name for the URL differs across versions (`serverUrl` vs `url`). If one
> doesn't connect, try the other, or use the `mcp-remote` fallback below.

## VS Code (MCP-enabled extensions)

Add to the workspace `.vscode/mcp.json` or user `mcp.json`:

```json
{
  "servers": {
    "china-check": {
      "type": "http",
      "url": "https://www.china-check.com/api/mcp/mcp"
    }
  }
}
```

## Fallback: stdio bridge for older clients

If a client only supports stdio MCP servers, proxy the remote server with
[`mcp-remote`](https://www.npmjs.com/package/mcp-remote) (needs Node.js):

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
