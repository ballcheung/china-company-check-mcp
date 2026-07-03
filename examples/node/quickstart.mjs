// China-Check MCP quickstart using the official TypeScript/JS SDK.
//
//   npm install
//   node quickstart.mjs
//
// Connects to the free, no-auth China-Check MCP server over Streamable HTTP,
// searches for a company, then fetches its registration snapshot.

import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

const ENDPOINT = "https://www.china-check.com/api/mcp/mcp";

// Extract the JSON payload from an MCP tool result.
function payload(result) {
  if (result.structuredContent) return result.structuredContent;
  const text = result.content?.find((b) => b.type === "text")?.text;
  return JSON.parse(text);
}

async function main() {
  const client = new Client({ name: "china-check-example", version: "1.0.0" });
  await client.connect(new StreamableHTTPClientTransport(new URL(ENDPOINT)));

  const tools = await client.listTools();
  console.log("tools:", tools.tools.map((t) => t.name));

  // 1) search
  const hits = payload(
    await client.callTool({
      name: "search_chinese_company",
      arguments: { query: "华为", language: "en" },
    })
  );
  console.log(`\nmatches: ${hits.companies.length} (total=${hits.total})`);
  const top = hits.companies[0];
  console.log("top:", top.nameZh, "->", top.companyId);

  // 2) snapshot by companyId
  const snap = payload(
    await client.callTool({
      name: "get_company_snapshot",
      arguments: { companyId: top.companyId, language: "en" },
    })
  );
  const s = snap.snapshot;
  console.log("\n--- snapshot ---");
  console.log("name:   ", s.companyName);
  console.log("status: ", s.registrationStatus);
  console.log("legal:  ", s.legalRepresentative);
  console.log("capital:", s.registeredCapital, "/ paid", s.paidInCapital);
  console.log("USCC:   ", s.creditCode);
  console.log("address:", s.registeredAddress);

  // 3) snapshot by query only (best match)
  const snap2 = payload(
    await client.callTool({
      name: "get_company_snapshot",
      arguments: { query: "阿里巴巴", language: "en" },
    })
  );
  console.log("\nquery-only ->", snap2.company_id, snap2.snapshot.companyName);

  await client.close();
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
