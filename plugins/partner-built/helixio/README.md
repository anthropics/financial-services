# Helixio

[Helixio](https://helixio.xyz) is an open-source (Apache 2.0) fixed-income pricing and risk library for AI agents. Use this plugin to price swaps, bonds, options and credit, explain daily P&L and report portfolio risk. All calculations run on your machine.

The plugin uses synthetic data by default, so you can try it without a market data subscription or an API key. You can also value trades on your own Bloomberg Terminal or internal market data API.

## Install

```
/plugin install helixio --marketplace anthropics/financial-services
```

It needs no other plugin from this marketplace. Then run:

```
/helixio:setup
```

Setup creates an isolated Python environment, installs `helixio-ai>=0.3.4,<0.4` from PyPI and prices a sample swap. Later runs reuse that environment or upgrade an older managed installation. Version 0.3.4 includes the bond quote and risk defaults and installs Helixio 0.2.3, which has the daily P&L cash fixes.

## Commands

| Command | What it does |
| --- | --- |
| `/helixio:setup` | Set up or check the local environment |
| `/helixio:price` | Price a swap, bond, FX forward or other supported trade |
| `/helixio:curve` | Build the synthetic USD SOFR curve and show its calibration residuals |
| `/helixio:risk` | Select risk measures by instrument, including DV01 and buckets for bonds and swaps, and CS01 for CDS |
| `/helixio:bloomberg` | Value a trade on authorized Bloomberg or internal API data |

You can also ask in your own words. The `helixio-integration` skill handles the request.

Explicit measures take priority. Price-only requests do not require risk measures.
If a calculation needs a clean bond quote and you omit it, the skill assumes
100.0 per 100 face and marks it as assumed. Curve valuations and requests
for observed quotes keep their own pricing basis.

## Examples

```
/helixio:price Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million
/helixio:price 4.5% semiannual ACT/ACT.ICMA USD bond issued 2025-05-15 due 2035-05-15, face USD 1 million
/helixio:risk Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million; Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25
```

On the synthetic market of 2026-09-25, the swap has an NPV of USD -134,296.91 and a DV01 of USD -4,557.54 per basis point.

Each report gives the terms, market source, valuation date, engine version and units. If a term is missing, Claude asks for it.

## Requirements

- Python 3.12 or later with its `venv` module, or [uv](https://docs.astral.sh/uv/)
- Permission for Claude to run local commands
- Access to PyPI or a mirror for the first setup

| Host | Status |
| --- | --- |
| macOS (Apple silicon) | Plugin integration tests passed with Helixio AI 0.3.4, Helixio 0.2.3 and Helixio Connect 0.3.0. The last interactive Claude Code test used Helixio AI 0.3.1. |
| Claude Code on Linux and Windows | Not tested yet |
| Claude Cowork | Not tested yet. It must allow local commands and package downloads. Bloomberg will not work unless the commands run on the Terminal workstation. |
| Claude Managed Agents | Not supported |

## Where files go

In Claude Code the environment is in the plugin's data folder. It survives plugin updates, and uninstalling the plugin deletes it by default. On other hosts setup uses `~/.local/share/helixio-plugin`, or `%LOCALAPPDATA%\helixio-plugin` on Windows.

Setup does not write to your personal skills. To keep the Helixio skills after removing the plugin, run `/helixio:setup persistent`. This uses a separate environment in a folder you choose.

Setup checks the ownership marker inside `venv` and refuses linked or unrecognized environments. If only the old parent marker exists, use `--python` to check that interpreter or choose a new `--data-dir`. Recovery retains a broken managed environment under `helixio-backup-*/venv` in the data directory.

## Market data

See [CONNECTORS.md](CONNECTORS.md). Claude shows you the planned request and asks before it connects to a real source, and asks separately before downloading historical data.

Synthetic values are for testing only. Verify results independently before relying on them.
