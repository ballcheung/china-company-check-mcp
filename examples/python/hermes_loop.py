"""Runnable skeleton: wire China-Check into a function-calling agent loop.

This shows the *harness* side — advertising the tools and dispatching calls to
China-Check via the zero-SDK bridge. Plug your own model inference into
`model_generate()` (Hermes, an OpenAI-compatible endpoint, a local llama.cpp
server, etc.). No secrets, no auth.

    pip install httpx
"""

import json

from bridge import get_company_snapshot, search_chinese_company

# 1) Tool definitions handed to the model (OpenAI tools[] format).
with open("../../schemas/openai-tools.json", encoding="utf-8") as f:
    TOOLS = json.load(f)

# 2) Dispatch table mapping tool name -> callable.
DISPATCH = {
    "search_chinese_company": lambda a: search_chinese_company(**a),
    "get_company_snapshot": lambda a: get_company_snapshot(**a),
}


def run_tool(name: str, arguments: dict) -> dict:
    if name not in DISPATCH:
        raise ValueError(f"unknown tool: {name}")
    return DISPATCH[name](arguments)


def model_generate(messages, tools):
    """Replace with your inference call.

    Must return either:
      - {"tool_calls": [{"name": str, "arguments": dict}, ...]}, or
      - {"content": str} for a final natural-language answer.
    """
    raise NotImplementedError("plug in your model here")


def chat(user_message: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "You verify mainland-China companies using the china-check tools. "
                "Search by name first, then fetch the snapshot by companyId. Lead "
                "with registration status, legal representative, capital, and USCC. "
                "Mainland China only."
            ),
        },
        {"role": "user", "content": user_message},
    ]

    while True:
        reply = model_generate(messages, TOOLS)
        calls = reply.get("tool_calls")
        if not calls:
            return reply.get("content", "")

        messages.append({"role": "assistant", "tool_calls": calls})
        for c in calls:
            try:
                result = run_tool(c["name"], c["arguments"])
                content = json.dumps(result, ensure_ascii=False)
            except Exception as e:  # surface tool errors back to the model
                content = json.dumps({"error": str(e)})
            messages.append({"role": "tool", "name": c["name"], "content": content})


if __name__ == "__main__":
    # Demo without a model: exercise the tools directly.
    hits = run_tool("search_chinese_company", {"query": "宁德时代", "language": "en"})
    cid = hits["companies"][0]["companyId"]
    snap = run_tool("get_company_snapshot", {"companyId": cid, "language": "en"})
    print(json.dumps(snap["snapshot"], ensure_ascii=False, indent=2))
