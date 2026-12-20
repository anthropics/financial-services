---
name: "xray-portfolio"
description: "X-rays a portfolio of 2 to 10 weighted ETFs with ETFIQ data: concentration flags, pairwise overlap, what it holds underneath, and a hypothetical back-test against an ETFIQ benchmark. Use when asked to analyze, X-ray, stress-check or look through a mix of ETFs, or to build a portfolio from asset class weights and see how it would have done."
---

# X-ray a portfolio

Works from the weights the user states. Ask about the portfolio only (funds, weights, asset classes), never about the person: not age, income, goals or risk tolerance. If the user volunteers them, do not use them; the tools refuse them.

## Steps

1. Get tickers and percent weights. If weights are missing, treat as equal weight and say so. Weights should sum to 100.
2. Call `etf_risk_check` with `tickers` and `weights`: net assets, fee, top-10 weight, premium or discount, spread, liquidity score, leverage gap, plus pairwise overlap, largest fund, issuer and category shares, leveraged share. Each flag names its number, date and line crossed; report them as printed and do not rank them as advice.
3. For the two or three highest-overlap pairs from step 2 (if all are 0%, call `etf_overlap` once and say so), call `etf_overlap`; for the top holdings the funds share, call `etf_holdings` with `top_n` of 10 on the largest funds and read `lag_days`. Cover bond funds too when asked what it holds underneath. Cash is its own row and is never counted as overlap.
4. Hypothetical back-test: if the user gave asset class weights (for example 60 US stocks, 40 US bonds), call `build_portfolio` with `weights` using the tool's class ids, then `compare_to_benchmark` with `compare.arguments` from that result. `build_portfolio` with asset class weights chooses its own funds (cheapest per class by default; read `defaults.line`), not the user's tickers. State in bold which funds it chose and that the back-test describes that mix, not the user's funds. Label every return "hypothetical", monthly-reset, over only the window every fund covers, and quote `returns.common.sentence` for where history starts. For a portfolio given as tickers, back-test through `compare_to_benchmark` only where the tool accepts it; otherwise say the back-test needs asset class weights.
5. If `build_portfolio` refuses (weights-total, unknown-class, person), pass the refusal on and ask for corrected weights.

## Output

Lead with the portfolio as stated (tickers, weights) and the as-of dates. Sections: Concentration and flags, Overlap, What it holds underneath, Hypothetical back-test (portfolio vs benchmark, by window). Link each fund page and the ETFIQ benchmark page. The back-test is hypothetical and not a forecast; say that once with the closing line.


## Rules for every answer

- Quote each number with its as-of date and window exactly as the tool returns them. Never round away a date or restate a window the tool did not give. If a number is not published, say it is not published and why; never read it as zero.
- Link the etfiq.com page the tool names (for a fund, `https://etfiq.com/funds/<ticker>`). Use the ready citation string when the tool returns one.
- Each tool carries its own as-of date; the scorecard is weekly and usually a few days older than the profile. Label every number with its own date and window; never merge them into one date.
- Links: use the page URL the tool returns, as returned.
- Say "number" or "data", never "figure". Write "askIQ" (lowercase ask, uppercase IQ) when pointing to ETFIQ's assistant. No em dashes.
- Describe what the numbers show. Never say buy, sell or hold, never call a fund good, bad or suitable, and never recommend. If asked what to do, say ETFIQ shows data and does not advise, then restate the relevant numbers.
- Close with one line: "Not investment advice." Say it once, at the end, not per section.
- If a tool refuses (unknown ticker, a company passed as a fund, a pair with no page), pass the refusal reason on in plain words and stop. Do not guess or use a near match.
