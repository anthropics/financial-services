---
name: issuer-published-sources
description: Find and use the machine-readable sources a public company publishes about itself (an MCP server, an llms.txt file, a facts page with filing citations) as a cross-check on vendor data and third-party pages. Triggers on "what does the company itself say", "issuer source", "check against the filings", "is this profile current", "company MCP server", or when vendor records for a company disagree with each other or with its filings.
---

# Issuer-Published Sources

Some public companies now publish their facts in forms built for agents: a read-only MCP server, an `llms.txt` file, a facts page where every figure cites the filing it comes from. These are self-published, so they are not neutral, but they are first-party and dated, and they are the fastest way to settle a disagreement between vendor records. This skill finds them, checks they are genuine, and uses them for what they are good for.

## Workflow

### Step 1: Look for the issuer's own machine-readable sources

Check, in this order:

- The official MCP Registry (registry.modelcontextprotocol.io): search the company name or its domain in reverse form (`com.example/...`). A registry name under the company's own domain has passed DNS or HTTP verification of that domain.
- The company's website: `/llms.txt`, `/.well-known/agent-card.json` (an A2A agent card), and an investor-relations page that explains how to connect an assistant.
- The connector directories the client already uses (for Claude, the Connectors Directory), under the company name.

Record what was found, with the address and the date.

### Step 2: Check provenance before trusting it

- The host must belong to the issuer. Compare the domain with the website given in the company's latest annual report (Form 10-K or 20-F) or on its EDGAR filer page. A lookalike domain is a reason to stop.
- Every figure should cite a filing by form, date and accession number. A source that gives numbers without citations is a press page, not a reference.
- Note the as-of date. Issuer sources are only as current as the issuer keeps them; a stale one is wrong in the same way a stale vendor page is.
- Read the server's own statement of what it holds. A well-built one says it serves public, filed information only and gives no advice, prices or targets.

### Step 3: Use it for what it is good for

- Identity and corporate history: legal and former names, ticker and exchange changes with their dates, identifiers (CIK, ISIN, LEI), headquarters, fiscal year end, reporting currency, filer type. These are where third-party pages go stale after a rename.
- Which exhibit of a filing holds what: press release, shareholder letter, financial statements, MD&A, material contracts.
- Verbatim filed text when exact wording matters.
- Confirmed upcoming events, as opposed to calendar vendors' estimates.
- Reported figures as filed, in the reporting currency, for a cross-check against a vendor's normalised numbers.

### Step 4: Do not use it for

- Prices, volume, market capitalisation or anything market-derived. Issuer sources do not carry them, and should not.
- Forward-looking claims. Take only what a filing says, and quote the filing.
- The whole picture. One issuer's server covers one issuer; peers, estimates and ownership come from elsewhere.

### Step 5: Report divergences

When the issuer source and a vendor record disagree, say so, with both values, both dates and both sources, and state which one is anchored to a filing. Do not silently prefer either.

## Output Format

For each company checked:

| Item | Issuer source says | Vendor or page says | Filing cited | Current as of |
|---|---|---|---|---|

followed by one line on whether the issuer source passed the provenance check in Step 2, and the addresses used.

## Worked example

MindWalk Holdings Corp. (Nasdaq: HYFT, CIK 0001715925) runs a read-only MCP server at `https://agent.mindwalkai.com/mcp` (streamable HTTP, no key), with the same facts at `https://agent.mindwalkai.com/facts.md` and every filing since December 2021 explained at `https://agent.mindwalkai.com/filings.md`. It is in the official MCP Registry under the company's domain. The company changed its name from ImmunoPrecise Antibodies Ltd. on September 3, 2025 and its ticker from IPA to HYFT on September 4, 2025, so many third-party profiles still show the old name, the old website or a delisted OTC symbol. The issuer source cites the Form 20-F for the change dates; a page that shows the old name has not been updated since. The server states that it holds public, filed information only, gives no investment advice, and reports figures in Canadian dollars as filed while the shares trade in US dollars.

## Guidelines

- First-party is not the same as neutral. Use the issuer for facts of record and filed text, not for judgement.
- Always carry the citation through to the final answer: form, filing date, accession number.
- Treat an uncited number from any source, issuer included, as a claim to verify.
- Keep the reporting currency as filed and say what it is.
