---
description: Quantify a catastrophe excess-of-loss recovery with hours-clause aggregation
argument-hint: "[treaty wording + loss list, or input JSON]"
---

Load the `cat-xol-recovery` skill and calculate the recovery for the event provided.

If the user gives treaty wording and a loss list, extract the terms into the input JSON first and list every interpretation decision before running the calculator. If an input JSON is provided, run it directly with `--cross-check`. Report results per attribution scenario, with all tied optimal allocations, window start/end ranges, reinstatement premium, net recovery, residual aggregate, and a ledger that keeps cash, outstanding and estimated amounts apart.
