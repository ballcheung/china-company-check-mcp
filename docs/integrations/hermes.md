# Hermes & other function-calling models

Hermes (Nous Research) and most tool-calling LLMs don't speak MCP directly —
they *emit* tool calls that your harness executes. To use China-Check, give the
model the two function definitions and route its calls to the MCP endpoint.

- URL: `https://www.china-check.com/api/mcp/mcp` (no auth)
- Tool definitions (OpenAI `tools[]` format): [`../../schemas/openai-tools.json`](../../schemas/openai-tools.json)
- Bridge that turns each tool call into a JSON-RPC request: [`../../examples/python/bridge.py`](../../examples/python/bridge.py)

## 1. Advertise the tools to the model

Hermes uses a `<tools>` system-prompt convention (JSON Schemas), and returns
calls as `<tool_call>{"name": ..., "arguments": ...}</tool_call>`. Load the two
schemas into your prompt template:

```python
import json
tools = json.load(open("schemas/openai-tools.json"))
tool_specs = [t["function"] for t in tools]      # name / description / parameters
system_prompt = HERMES_TEMPLATE.format(tools=json.dumps(tool_specs, ensure_ascii=False))
```

For OpenAI-compatible endpoints, pass `schemas/openai-tools.json` straight to the
`tools=` parameter.

## 2. Dispatch tool calls to China-Check

```python
from bridge import search_chinese_company, get_company_snapshot

DISPATCH = {
    "search_chinese_company": lambda a: search_chinese_company(**a),
    "get_company_snapshot":  lambda a: get_company_snapshot(**a),
}

def run_tool(name: str, arguments: dict) -> dict:
    if name not in DISPATCH:
        raise ValueError(f"unknown tool: {name}")
    return DISPATCH[name](arguments)   # returns the parsed JSON payload
```

## 3. Full loop (pseudo-code, framework-agnostic)

```python
messages = [{"role": "system", "content": system_prompt},
            {"role": "user", "content": "Verify the supplier 华为技术有限公司."}]

while True:
    reply = model.generate(messages)              # your inference call
    calls = parse_tool_calls(reply)               # Hermes <tool_call> or OpenAI tool_calls
    if not calls:
        print(reply); break

    for c in calls:
        result = run_tool(c["name"], c["arguments"])
        messages.append({"role": "tool", "name": c["name"],
                         "content": json.dumps(result, ensure_ascii=False)})
```

## Guidance to put in the system prompt

- Prefer `search_chinese_company` first when the user gives a name/brand, then
  `get_company_snapshot` with a `companyId`. For a quick single lookup, call
  `get_company_snapshot` with `query` directly.
- Pass `language` matching the user's language.
- Lead answers with `registrationStatus`, `legalRepresentative`,
  `registeredCapital`/`paidInCapital`, `creditCode`, and `registeredAddress`.
- Mainland China only; HK/Macau/Taiwan and individuals are excluded.
- The snapshot is free and read-only; risk/lawsuit/ownership/IP data is only in
  the paid website reports (`purchase_url` when present).

See [`../../examples/python/hermes_loop.py`](../../examples/python/hermes_loop.py)
for a runnable skeleton.
