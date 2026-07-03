# Changelog

All notable changes to this project are documented here.
This project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-07-03

### Added
- Initial release of the China-Check Skill / MCP integration kit.
- `SKILL.md` — Anthropic Agent Skill describing when and how to use the tools.
- Documentation for both tools (`search_chinese_company`, `get_company_snapshot`)
  with verbatim sample I/O and a full field reference.
- Per-agent integration guides: Claude Code, Claude Desktop, Cursor/Windsurf,
  OpenClaw, Hermes / function-calling models, and generic MCP clients.
- JSON Schemas and an OpenAI `tools[]` bundle for function-calling agents.
- Runnable examples: Python (official MCP SDK + zero-dependency `httpx` bridge),
  Node (official MCP SDK), and raw `curl` JSON-RPC.
- Ready-to-paste `config/mcp.json` and `config/claude_desktop_config.json`.

### Server facts at release
- Endpoint: `https://www.china-check.com/api/mcp/mcp`
- Transport: MCP Streamable HTTP (`2025-06-18`)
- Auth: none (free lookups)
