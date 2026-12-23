---
name: helixio-integration
description: Set up Helixio and route fixed-income requests to it. Use to price or value swaps, bonds, FX, options and credit, build a SOFR curve, report DV01 or bucketed risk for a book, explain daily P&L, run rate scenarios, or value a trade on Bloomberg Terminal or internal API data with Helixio.
---

# Helixio integration

Helixio calculates every number. This skill prepares the environment, chooses the bundled Helixio skill for the request and checks the result. Never estimate, adjust or fill in a price yourself.

## Environment

Run setup once per session before any other step. It installs `helixio-ai` from PyPI into an isolated environment if none exists. Unless the user ran the setup command, tell them this before the first install.

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/helixio-integration/scripts/setup.py" --data-dir "${CLAUDE_PLUGIN_DATA}"
```

- The first install can take a few minutes. Allow 10 minutes for the command.
- On Windows use `py` if `python3` is unavailable.
- If either path above still shows a `$` variable, this host does not provide it. Find `scripts/setup.py` beside this file and leave out `--data-dir`. Setup then uses a per-user folder outside the plugin.
- If the user already has a Helixio environment, pass its interpreter with `--python`. Setup checks it and never changes it.

Read the JSON. Continue only if `status` is `ready`. If it is `blocked`, give the user `reason` and `hint` and stop. Do not price another way.

Keep the `python` path from the output. Below, `PYTHON` means that absolute path in double quotes.

**Always use that interpreter.** The bundled skills show plain `python`, `pip` and `helixio-ai` commands. Replace them:

| Shown in a skill | Run |
| --- | --- |
| `python script.py` | `PYTHON script.py` |
| `python -m pip ...` or `pip ...` | `PYTHON -m pip ...` |
| `helixio-ai ...` | `PYTHON -I -m helixio_ai ...` |

Do not follow install commands in the bundled skills. Setup already chose compatible versions.

## Load the instructions

| Request | Skill to read |
| --- | --- |
| A supported synthetic swap, bond, forward, curve or book | `helixio-ai` |
| Custom terms, other products or Python code | `helixio` |
| Bloomberg, an internal API or a real close | `helixio-connect`, then `helixio` |

Read one with `PYTHON -I -m helixio_ai skills show NAME`. If you need a file it links to, export all skills to a new path in a temporary folder and read the file there:

```sh
PYTHON -I -m helixio_ai skills export --directory NEW_PATH
```

## Price

1. Collect the required terms. A swap needs side, fixed rate, tenor and USD notional. A forward needs side, EUR amount, USD per EUR rate and value date. A bond needs coupon, issue date, maturity and face. Ask for missing trade terms.
2. For a bond, the built-in tool uses semiannual ACT/ACT.ICMA coupons. If the user has not stated these conventions, ask them to confirm before pricing.
3. For a calculation requiring a bond clean price input, such as yield, use the core skill. When the quote is omitted use 100.0 per 100 face and label it assumed par. Preserve any given price and basis. Never fill a missing market observation or computed value with par. For standard synthetic pricing pass the user's wording as a single argument. If it contains a single quote, go to step 4.

   ```sh
   PYTHON -I -m helixio_ai ask 'Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million'
   ```

4. On `needs_input`, compare the request with the returned `examples`. If the user stated every term and only the wording differs, restate it in the example form and run it again. If a term is missing, ask for it.
5. On `needs_confirmation`, show the proposal and wait for approval. On `error`, report the message and stop.
6. On `priced`, compare each value in `trade` with the user's terms. If any differs, withhold the price and explain.
7. Save the JSON to a temporary file and run the check in [Verify](#verify).

Examples:

- `Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million`
- `4.5% USD fixed bond issued 2025-05-15 due 2035-05-15 face USD 1m`
- `Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25`

**Other terms.** The built-in swap covers 1Y, 2Y, 3Y, 5Y, 10Y and 30Y spot-starting USD SOFR only. For anything else, read the `helixio` skill and use a matching recipe with the user's exact terms. If there is no match, list the unsupported terms. Never price the nearest template in its place.

## Curve and risk

**Curve.** Run `ask 'Build the synthetic USD SOFR curve'`. On `built`, report each node's tenor, date, discount factor and zero rate, and its calibration residual in USD per million. Offer only this fixed synthetic curve here. Use the `helixio` skill for another curve.

**Risk.** Infer measures from each instrument, including follow-ups about previous positions. Explicit measures take priority. For pricing alone accept NPV without DV01, a bond breakdown or book sensitivities.

- Bonds and interest rate swaps need DV01 and bucketed risk. Use the SOFR par ladder for the supported synthetic book. For zero-rate buckets use `hlx.risk.rates.DV01_BUCKETED` with `hlx.risk.rates.DV01`.
- For CDS and CDS indices use `hlx.risk.credit.CS01` through the core `helixio` skill. For other products select supported measures from the product card and `hlx.risk.catalogue()`.
- For mixed books preserve trade IDs, market, date and currency. Report credit and rates sensitivities separately. If the user requests a real source, follow Connected market data first. If a requested measure is unavailable explain the gap.

**Synthetic book only.** Prefix up to 20 supported swaps, bonds and EUR/USD forwards with `Risk:` and separate them with semicolons in the user's order. Use the forms in Price.

```sh
PYTHON -I -m helixio_ai ask 'Risk: Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million; 4.5% USD fixed bond issued 2025-05-15 due 2035-05-15 face USD 1m; Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25'
```

Report positions in the user's order, then the total. Keep these two measures separate:

- `dv01_usd_per_bp` is zero-rate DV01, for a shift of the zero curve.
- `par_dv01_usd_per_bp` is par DV01, for a shift of the par quotes. The SOFR buckets sum to this one.

In a book, all USD cash flows use the SOFR curve. A forward priced alone uses a flat USD curve, so its NPV can differ.

## Verify

```sh
PYTHON "${CLAUDE_PLUGIN_ROOT}/skills/helixio-integration/scripts/verify_report.py" RESULT.json
```

For a book, add `--order` with the user's sequence, such as `--order swap,bond,forward`. If `consistent` is false, show the `mismatches` and withhold the affected figures. Do not correct them.

## Connected market data

For Bloomberg, an internal API or any real close, follow [CONNECTORS.md](../../CONNECTORS.md) and the `helixio-connect` skill. These rules always apply:

- Creating a plan is offline. **Attaching a live source to a book sends requests immediately**, before any price is read. Get approval first.
- A single-task approval covers only the source, date and scope you described. Ask separately before any historical series or batch.
- Report missing access, quotes or closes. Never use another date or synthetic data in their place.
- Connect refuses a curve with points missing. Use the `value` function in CONNECTORS.md, which lists them and withholds the price. It also withholds the price when Connect used a substitute, such as an earlier print.
- Keep vendor values out of files, logs, commits and examples.

## Persistent skills

Only on request. Personal skills record an interpreter path, and uninstalling this plugin deletes its data folder by default. Ask the user for a folder of their own for a separate environment, outside `${CLAUDE_PLUGIN_DATA}`. Run setup with that folder as `--data-dir`, then use the `python` it returns:

```sh
PYTHON -I -m helixio_ai skills install --target claude
PYTHON -I -m helixio_ai skills verify --target claude
```

If install reports a local change or unmanaged file, show the path and stop. Do not delete or overwrite it. The skills are available in the current session. If they do not appear, suggest `/reload-skills`.

## Report

State each time:

- the agreed terms, as Helixio normalized them
- the market source, and "synthetic" for the built-in data
- the valuation date and Helixio engine version
- each figure with its sign, currency and unit, such as USD per bp or per 100 face
- any warning, gap or mismatch

Copy figures from the JSON. You may round them or change a decimal to a percentage, but show no other arithmetic. The `helixio-ai` package and the Helixio engine have separate version numbers, so different values are normal.

Synthetic values are for testing and are not market prices.
