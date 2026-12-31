---
name: fair-value
description: Transparent fair-value check for a listed stock. Compares market price with a blended intrinsic value (DCF plus multiples), shows the range between the two methods and every assumption behind it (growth, margin, WACC, terminal growth), and dates the numbers. Use when a user asks whether a stock looks cheap or expensive versus fundamentals, wants a quick intrinsic-value sanity check before building a full model, or wants to see where a DCF and a multiples view disagree. Research only: never a buy or sell recommendation.
---

# Fair Value Check

## Overview

A fast, assumption-transparent alternative to building a full DCF from scratch: pull a blended intrinsic value, show the DCF leg and the multiples leg separately, and make the disagreement between them the headline. When the two legs diverge widely, that divergence is the finding, not a number to average away.

## Data source

Use the `valuedge` MCP connector (`https://valuedge.app/mcp`) when available:

- `get_stock_valuation` for price, blended fair value, DCF value, multiples value, range, margin of safety, and assumptions.
- `get_stock_fundamentals` for the underlying revenue, margins, and balance-sheet inputs.
- `compare_stocks` when the user names peers; compare on the same dated basis.
- `search_securities` to resolve an ambiguous name or ticker first.

If the connector is unavailable or a tool returns a limited-access response, say so plainly and fall back to the `dcf-model` skill with user-provided or filing data. Never invent a fair value.

## Workflow

1. Resolve the ticker. Confirm exchange and currency when ambiguous.
2. Pull the valuation and fundamentals in the same session so price and inputs share a date.
3. Present, in this order:
   - Market price and the date/time it was pulled.
   - Blended fair value and the range (low leg to high leg).
   - DCF leg and multiples leg separately, with the gap between them in percent.
   - Margin of safety versus the blended value.
   - Every assumption: revenue growth, operating margin, WACC, terminal growth, and the blend weights if returned.
4. Sanity-check the assumptions against the fundamentals: flag growth or margin assumptions that contradict the trailing trend, and say which leg you trust less and why.
5. Close with what would change the answer: the one or two inputs the value is most sensitive to, and what evidence would move them.

## Rules

- Date every number. A fair value without an as-of date is not usable.
- Show assumptions next to the value, never in a footnote the reader has to hunt for.
- Never present the blended number alone when the legs disagree by more than about 25%; lead with the disagreement.
- This is educational research for review by a qualified professional. Do not phrase the output as a buy, sell, or hold recommendation, a price target, or personalized investment advice.
- If the user wants to change assumptions and flex the model, hand off to the `dcf-model` skill and carry the pulled inputs over instead of starting blank.
