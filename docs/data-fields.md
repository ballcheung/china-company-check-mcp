# Data field reference

Every field returned by the two tools, with meaning and interpretation notes.
Values that are Chinese proper nouns (company/person names, addresses, business
scope) are returned as registered; enum-like fields (status, type, province) are
translated per the `language` argument.

## `search_chinese_company` → `companies[]`

| Field | Type | Meaning | Notes |
|-------|------|---------|-------|
| `companyId` | string | Stable internal id | Pass to `get_company_snapshot` for an exact lookup. |
| `nameZh` | string | Registered Chinese name | The legal name as filed. |
| `nameTranslated` | string | Translated name | May equal `nameZh` when no translation is applied. |
| `registrationNo` | string | Registration / Unified Social Credit Code | 18-char USCC for most modern entities. |
| `establishedAt` | string | Establishment date | `YYYY-MM-DD`. |
| `legalPersonName` | string | Legal representative | The person legally representing the entity. |
| `regCapital` | string | Registered (subscribed) capital | e.g. `CNY 41,141,131,820`. Currency prefix included. |
| `companyType` | string | Entity type | Translated enum (e.g. "Company"). |
| `base` | string | Province / region | Registration locality. |

Top level also returns `total` — the registry match count (can be large/capped).

## `get_company_snapshot` → top level

| Field | Type | Meaning |
|-------|------|---------|
| `company_id` | string | The resolved company id (echoes input or the best match for a `query`). |
| `snapshot` | object | Registration fields (below). |
| `report_options` | array | Paid report options on the website; may be empty. |
| `purchase_url` | string | Link to buy fuller paid reports; may be empty. |
| `disclaimer` | string | Data-source provenance + what paid reports add. |

## `get_company_snapshot` → `snapshot{}`

| Field | Type | Meaning | Interpretation |
|-------|------|---------|----------------|
| `companyName` | string | Registered legal name | — |
| `legalRepresentative` | string | Legal representative | Primary responsible person of record. |
| `registrationStatus` | string | Status | **Most decision-relevant field.** e.g. Active / Revoked / Cancelled / Moved-out. Translated. |
| `establishedDate` | string | Establishment date | `YYYY-MM-DD`. Company age is a trust signal. |
| `registeredCapital` | string | Subscribed capital | What owners *pledged*, not cash on hand. |
| `paidInCapital` | string | Paid-in capital | What was actually contributed. Compare with registered. |
| `creditCode` | string | Unified Social Credit Code (USCC) | The entity's unique national id. Quote verbatim. |
| `registrationNumber` | string | Legacy registration number | Pre-USCC identifier; may be present for older entities. |
| `organizationCode` | string | Organization code | Legacy org code. |
| `taxNumber` | string | Tax registration number | Often equals the USCC. |
| `companyType` | string | Entity type | e.g. 有限责任公司（法人独资）. |
| `industry` | string | Industry classification | National industry category. |
| `province` | string | Province / region | Translated. |
| `registeredAddress` | string | Registered address | The address of record; may differ from operating site. |
| `businessScope` | string | Licensed business scope | What the entity is *permitted* to do — not proof of activity. Often long. |
| `staffSize` | string | Staff size band | e.g. "10000人以上" / a numeric band. |
| `approvedDate` | string | Last approval / update date | Date the registration record was last approved. |
| `registrationAuthority` | string | Registering authority | The market-supervision bureau of record. |
| `businessTerm` | string | Business term / validity period | May be empty (indefinite) or a date range. |
| `formerNames` | string[] | Prior registered names | Empty when the entity never renamed. |

## Vetting cheatsheet

- **Alive?** Check `registrationStatus` first. Anything other than Active warrants caution.
- **Who's responsible?** `legalRepresentative`.
- **Real substance?** Compare `registeredCapital` vs `paidInCapital`; consider `establishedDate` and `staffSize`.
- **Unique id for cross-checks?** `creditCode` (USCC).
- **Allowed to do the thing?** `businessScope` — licensed activities only.
- **Need risk/lawsuits/ownership/IP?** Beyond this free snapshot — see `purchase_url` or china-check.com.
