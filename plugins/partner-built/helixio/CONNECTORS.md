# Connectors

This plugin has no MCP server and needs no API key. It runs Helixio locally and uses synthetic data unless you ask for a real source.

| Source | Use it for | Needs |
| --- | --- | --- |
| Synthetic | Testing, examples and learning | Nothing |
| Bloomberg Terminal | An authorized quote or close | A Windows workstation with 64-bit Python and a signed-in Terminal on the same machine |
| Internal API | Your own market data server | Its URL, a mapping file and permission to use it |

Your vendor and data agreements still apply. Keep vendor values on authorized machines and out of files, logs, commits and examples.

`doctor` shows only whether the Bloomberg Python package is installed. It says nothing about a Terminal connection or entitlements.

The code below runs with the interpreter from setup. The steps run in order in one Python process.

## 1. Plan the request offline

Agree the trade, the exact valuation date and the source first. Then run the book on Connect's in-memory transport. It lists what the live source would request without opening a connection. Its values are invented, so never report a price from this step.

<!-- test: plan -->
```python
import datetime as dt

import helixio as hlx
from helixio_connect import BloombergSource, synthetic_transport

valuation_date = dt.date(2026, 11, 17)


def build_book():
    swap = hlx.templates.get("USD-SOFR-OIS").vanilla_swap(
        valuation_date, "5Y", side="receiver", notional=10_000_000, fixed_rate=0.04
    )
    return hlx.Book([("swap", swap, 1.0)])


def plan(book, date):
    offline = synthetic_transport(date)
    market = hlx.MarketContext(date).with_data_source(BloombergSource(transport=offline))
    try:
        book.attach_market(market)
    except hlx.SnapshotError as error:
        print("Not in the synthetic data:", error.gaps.to_dict())
    return list(offline.requests)


def describe(requests):
    total = 0
    for request in requests:
        count = len(request.securities) * len(request.fields)
        if hasattr(request, "start"):
            days = sum(
                (request.start + dt.timedelta(n)).weekday() < 5
                for n in range((request.end - request.start).days + 1)
            )
            count *= days
            print(f"HISTORY {request.start} to {request.end}, daily, up to {count} observations")
        else:
            print(f"CURRENT up to {count} values")
        print("  securities:", ", ".join(request.securities))
        print("  fields:", ", ".join(request.fields))
        total += count
    print("Estimated total:", total)


requests = plan(build_book(), valuation_date)
describe(requests)
```

## 2. Ask for approval

Show the user the source, valuation date and plan. Ask two separate questions where both apply:

1. **Connection.** May I connect to this source for this task?
2. **Historical data.** Needed if the plan has any `HISTORY` line that covers more than one security, field or day. State the date range, frequency, securities, fields and estimated number of observations. Say that the download may count against the Bloomberg allowance, and that the estimate cannot predict exact usage.

A past valuation date usually needs historical data for a whole curve. A trade that has already started can also need its past fixings.

A signed-in Terminal, an installed package or the `/helixio:bloomberg` command is not approval. If the user declines or does not answer, stay offline. Ask again before widening the scope or repeating a download.

## 3. Value the trade after approval

**`attach_market` sends the requests immediately.** Do not create the live source or attach it before approval.

On the Bloomberg workstation, add the Bloomberg extra once with `PYTHON -m pip install "helixio-connect[bloomberg]==0.3.0"`.

<!-- test: live -->
```python
import logging

from helixio_connect import IncompleteMarketData


class Notices(logging.Handler):
    """Count supplementary warnings without copying provider values."""

    def __init__(self):
        super().__init__(logging.WARNING)
        self.count = 0

    def emit(self, record):
        message = record.getMessage()
        if not message.startswith("Bloomberg may impose"):  # The general allowance notice.
            self.count += 1


def report_inputs(report):
    for issue in report.substituted:
        print("Substitution:", issue)
    for issue in report.omitted:
        print("Omission:", issue)


def value(book, date, source, name, *, exact=False):
    notices, log = Notices(), logging.getLogger("helixio_connect")
    npv = None
    log.addHandler(notices)
    try:
        book.attach_market(hlx.MarketContext(date).with_data_source(source))
        report = source.last_report
        if report is not None and not report.omitted and not (exact and report.substituted):
            npv = book.npv()
    except hlx.SourceError as error:
        if not isinstance(error.__cause__, IncompleteMarketData):
            raise
        # Connect refuses a curve with missing points. List all of them.
        report = error.__cause__.report
    finally:
        log.removeHandler(notices)
    print("Source:", name)
    print("Valuation date:", date)
    print("Helixio:", hlx.__version__)
    if report is None:
        print("PRICE WITHHELD. No fetch report for this valuation.")
        return None
    report_inputs(report)
    if notices.count:
        print("Connect warnings:", notices.count)
    if exact and report.substituted:
        print("PRICE WITHHELD. Exact observations requested.")
        return None
    if report.omitted or npv is None:
        print("PRICE WITHHELD. Review missing market data.")
        return None
    print("NPV (USD):", npv)
    return npv


def value_with_accepted_gaps(book, date, source):
    """Price despite the listed problems. The source reuses its answers, so nothing is downloaded."""
    source.incomplete = "warn"
    book.attach_market(hlx.MarketContext(date).with_data_source(source))
    report_inputs(source.last_report)
    return book.npv()


live_book, live_source = build_book(), BloombergSource()
value(live_book, valuation_date, live_source, "Bloomberg Terminal")
```

Read `source.last_report` after every fetch, including cached requests. Disclose each supported substitution with its key and reason beside the valuation, even when no warning was logged. Logging is supplementary. A substitution alone permits pricing. For an exact close or a request for exact observations, pass `exact=True` and stop on any substitution.

If the price is withheld, show the user every problem and stop. Only for reported omissions, after the user accepts every listed gap, call `value_with_accepted_gaps` with the same source and repeat the problems beside the price. A missing report requires investigation.

Use a new market and source for each approved request. Do not print the quotes.

## Internal API

Use `CustomApiSource` with the user's URL and mapping file. It never opens Bloomberg. Plan it with an empty in-memory transport, get approval, then pass `internal_source(...)` and its name to `value` from step 3 in place of the Bloomberg source. Pass the name of the environment variable that holds the token, never the token itself.

<!-- test: internal -->
```python
from helixio_connect import CustomApiSource, FakeTransport


def plan_internal(book, date, url, mapping):
    offline = FakeTransport()
    source = CustomApiSource(url, mapping=mapping, transport=offline)
    try:
        book.attach_market(hlx.MarketContext(date).with_data_source(source))
    except hlx.SnapshotError:
        pass  # The empty transport answers nothing. Only its request list matters.
    return list(offline.requests)


def internal_source(url, mapping, token_env=None):
    return CustomApiSource(url, mapping=mapping, token_env=token_env)
```

## When data is missing

| What happens | What to do |
| --- | --- |
| Any `hlx.SourceError` that `value` raises | The source failed, for example because no Terminal is reachable. Report it and stop. |
| `hlx.SnapshotError` | Some inputs were not supplied. List every item in `error.gaps` and stop. |
| Price withheld | List missing inputs or the missing report and stop. |
| No close on the requested date | Say so and ask the user for another date. Do not choose one. |
| The user declines | Stay offline. Offer a synthetic example only if it is clearly labelled as one. |

Never silently change the valuation date, invent a quote or fall back to synthetic values.
