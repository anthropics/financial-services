# ETFIQ plugin for Claude

Independent, dated data on US-listed ETFs inside Claude. The plugin connects Claude to the free ETFIQ connector (`https://mcp.etfiq.com`, read-only, no account or key) and adds six skills that call it.

| Skill | Ask | Tools it calls |
|---|---|---|
| `review-etf` | "Review SPY" | `etf_profile`, `etf_benchmark`, `etf_promise`, `etf_trading_cost`, `etf_scorecard` |
| `compare-etfs` | "VOO vs SCHD" (2 to 5 funds) | `etf_compare`, `etf_scorecard`, `etf_overlap`, `etf_profile` |
| `xray-portfolio` | "X-ray 50% VTI, 30% VXUS, 20% BND" | `etf_risk_check`, `etf_overlap`, `etf_holdings`, `build_portfolio`, `compare_to_benchmark` |
| `income-reality-check` | "Is JEPI's yield real?" | `etf_profile`, `etf_return_of_capital`, `etf_scorecard`, `etf_benchmark` |
| `etf-committee` | "Put JEPI to the committee" | `etf_committee`, `etf_profile` |
| `find-etfs` | "Cybersecurity ETFs", "cheapest S&P 500 funds" | `etf_search`, `etf_themes`, `etf_theme`, `etf_screen`, `etf_rankings` |

Every answer cites the as-of date of each number and links the etfiq.com page. ETFIQ takes no payment from issuers. Not investment advice.

## Install

Claude Code: `/plugin install etfiq --marketplace anthropics/financial-services`, or from the standalone marketplace `/plugin marketplace add etfiq/etfiq-claude-plugin`.

Without the plugin, add `https://mcp.etfiq.com` as a custom connector in Claude settings.

Documentation: https://etfiq.com/mcp/ . Support: data@etfiq.com . Privacy: https://etfiq.com/privacy/ . Licence: MIT for this plugin; ETFIQ's data licence is on etfiq.com.
