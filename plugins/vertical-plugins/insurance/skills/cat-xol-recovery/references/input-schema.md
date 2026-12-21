# Input schema — `cat_xol_recovery.py`

Amounts are strings (exact decimal). Timestamps are ISO-8601; a timestamp without a zone is read as UTC.

```jsonc
{
  "treaty": {
    "name": "string",
    "currency": "EUR",                       // treaty currency; all output is in it
    "period_start": "2026-01-01",            // inclusive
    "period_end": "2026-12-31",              // inclusive (windows must lie inside the period)
    "retention": "5000000.00",               // per occurrence
    "limit": "10000000.00",                  // per occurrence
    "reinstatements": [{ "premium_pct": "100" }],   // one entry per reinstatement, in order
    "reinstatement_basis": "pro_rata_amount",       // only basis supported
    "premium_base": "1200000.00",            // e.g. minimum & deposit premium
    "annual_aggregate": "20000000.00"        // optional; checked against limit x (1 + reinstatements)
  },
  "prior": {                                 // recoveries earlier in the treaty year
    "recovered": "8000000.00",               // contractual amount -- erodes the aggregate
    "cash_received": "6000000.00",           // optional, ledger only
    "outstanding": "2000000.00"              // optional, ledger only
  },
  "hours_clause": {
    "hours": 72,
    "interval": "closed",                    // "closed" [T, T+H] | "half_open" [T, T+H)
    "start_step_minutes": 60,                // window starts on this UTC grid
    "min_gap_minutes": 60,                   // next start >= previous end + gap
    "start_rule": "any"                      // "any" | "not_before_first_loss_slot"
  },
  "event": "Storm name",                     // losses naming another event are excluded
  "excluded_loss_policy": "ignore",          // "ignore" | "standalone"
  "max_partitions": 500000,                  // safety limit on enumeration
  "losses": [
    {
      "id": "L1",
      "timestamp": "2026-08-01T08:00Z",
      "amount": "4000000.00",
      "currency": "EUR",                     // default: treaty currency
      "fx_rate": "1.0500",                   // required if currency differs; rate per treaty FX clause
      "fx_source": "free text, shown nowhere in the maths",
      "attribution": "confirmed"             // "confirmed" | "excluded" | "unresolved"
    }
  ]
}
```

## Method and limits

- **Occurrence**: the eligible losses inside one window, or a single eligible loss outside every window.
- A window contains **every** eligible loss inside it, so multi-loss occurrences are contiguous runs in time order. The solver enumerates all such partitions, keeps those with a feasible non-overlapping set of window starts, and counts the start-time combinations exactly.
- Excluded losses never block or invalidate a window.
- Reinstatement premium = amount drawn from reinstatement *k* ÷ limit × premium_pct_k × premium_base. Pro rata as to time is not supported.
- Aggregate erosion runs chronologically by each occurrence's first loss. Totals don't depend on the order; the per-occurrence split of reinstatement premium does.
- Up to 8 `unresolved` losses (2^n scenarios). Very dense events can exceed `max_partitions`. Losses sharing a timestamp may be merged beforehand without changing any result.
