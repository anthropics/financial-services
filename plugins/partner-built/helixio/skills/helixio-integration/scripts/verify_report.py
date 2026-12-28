#!/usr/bin/env python3
"""Check that a Helixio result agrees with itself. This compares figures and never prices."""
from __future__ import annotations

import argparse
import json
import math
import sys

TOLERANCE = 1e-5
MEASURES = ("npv_usd", "dv01_usd_per_bp", "par_dv01_usd_per_bp")
KINDS = {"tenor": "swap", "coupon_percent": "bond", "usd_per_eur": "forward"}


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def kind(terms):
    return next((name for key, name in KINDS.items() if key in terms), "unknown")


def verify(result, order=None):
    problems = []

    def equal(label, left, right, tolerance=TOLERANCE):
        if not number(left) or not number(right):
            problems.append(f"{label}: a figure is missing")
        elif not math.isclose(left, right, rel_tol=1e-12, abs_tol=tolerance):
            problems.append(f"{label}: {left} differs from {right}")

    if result.get("status") not in ("priced", "built"):
        return [f"status is {result.get('status')!r}, so there is no result to report"]
    for key in ("as_of", "version", "market"):
        if not result.get(key):
            problems.append(f"{key} is missing")
    if result["status"] == "built":
        nodes = result.get("nodes") or []
        if not nodes:
            problems.append("the curve has no nodes")
        for node in nodes:
            label = f"node {node.get('tenor')}"
            if not node.get("date"):
                problems.append(f"{label}: date is missing")
            equal(f"{label} residual", node.get("par_residual_usd_per_million"), 0.0, 1e-6)
        return problems
    if not number(result.get("npv_usd")):
        problems.append("npv_usd is missing")
    if "dirty_per_100" in result:
        dirty, clean, accrued = (result.get(f"{k}_per_100") for k in ("dirty", "clean", "accrued"))
        if number(clean) and number(accrued):
            equal("dirty price against clean plus accrued", dirty, clean + accrued, 1e-9)
        else:
            problems.append("clean or accrued price is missing")
        face = result.get("trade", {}).get("face_usd")
        if number(face) and number(dirty):
            equal("bond NPV against dirty price", result.get("npv_usd"), dirty * face / 100)
    positions = result.get("positions")
    if positions is None:
        return problems + ([f"expected a book with {len(order)} positions"] if order else [])
    terms = result.get("trade", {}).get("positions", [])
    expected = [str(i) for i in range(1, len(terms) + 1)]
    if [p.get("id") for p in positions] != expected:
        problems.append("position ids do not follow the order of the trades")
    if order and [kind(t) for t in terms] != order:
        problems.append(f"position order is {[kind(t) for t in terms]}, expected {order}")
    for measure in MEASURES:
        if measure in result or any(measure in p for p in positions):
            values = [p.get(measure) for p in positions]
            total = math.fsum(values) if all(map(number, values)) else None
            equal(f"{measure} total against positions", result.get(measure), total)
    for label, item in [("book", result), *((f"position {p.get('id')}", p) for p in positions)]:
        if "par_dv01_usd_per_bp" in item or "sofr_buckets_usd_per_bp" in item:
            buckets = list((item.get("sofr_buckets_usd_per_bp") or {}).values())
            total = math.fsum(buckets) if buckets and all(map(number, buckets)) else None
            equal(f"{label} SOFR buckets against par DV01", total, item.get("par_dv01_usd_per_bp"))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", help="JSON file from helixio_ai ask, or - for stdin")
    parser.add_argument("--order", help="Requested sequence, such as swap,bond,forward")
    args = parser.parse_args(argv)
    try:
        if args.result == "-":
            data = json.load(sys.stdin)
        else:
            with open(args.result, encoding="utf-8") as file:
                data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError("expected one JSON object")
        problems = verify(data, args.order.lower().split(",") if args.order else None)
    except (OSError, ValueError) as exc:
        problems = [f"could not read the result: {exc}"]
    print(json.dumps({"consistent": not problems, "mismatches": problems}, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
