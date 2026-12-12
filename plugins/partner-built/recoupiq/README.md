# TrustCheck by RecoupIQ UK Statutory Diligence Plugin

Check UK private companies, suppliers, acquisition targets, and UK subsidiaries of listed issuers using dated public facts from Companies House and The Gazette.

## What This Plugin Does

This plugin connects to RecoupIQ's keyless Streamable HTTP MCP server (`https://recoup-iq.tech/mcp/free`) and exposes six read-only statutory tools with zero signup or API key required:

- `company_status`: Status, formation date, SIC codes, overdue accounts or confirmation statement, insolvency notice flag, and director ban flag for one UK company.
- `company_status_batch`: Up to 25 UK Companies House numbers in a single call.
- `check_company_seal`: ES256 signed trust credential and verification links for one UK company's official record.
- `sector_payment_days`: Median days to pay by 2-digit UK SIC division from statutory payment-practice filings.
- `sector_staff_change`: Annual staff growth or contraction share by UK SIC division.
- `company_counts`: Company births and active counts by UK postcode area and sector.

For deeper statutory parts (filing history `C3`, Gazette insolvency detail `P3`, secured charges `P5`, director disqualifications `P11`, public contract awards `C4`, statutory payment days `P6`, and GLEIF ultimate parent LEI links `A39`), prepaid agent credit (`USD 5` / `USD 20` via Stripe Machine Payments) is available at `https://recoup-iq.tech/agents.json`.

All records are dated public facts to verify, never investment, credit, or legal advice. On listed UK share issuers, RecoupIQ provides dated statutory facts only, with no score or band.

See [CONNECTORS.md](CONNECTORS.md) for the complete tool reference.
