---
name: "etf-committee"
description: "Puts one ETF to the ETFIQ Investment Committee: 11 philosophy seats plus the ETFIQ Skeptic, each reading the fund with its own published criteria. Use when asked what the committee, investor styles (Bogle, Graham, Buffett, Lynch, Dalio, Marks and others) or the Skeptic think of an ETF, or to \"put JEPI to the committee\"."
---

# Put a fund to the Investment Committee

The committee reads a fund; it never decides for the user. Seats are named by philosophy ("Bogle-style Low Cost", "Graham-style Margin of Safety"). No investor named is affiliated with or endorses ETFIQ.

## Steps

1. Call `etf_committee` for the ticker. Read every seat's state (Supports, Mixed, Challenges or Not enough data), share of weight measured, and per-criterion states.
2. Call `etf_profile` for the fund's headline numbers and date, so the minutes open with what the fund is.
3. Report the room: how many seats Support, are Mixed, Challenge or lack data. Never total these into a score or a verdict.
4. Give the ETFIQ Skeptic's reading last and as the tool gives it: criterion states, plus the ETFIQ measures from `etf_profile` it tests. Do not invent reasons the tool did not return.
5. The tool can also return "Outside this seat's scope" and "Not measured yet"; report them as such, counted apart from the four states. Translate criterion ids into plain words. Share measured is a fraction; print it as a percentage.
6. A criterion can read "Not enough data" while another tool prints a number for the same thing (for example the Skeptic's return-of-capital criterion and the annual report's tax character from `etf_return_of_capital`). Report both as they are, and do not reconcile them.
7. A seat or criterion that cannot be measured is "not enough data" with the tool's reason, never a pass or fail.

## Output

About 40 words first: the fund, the date, the room in one line, the strongest Supports, the main Challenge. Then a table of seats (name, state, share measured), the Skeptic's dissent, and the link to `https://etfiq.com/investment-committee/` and the fund page. Use the words Supports, Mixed, Challenges, Not enough data; never "approved", "recommends", buy, sell or hold. Offer to run the same fund through askIQ on etfiq.com for the full minutes.


## Rules for every answer

- Quote each number with its as-of date and window exactly as the tool returns them. Never round away a date or restate a window the tool did not give. If a number is not published, say it is not published and why; never read it as zero.
- Link the etfiq.com page the tool names (for a fund, `https://etfiq.com/funds/<ticker>`). Use the ready citation string when the tool returns one.
- Each tool carries its own as-of date; the scorecard is weekly and usually a few days older than the profile. Label every number with its own date and window; never merge them into one date.
- Links: use the page URL the tool returns, as returned.
- Say "number" or "data", never "figure". Write "askIQ" (lowercase ask, uppercase IQ) when pointing to ETFIQ's assistant. No em dashes.
- Describe what the numbers show. Never say buy, sell or hold, never call a fund good, bad or suitable, and never recommend. If asked what to do, say ETFIQ shows data and does not advise, then restate the relevant numbers.
- Close with one line: "Not investment advice." Say it once, at the end, not per section.
- If a tool refuses (unknown ticker, a company passed as a fund, a pair with no page), pass the refusal reason on in plain words and stop. Do not guess or use a near match.
