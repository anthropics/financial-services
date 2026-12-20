---
name: "income-reality-check"
description: "Checks whether an income or high-yield ETF's yield is matched by its total return, with return of capital, price return, drawdown and the Promise check. Use when asked if a yield is \"real\", sustainable, eroding capital, how much of a distribution is return of capital, or to check covered call, option income or dividend ETFs such as JEPI, QYLD or SCHD."
---

# Income reality check

Answers one question with data: over the same window, what did the fund pay out, and what did a holder end up with?

## Steps

1. Call `etf_profile` for the 12-month yield, payout frequency, fee and verdict, with dates. If the fund is not an income fund, say what it is and still report what the tools return.
1b. `etf_profile` can show three yield-like numbers (cash paid over 1 year on its starting price, cash paid over today's price, latest payout annualized). Lead with the first, the one the verdict uses, label the others by name, and never call any of them "the yield" without its basis.
2. Call `etf_return_of_capital` for the share of distributions that was return of capital (issuer Rule 19a-1 notices, weighted by amount, with their exact window), the annual report's final tax character (N-CSR) where read, and the option type from N-PORT (if the tool returns a note and no option type, say none is stated). An unread notice is "not read", never 0%. These are facts from filings, not tax advice.
3. Take total return, cash paid and price return by window from the `periods` in the `etf_profile` result (the gap between total and price return is what was paid out). Call `etf_scorecard` for volatility, max drawdown and capture over its own stated window, and print fractions as percentages.
4. Call `etf_benchmark` for the gap to the fund's own benchmark over the same windows.
5. Call `etf_promise` for the income Promise check (income without erosion), its number and window.

## Output

Lead with one dated sentence that prints both returns: what the fund paid in cash and what it returned in total, against its benchmark, over one stated window. Then: Yield and payout, Return of capital (with window), Total vs price return, Against its benchmark, Promise check. Never compare a fund with a benchmark it is not measured against. Link the fund page and its dividends page if the tool gives one.


## Rules for every answer

- Quote each number with its as-of date and window exactly as the tool returns them. Never round away a date or restate a window the tool did not give. If a number is not published, say it is not published and why; never read it as zero.
- Link the etfiq.com page the tool names (for a fund, `https://etfiq.com/funds/<ticker>`). Use the ready citation string when the tool returns one.
- Each tool carries its own as-of date; the scorecard is weekly and usually a few days older than the profile. Label every number with its own date and window; never merge them into one date.
- Links: use the page URL the tool returns, as returned.
- Say "number" or "data", never "figure". Write "askIQ" (lowercase ask, uppercase IQ) when pointing to ETFIQ's assistant. No em dashes.
- Describe what the numbers show. Never say buy, sell or hold, never call a fund good, bad or suitable, and never recommend. If asked what to do, say ETFIQ shows data and does not advise, then restate the relevant numbers.
- Close with one line: "Not investment advice." Say it once, at the end, not per section.
- If a tool refuses (unknown ticker, a company passed as a fund, a pair with no page), pass the refusal reason on in plain words and stop. Do not guess or use a near match.
