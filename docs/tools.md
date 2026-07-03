# Tool reference

The China-Check MCP server exposes two tools. Both are free and read-only.

- **Server:** `https://www.china-check.com/api/mcp/mcp`
- **Transport:** MCP Streamable HTTP (`2025-06-18`)
- **Auth:** none

MCP tool results arrive wrapped in the standard content envelope — the JSON
payloads below are what you get inside `result.content[0].text` (a JSON string).
Some clients also surface a parsed `structuredContent`. All samples were captured
live with `language: "en"`.

---

## `search_chinese_company`

Search for a mainland-China (PRC) company by name, brand, website domain, phone
number, or Unified Social Credit Code. Hong Kong entities and individuals are
excluded.

### Input

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `query` | string | ✅ | 1–100 chars. Company name, brand, website domain, phone, or credit code. |
| `language` | string | — | ISO code for translated enum fields. Default `"en"`. |

### Output

```jsonc
{
  "companies": [
    {
      "companyId": "24416401",
      "nameZh": "华为技术有限公司",
      "nameTranslated": "华为技术有限公司",
      "registrationNo": "914403001922038216",
      "establishedAt": "1987-09-15",
      "legalPersonName": "赵明路",
      "regCapital": "CNY 41,141,131,820",
      "companyType": "Company",
      "base": "Guangdong"
    }
    // …more matches…
  ],
  "total": 5000
}
```

### Sample call → result

Request (arguments): `{ "query": "华为", "language": "en" }`

Returns a `companies[]` list (Huawei Technologies, Huawei Investment Holding,
Honor, HiSilicon, Huawei Cloud, …) with `total` reflecting the registry match
count. Pass a chosen `companyId` to `get_company_snapshot`.

> `total` can be large and capped (observed `5000`); paginate/iterate on the
> returned `companies[]` rather than treating `total` as an exact count.

---

## `get_company_snapshot`

Get a **free** official registration snapshot of one mainland-China company.
Accepts a `companyId` from `search_chinese_company`, **or** a `query` (the best
match is used).

### Input

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `companyId` | string | — | ≤ 64 chars. Id from `search_chinese_company`. Preferred. |
| `query` | string | — | ≤ 100 chars. Used when `companyId` is unknown; resolves best match. |
| `language` | string | — | ISO code for translated enum fields + deep-link locale. Default `"en"`. |

Provide **either** `companyId` (preferred, exact) **or** `query`.

### Output

```jsonc
{
  "company_id": "24416401",
  "snapshot": {
    "companyName": "华为技术有限公司",
    "legalRepresentative": "赵明路",
    "registrationStatus": "Active",
    "establishedDate": "1987-09-15",
    "registeredCapital": "CNY 41,141,131,820",
    "paidInCapital": "CNY 40,841,131,820",
    "creditCode": "914403001922038216",
    "registrationNumber": "440301103097413",
    "organizationCode": "19220382-1",
    "taxNumber": "914403001922038216",
    "companyType": "有限责任公司（法人独资）",
    "industry": "计算机、通信和其他电子设备制造业",
    "province": "Guangdong",
    "registeredAddress": "深圳市龙岗区坂田华为总部办公楼",
    "businessScope": "一般经营项目：程控交换机、传输设备……许可经营项目：增值电信业务经营。",
    "staffSize": "10000人以上",
    "approvedDate": "2026-07-01",
    "registrationAuthority": "深圳市市场监督管理局",
    "businessTerm": "",
    "formerNames": []
  },
  "report_options": [],
  "purchase_url": "",
  "disclaimer": "Free snapshot sourced from official Chinese registration data via ChinaCheck. Paid reports add risk, judicial, ownership and IP data, delivered as a translated PDF."
}
```

### Query-only path

Request (arguments): `{ "query": "阿里巴巴", "language": "en" }`

Resolves to `company_id: "59837300"` — 阿里巴巴（中国）有限公司 — and returns the
same snapshot shape. Use this when you don't want a separate search round-trip.

### Notes on `report_options` / `purchase_url` / `disclaimer`

- `report_options` and `purchase_url` point to **fuller paid** due-diligence
  reports (risk, litigation, ownership/UBO, IP) on the China-Check website. They
  may be **empty** when the paid catalog isn't exposed to the MCP surface — that
  is expected and does not affect the free snapshot.
- `disclaimer` states the data source and what paid reports add. Surface it when
  presenting results if your context calls for provenance.
