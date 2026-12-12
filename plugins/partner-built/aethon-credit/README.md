# Aethon Credit Intelligence

Structural risk analytics for digital asset yield providers. This partner-built
plugin adds ACI Risk Indicators to Claude for Financial Services, covering
digital asset lending, stablecoin yield, ETPs, infrastructure, and more.

## Skills

- **aci-risk-indicators** — Look up which modules ACI covers, search providers,
  retrieve individual Risk Indicators, compare providers side by side, assess
  portfolio-level composite risk, and map portfolio holdings to the providers
  behind them. Reports only the fields the ACI connector returns.

- **digital-asset-risk-brief** — Produce a meeting-ready structural risk brief
  for digital asset positions in a client portfolio. Checks for available
  portfolio connectors, maps positions through resolve_exposures using verified
  identifiers, and formats the output for advisor review. Falls back to
  manual position entry when no portfolio connector is available.

## Connector

ACI MCP server: `https://mcp.aethoncredit.com/mcp`

Access to the five authenticated tools requires a Professional or Enterprise
plan at Aethon Credit Intelligence. See https://aethoncredit.com/pricing.

Documentation: https://aethoncredit.com/developers
