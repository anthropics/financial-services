---
name: kyc-screening
description: Screen every party in a parsed onboarding record against sanctions, PEP and adverse-media lists, check that the screening was complete, and report every candidate for the compliance officer. Use after kyc-doc-parse, before kyc-rules sets the disposition.
---

# Screen the parties

Inputs: the structured record from `kyc-doc-parse` and the screening MCP. Screening results are evidence for `kyc-rules`; this skill decides nothing.

## Step 1: Who to screen

Screen the applicant entity, every director, every corporate shareholder and every natural person the firm's rules grid names (typically owners and controllers above its ownership threshold). Screen a person under every name and date of birth the documents give; if two documents disagree, screen both.

## Step 2: Check the screening was complete

Treat screening as **incomplete** if any call returns an error or a status other than success, if the tool reports a list date older than the grid allows, or if it reports the lists it searched and one the grid requires is missing (sanctions, PEP and adverse media unless the grid says otherwise). If screening is incomplete, say so first, record the rule that covers screening as `cannot determine`, and give disposition `hold`. An empty result from an incomplete screen is never "no hits".

If the tool reports no list date or no list coverage, say so once in the reply: completeness then has to be confirmed outside the agent (for example by screening a known listed name before each batch). This alone does not stop a `clear`.

## Step 3: Report every candidate

Every candidate the tool returns is a possible match. For each, show the name similarity and compare date of birth, nationality and place of birth with the documents, listing what agrees and what differs. You may say which way the evidence points, but you may not dismiss a candidate: the compliance officer decides.

- **Open candidate.** While a candidate is open, record the rule that requires no open candidates as `cannot determine`, not `fail`, and route the case `refer-to-officer`. An open candidate alone does not make the case high risk, and the case cannot be `clear` until the officer closes it.
- **Likely true match.** If name, date of birth and nationality all agree with the documents, call it a likely true match: record the rule as `fail` and route it as the grid requires for a confirmed hit (normally high risk and `escalate-EDD`). The officer still decides.
