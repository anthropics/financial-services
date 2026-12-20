---
name: "compare-etfs"
description: "Compares 2 to 5 US-listed ETFs side by side with ETFIQ data: fees, returns, overlap, risk and return scorecard, and what differs. Use when asked to compare, contrast or choose between ETFs, \"X vs Y\", \"are X and Y the same\", or \"how do these funds differ\"."
---

# Compare 2 to 5 ETFs

## Steps

1. Resolve every ticker (use `etf_search` for names). Refuse more than 5 funds and ask the user to narrow; fewer than 2 is a review, not a comparison.
2. For a pair, call `etf_compare` (a, b): ETFIQ's comparison page with its dated lead sentence, verdicts, shared holdings and FAQ. If it refuses because the pair has no page, fall back to steps 3 to 5 and say the pair has no published comparison page.
3. Call `etf_profile` for each fund (fee, net assets, benchmark, dates).
4. Call `etf_scorecard` with `versus` for each pair (for 3 to 5 funds, the first fund against each other, and say so).
5. Call `etf_overlap` for each pair (up to 10 pairs; for 4 or 5 funds report only pairs the user cares about plus the highest). Overlap is the published number on the pair's page. Its two holdings books can have different dates (`books_as_of`, for example one fund's book from Nov 30 and the other's from Aug 31); print both dates.
6. Keep the user's order of funds in the table even if the tool swaps a and b. Label each row with its own date and window (the scorecard window starts at the younger fund's launch).
7. Overlap counts holdings in common; a fund can sit 94% in the S&P 500 and still overlap another fund by 9%. Say which is which if both print.
8. Funds in different categories or with different benchmarks are not like for like. Say so in one line and name each fund's own benchmark; never compare a fund with a benchmark it is not measured against.

## Output

One table, funds as columns: fee, net assets, benchmark, return and gap over the same window, volatility, max drawdown, overlap. Under it, three short bullets on what differs most, each with its number and date. Link each fund page and the comparison page.


## Rules for every answer

- Quote each number with its as-of date and window exactly as the tool returns them. Never round away a date or restate a window the tool did not give. If a number is not published, say it is not published and why; never read it as zero.
- Link the etfiq.com page the tool names (for a fund, `https://etfiq.com/funds/<ticker>`). Use the ready citation string when the tool returns one.
- Each tool carries its own as-of date; the scorecard is weekly and usually a few days older than the profile. Label every number with its own date and window; never merge them into one date.
- Links: use the page URL the tool returns, as returned.
- Say "number" or "data", never "figure". Write "askIQ" (lowercase ask, uppercase IQ) when pointing to ETFIQ's assistant. No em dashes.
- Describe what the numbers show. Never say buy, sell or hold, never call a fund good, bad or suitable, and never recommend. If asked what to do, say ETFIQ shows data and does not advise, then restate the relevant numbers.
- Close with one line: "Not investment advice." Say it once, at the end, not per section.
- If a tool refuses (unknown ticker, a company passed as a fund, a pair with no page), pass the refusal reason on in plain words and stop. Do not guess or use a near match.
