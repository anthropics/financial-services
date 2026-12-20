---
name: "review-etf"
description: "Reviews one US-listed ETF with ETFIQ data: profile and fee, its own benchmark and the gap, the Promise check, trading cost and liquidity, and the risk and return scorecard. Use when asked to review, research, analyze, size up or \"tell me about\" one ETF by ticker or name, for example \"review SPY\" or \"is JEPI doing what it says\"."
---

# Review one ETF

Produces a dated, one-page research note on a single fund from the ETFIQ connector.

## Steps

1. If the user gave a name instead of a ticker, call `etf_search` and confirm the ticker. A former ticker follows to the fund it trades as now; a closed fund comes back with its closing day, so say so.
2. Call `etf_profile` for the issuer, category, fee, net assets, each number's source and as-of date, and the verdict sentence.
3. Call `etf_benchmark` for the benchmark ETFIQ measures the fund against, how it was set, and fund return, benchmark return and gap per window.
4. Call `etf_promise` for the Promise check badge (Delivered, Partly or Missed) with its number, window and the category's promise.
5. Call `etf_trading_cost` for the IQ Liquidity Score (0 to 100), spread, and premium or discount; quote its `lead` sentence.
6. Call `etf_scorecard` (no `versus`) for volatility, max drawdown, capture, beta and alpha. `etf_scorecard` returns ratios as fractions (0.161 is 16.1%); print them as percentages. Its total and price returns are cumulative over the scorecard window, which is longer than one year, so state that window. Report an alpha value only if the tool states its period; otherwise give the t-stat and the 95% range. Report alpha as "not significant" when `alpha_test.significant` is false, and give the window and return count.
7. Independent calls (3 to 6) can run together.

## Output

Lead with one sentence: the fund, the verdict from `etf_profile`, with its date. Then short sections: Cost and size, Against its benchmark (a small table by window: fund, benchmark, gap), Promise check, Trading cost, Risk and return. End with the etfiq.com fund page link and, for deeper questions, "ask askIQ on that page".


## Rules for every answer

- Quote each number with its as-of date and window exactly as the tool returns them. Never round away a date or restate a window the tool did not give. If a number is not published, say it is not published and why; never read it as zero.
- Link the etfiq.com page the tool names (for a fund, `https://etfiq.com/funds/<ticker>`). Use the ready citation string when the tool returns one.
- Each tool carries its own as-of date; the scorecard is weekly and usually a few days older than the profile. Label every number with its own date and window; never merge them into one date.
- Links: use the page URL the tool returns, as returned.
- Say "number" or "data", never "figure". Write "askIQ" (lowercase ask, uppercase IQ) when pointing to ETFIQ's assistant. No em dashes.
- Describe what the numbers show. Never say buy, sell or hold, never call a fund good, bad or suitable, and never recommend. If asked what to do, say ETFIQ shows data and does not advise, then restate the relevant numbers.
- Close with one line: "Not investment advice." Say it once, at the end, not per section.
- If a tool refuses (unknown ticker, a company passed as a fund, a pair with no page), pass the refusal reason on in plain words and stop. Do not guess or use a near match.
