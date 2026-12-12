# ACI connector

The ACI connector at `https://mcp.aethoncredit.com/mcp` provides seven tools
for reading ACI Risk Indicators — structural risk assessments for digital asset
yield providers, ETPs, lending platforms, and stablecoin issuers.

| Tool | Access |
|---|---|
| `list_modules` | No sign-in |
| `search_providers` | No sign-in |
| `get_risk_score` | Professional+ |
| `get_provider_detail` | Professional+ |
| `compare_providers` | Professional+ |
| `assess_portfolio_risk` | Professional+ |
| `resolve_exposures` | Professional+ |

Catalogue access (list_modules, search_providers) works without sign-in.
The first call to a Professional-tier tool starts the OAuth sign-in to the
advisor's Aethon Credit Intelligence account.

Access to ACI Risk Indicators requires a separate subscription from Aethon
Credit Intelligence. Installing this plugin does not grant access to paid
data — a Professional or Enterprise plan at aethoncredit.com is needed for
the five authenticated tools.

Plans and pricing: https://aethoncredit.com/pricing
Privacy policy: https://aethoncredit.com/privacy/mcp
