"""China-Check MCP quickstart using the official `mcp` Python SDK.

    pip install "mcp>=1.0"
    python quickstart.py

Connects to the free, no-auth China-Check MCP server over Streamable HTTP,
searches for a company, then fetches its registration snapshot.
"""

import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

URL = "https://www.china-check.com/api/mcp/mcp"


def payload(result):
    """Extract the JSON payload from an MCP tool result."""
    # Prefer parsed structuredContent when the server provides it.
    structured = getattr(result, "structuredContent", None)
    if structured:
        return structured
    # Otherwise parse the first text content block.
    return json.loads(result.content[0].text)


async def main():
    async with streamablehttp_client(URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Discover tools (optional).
            tools = await session.list_tools()
            print("tools:", [t.name for t in tools.tools])

            # 1) search
            hits = payload(
                await session.call_tool(
                    "search_chinese_company", {"query": "华为", "language": "en"}
                )
            )
            print(f"\nmatches: {len(hits['companies'])} (total={hits['total']})")
            top = hits["companies"][0]
            print("top:", top["nameZh"], "->", top["companyId"])

            # 2) snapshot by companyId
            snap = payload(
                await session.call_tool(
                    "get_company_snapshot",
                    {"companyId": top["companyId"], "language": "en"},
                )
            )
            s = snap["snapshot"]
            print("\n--- snapshot ---")
            print("name:   ", s["companyName"])
            print("status: ", s["registrationStatus"])
            print("legal:  ", s["legalRepresentative"])
            print("capital:", s["registeredCapital"], "/ paid", s["paidInCapital"])
            print("USCC:   ", s["creditCode"])
            print("address:", s["registeredAddress"])

            # 3) snapshot by query only (best match)
            snap2 = payload(
                await session.call_tool(
                    "get_company_snapshot", {"query": "阿里巴巴", "language": "en"}
                )
            )
            print("\nquery-only ->", snap2["company_id"], snap2["snapshot"]["companyName"])


if __name__ == "__main__":
    asyncio.run(main())
