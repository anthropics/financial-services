# Connectors

This plugin connects to the **TrustCheck by RecoupIQ MCP Server** (`https://recoup-iq.tech/mcp/free`), which serves six keyless read-only UK corporate statutory tools over Streamable HTTP.

## Keyless MCP Tools (`https://recoup-iq.tech/mcp/free`)

| Tool | Description |
|------|-------------|
| `company_status` | Latest status, formation date, SIC codes, accounts and confirmation statement due dates, Gazette insolvency flag, and disqualified director flag for one 8-character UK company number. |
| `company_status_batch` | Same dated register facts for up to 25 UK company numbers in one request. |
| `check_company_seal` | ES256 signed credential hash and verification endpoint for a UK company's official snapshot. |
| `sector_payment_days` | Median days to pay invoices by 2-digit UK SIC division from large-company statutory reports. |
| `sector_staff_change` | Share of companies in a UK SIC division with rising, falling, or flat headcount across two filed years. |
| `company_counts` | New formations and active companies by UK postcode area and sector. |

## Extended Paid Agent Parts (`https://recoup-iq.tech/mcp` and `/api/v1/agent/:part`)

Agents with a RecoupIQ API key or prepaid USD credit (`https://recoup-iq.tech/api/v1/agent/credit?topup=T5`) can also inspect per-part endpoints (`P1` name search, `P3` Gazette insolvency, `P5` secured charges, `P6` reported payment days, `P11` director bans, `P15` board churn, `C3` filing history, `C4` UK public contracts, `A39` ultimate parent LEI) listed in `https://recoup-iq.tech/agents.json`.
