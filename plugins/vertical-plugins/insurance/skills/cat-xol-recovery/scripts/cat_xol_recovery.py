#!/usr/bin/env python3
"""
cat_xol_recovery.py -- catastrophe excess-of-loss recovery calculator.

Finds the recovery-maximising hours-clause event aggregation for one named
event, then applies the per-occurrence layer, reinstatements, reinstatement
premium and annual aggregate, and reconciles against prior recoveries.

* Deterministic, standard library only (Python 3.10+).
* All money is exact (fractions.Fraction); rounding happens only for display.
* Exhaustive: every feasible allocation is enumerated, every tie is reported
  together with the exact range and count of admissible window start times.
* Losses with unresolved attribution are solved under every outcome.

Usage
  python3 cat_xol_recovery.py INPUT.json                 # markdown report
  python3 cat_xol_recovery.py INPUT.json --json          # machine-readable
  python3 cat_xol_recovery.py INPUT.json --cross-check   # + independent grid search
  python3 cat_xol_recovery.py --self-test                # bundled example, asserted results

Input schema: see ../references/input-schema.md and ../references/example-cat-event.json

The script calculates. It does not decide meteorological attribution, interpret
treaty wording, or agree, bill or commute a recovery -- those stay with people.
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from itertools import product
from pathlib import Path

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
ATTRIBUTIONS = ("confirmed", "excluded", "unresolved")


class InputError(ValueError):
    pass


# ---------------------------------------------------------------- parsing helpers
def money(x, what: str) -> Fraction:
    try:
        v = Fraction(str(x))
    except (ValueError, ZeroDivisionError):
        raise InputError(f"{what}: not a number: {x!r}") from None
    return v


def to_min(s, what: str) -> int:
    txt = str(s).strip().replace(" ", "T")
    if txt.endswith("Z"):
        txt = txt[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(txt)
    except ValueError:
        raise InputError(f"{what}: not an ISO-8601 timestamp: {s!r}") from None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    d = dt - EPOCH
    if d.seconds % 60 or d.microseconds:
        raise InputError(f"{what}: sub-minute precision is not supported: {s!r}")
    return d.days * 1440 + d.seconds // 60


def fmt_t(m: int) -> str:
    return (EPOCH + timedelta(minutes=m)).strftime("%Y-%m-%d %H:%M")


def fmt_m(x: Fraction, ccy: str = "") -> str:
    neg = x < 0
    c = math.floor(abs(x) * 100 + Fraction(1, 2))
    s = f"{c // 100:,}.{c % 100:02d}"
    approx = "" if abs(x) * 100 == c else "~"
    return f"{'-' if neg else ''}{approx}{ccy + ' ' if ccy else ''}{s}"


def cents(x: Fraction):
    """JSON-friendly exact representation."""
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


# ---------------------------------------------------------------- model
@dataclass(frozen=True)
class Loss:
    lid: str
    t: int
    amount: Fraction
    attribution: str
    native: str


@dataclass
class Model:
    name: str
    ccy: str
    event: str
    retention: Fraction
    limit: Fraction
    reinst_pcts: list
    premium_base: Fraction
    agg_cap: Fraction
    prior_recovered: Fraction
    prior_cash: Fraction | None
    prior_outstanding: Fraction | None
    H: int
    closed: bool
    step: int
    gap: int
    start_rule: str
    period_lo: int
    period_hi: int
    excluded_policy: str
    losses: list
    max_partitions: int
    notes: list


def load(cfg: dict) -> Model:
    notes: list[str] = []
    tr = cfg.get("treaty") or {}
    ccy = tr.get("currency", "EUR")
    R = money(tr["retention"], "treaty.retention")
    L = money(tr["limit"], "treaty.limit")
    if R < 0 or L <= 0:
        raise InputError("treaty.retention must be >= 0 and treaty.limit > 0")
    reinst = tr.get("reinstatements", [])
    pcts = [money(r.get("premium_pct", 100), f"treaty.reinstatements[{i}].premium_pct")
            for i, r in enumerate(reinst)]
    basis = tr.get("reinstatement_basis", "pro_rata_amount")
    if basis != "pro_rata_amount":
        raise InputError("Only reinstatement_basis = 'pro_rata_amount' is supported "
                         "(pro rata as to time needs a premium-earning assumption; compute it outside).")
    pbase = money(tr.get("premium_base", 0), "treaty.premium_base")
    if pcts and any(p > 0 for p in pcts) and pbase == 0:
        raise InputError("treaty.premium_base (e.g. minimum & deposit premium) is required for paid reinstatements")
    layered_total = L * (1 + len(pcts))
    agg = layered_total
    if tr.get("annual_aggregate") is not None:
        stated = money(tr["annual_aggregate"], "treaty.annual_aggregate")
        if stated != layered_total:
            notes.append(f"Stated annual aggregate {fmt_m(stated, ccy)} differs from limit x (1 + reinstatements) "
                         f"= {fmt_m(layered_total, ccy)}; the lower figure is applied.")
        agg = min(stated, layered_total)
    p0 = to_min(tr["period_start"], "treaty.period_start")
    p1 = to_min(tr["period_end"], "treaty.period_end") + 1440  # inclusive end date

    pr = cfg.get("prior") or {}
    prior_rec = money(pr.get("recovered", 0), "prior.recovered")
    prior_cash = money(pr["cash_received"], "prior.cash_received") if "cash_received" in pr else None
    prior_out = money(pr["outstanding"], "prior.outstanding") if "outstanding" in pr else None
    if prior_cash is not None and prior_out is not None and prior_cash + prior_out != prior_rec:
        notes.append("prior.cash_received + prior.outstanding does not equal prior.recovered -- reconcile before relying on the ledger.")
    if prior_rec > agg:
        raise InputError("prior.recovered exceeds the annual aggregate")

    hc = cfg.get("hours_clause") or {}
    H = int(hc.get("hours", 72)) * 60
    interval = hc.get("interval", "closed")
    if interval not in ("closed", "half_open"):
        raise InputError("hours_clause.interval must be 'closed' or 'half_open'")
    step = int(hc.get("start_step_minutes", 60))
    gap = int(hc.get("min_gap_minutes", 60))
    if step <= 0 or gap < 0:
        raise InputError("start_step_minutes must be > 0 and min_gap_minutes >= 0")
    if gap == 0 and interval == "closed":
        notes.append("min_gap_minutes = 0 with closed windows lets consecutive windows share their boundary instant.")
    start_rule = hc.get("start_rule", "any")
    if start_rule not in ("any", "not_before_first_loss_slot"):
        raise InputError("hours_clause.start_rule must be 'any' or 'not_before_first_loss_slot'")

    pol = cfg.get("excluded_loss_policy", "ignore")
    if pol not in ("ignore", "standalone"):
        raise InputError("excluded_loss_policy must be 'ignore' or 'standalone'")

    losses = []
    seen = set()
    for i, d in enumerate(cfg.get("losses") or []):
        lid = str(d.get("id", f"#{i + 1}"))
        if lid in seen:
            raise InputError(f"duplicate loss id {lid}")
        seen.add(lid)
        amt = money(d["amount"], f"losses[{lid}].amount")
        cur = d.get("currency", ccy)
        if cur != ccy:
            if "fx_rate" not in d:
                raise InputError(f"losses[{lid}]: currency {cur} needs an fx_rate to {ccy}")
            rate = money(d["fx_rate"], f"losses[{lid}].fx_rate")
            conv = amt * rate
            native = f"{cur} {fmt_m(amt)} x {d['fx_rate']}"
        else:
            conv, native = amt, f"{ccy} {fmt_m(amt)}"
        att = d.get("attribution", "confirmed")
        if att not in ATTRIBUTIONS:
            raise InputError(f"losses[{lid}].attribution must be one of {ATTRIBUTIONS}")
        ev = d.get("event")
        if ev is not None and cfg.get("event") and ev != cfg["event"] and att != "excluded":
            notes.append(f"{lid} names event '{ev}', not '{cfg['event']}'; treated as excluded.")
            att = "excluded"
        t = to_min(d["timestamp"], f"losses[{lid}].timestamp")
        if not (p0 <= t < p1):
            notes.append(f"{lid} falls outside the treaty period and is treated as excluded.")
            att = "excluded"
        losses.append(Loss(lid, t, conv, att, native))
    if not losses:
        raise InputError("no losses supplied")
    if sum(1 for x in losses if x.attribution == "unresolved") > 8:
        raise InputError("more than 8 unresolved losses (2^n scenarios); resolve some first")

    return Model(cfg.get("treaty", {}).get("name", "treaty"), ccy, cfg.get("event", ""), R, L, pcts, pbase,
                 agg, prior_rec, prior_cash, prior_out, H, interval == "closed", step, gap, start_rule, p0, p1,
                 pol, sorted(losses, key=lambda x: (x.t, x.lid)), int(cfg.get("max_partitions", 500_000)), notes)


# ---------------------------------------------------------------- window geometry
def inside(m: Model, s: int, t: int) -> bool:
    return s <= t <= s + m.H if m.closed else s <= t < s + m.H


def window_starts(m: Model, E: list, i: int, j: int) -> list[int]:
    """Grid starts whose window holds exactly E[i..j] among eligible losses."""
    tmin, tmax = E[i].t, E[j].t
    lo = tmax - m.H if m.closed else tmax - m.H + 1
    if m.start_rule == "not_before_first_loss_slot":
        lo = max(lo, (tmin // m.step) * m.step)
    lo = max(lo, m.period_lo)
    first = -(-lo // m.step) * m.step
    out = []
    for s in range(first, tmin + 1, m.step):
        if s + m.H > m.period_hi:
            break
        if not all(inside(m, s, E[k].t) for k in (i, j)):
            continue
        if i > 0 and inside(m, s, E[i - 1].t):
            continue
        if j + 1 < len(E) and inside(m, s, E[j + 1].t):
            continue
        out.append(s)
    return out


def count_sequences(S: list[list[int]], sep: int):
    """Count start tuples s_1<...<s_k (s_i in S[i], s_{i+1} >= s_i + sep); per-window admissible ranges."""
    k = len(S)
    if k == 0:
        return 1, []
    f = [[1] * len(S[0])]
    for a in range(1, k):
        pre = [0]
        for v in f[a - 1]:
            pre.append(pre[-1] + v)
        f.append([pre[bisect.bisect_right(S[a - 1], s - sep)] for s in S[a]])
    b: list = [None] * k
    b[k - 1] = [1] * len(S[k - 1])
    for a in range(k - 2, -1, -1):
        nxt, nb = S[a + 1], b[a + 1]
        suf = [0] * (len(nxt) + 1)
        for idx in range(len(nxt) - 1, -1, -1):
            suf[idx] = suf[idx + 1] + nb[idx]
        b[a] = [suf[bisect.bisect_left(nxt, s + sep)] for s in S[a]]
    total = sum(f[k - 1])
    ranges = []
    for a in range(k):
        ok = [s for s, x, y in zip(S[a], f[a], b[a]) if x * y]
        ranges.append((ok[0], ok[-1], len(ok)) if ok else None)
    return total, ranges


# ---------------------------------------------------------------- financials
def layers_after_prior(m: Model):
    caps = [m.limit] + [m.limit] * len(m.reinst_pcts)
    pcts = [Fraction(0)] + list(m.reinst_pcts)
    rem = list(caps)
    left = m.prior_recovered
    prior_rp = Fraction(0)
    for i in range(len(rem)):
        d = min(left, rem[i])
        rem[i] -= d
        left -= d
        prior_rp += d / m.limit * pcts[i] / 100 * m.premium_base
    return rem, pcts, prior_rp


def settle(m: Model, occs: list):
    """occs: list of (label, first_t, ground_up). Erodes the aggregate in order of first loss."""
    rem, pcts, _ = layers_after_prior(m)
    agg_left = m.agg_cap - m.prior_recovered
    rows = []
    tot = dict(gross=Fraction(0), rp=Fraction(0), cap_lost=Fraction(0), agg_lost=Fraction(0))
    for label, t0, ground in sorted(occs, key=lambda o: (o[1], o[0])):
        excess = max(ground - m.retention, Fraction(0))
        layer = min(excess, m.limit)
        want = min(layer, agg_left)
        left, rp, draws = want, Fraction(0), []
        for i in range(len(rem)):
            d = min(left, rem[i])
            if d:
                rem[i] -= d
                left -= d
                rp += d / m.limit * pcts[i] / 100 * m.premium_base
                draws.append(("initial" if i == 0 else f"reinstatement {i}", d))
        paid = want - left
        agg_left -= paid
        rows.append(dict(occurrence=label, first_loss=fmt_t(t0), ground_up=ground, excess=excess,
                         layer_recovery=layer, recovery=paid, draws=draws, reinstatement_premium=rp,
                         net=paid - rp, lost_to_occurrence_limit=excess - layer, lost_to_aggregate=layer - paid))
        tot["gross"] += paid
        tot["rp"] += rp
        tot["cap_lost"] += excess - layer
        tot["agg_lost"] += layer - paid
    tot["net"] = tot["gross"] - tot["rp"]
    tot["residual_by_layer"] = [("initial" if i == 0 else f"reinstatement {i}", r) for i, r in enumerate(rem)]
    tot["residual"] = min(sum(rem), agg_left)
    return rows, tot


# ---------------------------------------------------------------- solver (method 1)
def solve(m: Model, E: list, extra: list):
    """E: eligible (aggregable) losses sorted by time. extra: losses that are their own occurrence."""
    n = len(E)
    cache: dict = {}

    def starts(i, j):
        if (i, j) not in cache:
            cache[(i, j)] = window_starts(m, E, i, j)
        return cache[(i, j)]

    parts: list = []

    def rec(i, blocks):
        if i == n:
            parts.append(tuple(blocks))
            if len(parts) > m.max_partitions:
                raise InputError(f"more than {m.max_partitions:,} candidate allocations; merge losses that share "
                                 "a timestamp or raise max_partitions")
            return
        for j in range(i, n):
            if j > i:
                span = E[j].t - E[i].t
                if span > m.H or (not m.closed and span >= m.H):
                    break
                if not starts(i, j):
                    continue
            blocks.append((i, j))
            rec(j + 1, blocks)
            blocks.pop()

    rec(0, [])
    sep = m.H + m.gap
    results = []
    for blocks in parts:
        wins = [(i, j) for i, j in blocks if j > i]
        total, ranges = count_sequences([starts(i, j) for i, j in wins], sep)
        if total == 0:
            continue
        occs = [("+".join(x.lid for x in E[i:j + 1]), E[i].t, sum((x.amount for x in E[i:j + 1]), Fraction(0)))
                for i, j in blocks]
        occs += [(x.lid, x.t, x.amount) for x in extra]
        rows, tot = settle(m, occs)
        key = " | ".join("{" + "+".join(x.lid for x in E[i:j + 1]) + "}" for i, j in blocks)
        results.append(dict(key=key, tuples=total, rows=rows, tot=tot,
                            windows=[dict(losses="+".join(x.lid for x in E[i:j + 1]),
                                          start_from=fmt_t(r[0]), start_to=fmt_t(r[1]),
                                          end_from=fmt_t(r[0] + m.H), end_to=fmt_t(r[1] + m.H),
                                          admissible_starts=r[2]) for (i, j), r in zip(wins, ranges)]))
    results.sort(key=lambda r: (-r["tot"]["gross"], r["key"]))
    return results


# ---------------------------------------------------------------- independent cross-check (method 2)
def grid_search(m: Model, E: list, extra: list, kmax: int = 3, grid_limit: int = 600):
    """Walk window start tuples on the grid; derive the partition geometrically. Small inputs only."""
    if not E:
        occs = [(x.lid, x.t, x.amount) for x in extra]
        return {"": [1, settle(m, occs)[1]["gross"]]}
    lo = max(E[0].t - m.H, m.period_lo)
    lo = -(-lo // m.step) * m.step
    hi = E[-1].t
    grid = list(range(lo, hi + 1, m.step))
    if len(grid) > grid_limit:
        raise InputError(f"cross-check grid too large ({len(grid)} starts > {grid_limit})")
    sep = m.H + m.gap
    found: dict = {}

    def record(starts):
        wins = []
        for s in starts:
            if s + m.H > m.period_hi:
                return
            mem = [x for x in E if inside(m, s, x.t)]
            if len(mem) < 2:
                return
            if m.start_rule == "not_before_first_loss_slot" and s < (mem[0].t // m.step) * m.step:
                return
            wins.append(mem)
        cov = [x for w in wins for x in w]
        if len(cov) != len(set(cov)):
            return
        blocks = wins + [[x] for x in E if x not in cov]
        blocks.sort(key=lambda b: b[0].t)
        key = " | ".join("{" + "+".join(x.lid for x in b) + "}" for b in blocks)
        if key not in found:
            occs = [("+".join(x.lid for x in b), b[0].t, sum((x.amount for x in b), Fraction(0))) for b in blocks]
            occs += [(x.lid, x.t, x.amount) for x in extra]
            found[key] = [0, settle(m, occs)[1]["gross"]]
        found[key][0] += 1

    def walk(prefix, k):
        if len(prefix) == k:
            record(prefix)
            return
        first = grid[0] if not prefix else prefix[-1] + sep
        for s in grid:
            if s >= first:
                walk(prefix + [s], k)

    record([])
    for k in range(1, min(kmax, len(E) // 2) + 1):
        walk([], k)
    return found


# ---------------------------------------------------------------- driver
def run(cfg: dict, cross_check: bool = False) -> dict:
    m = load(cfg)
    unresolved = [x for x in m.losses if x.attribution == "unresolved"]
    _, _, prior_rp = layers_after_prior(m)
    scenarios = []
    for combo in product((True, False), repeat=len(unresolved)):
        inc = {x.lid for x, c in zip(unresolved, combo) if c}
        E = [x for x in m.losses if x.attribution == "confirmed" or x.lid in inc]
        excl = [x for x in m.losses if x not in E]
        extra = excl if m.excluded_policy == "standalone" else []
        res = solve(m, E, extra)
        label = ", ".join(f"{x.lid} {'included' if c else 'excluded'}" for x, c in zip(unresolved, combo)) or "base"
        best = res[0]["tot"]["gross"] if res else Fraction(0)
        optimal = [r for r in res if r["tot"]["gross"] == best]
        sc = dict(scenario=label, eligible=[x.lid for x in E], excluded=[x.lid for x in excl],
                  optimal_gross=best, optimal=optimal, ranked=res, feasible_allocations=len(res))
        if cross_check:
            g = grid_search(m, E, extra)
            mine = {r["key"]: [r["tuples"], r["tot"]["gross"]] for r in res}
            sc["cross_check"] = dict(agrees=(g == mine), grid_allocations=len(g),
                                     note="" if len(E) // 2 <= 3 else "grid search limited to 3 windows")
        scenarios.append(sc)
    return dict(model=m, prior_rp=prior_rp, scenarios=scenarios)


def report_md(out: dict) -> str:
    m: Model = out["model"]
    c = m.ccy
    L = []
    w = L.append
    w(f"# Cat XOL recovery -- {m.name}" + (f" -- event: {m.event}" if m.event else ""))
    w("")
    w("> Calculation for review by a qualified professional. Not an agreed, billed or collected recovery.")
    w("")
    w("## Terms and settings applied")
    w("")
    w("| Item | Value |\n|---|---|")
    w(f"| Layer | {fmt_m(m.limit, c)} xs {fmt_m(m.retention, c)} per occurrence |")
    w(f"| Reinstatements | {len(m.reinst_pcts)} at " + (", ".join(f'{p}%' for p in m.reinst_pcts) or "n/a")
      + f" pro rata as to amount, premium base {fmt_m(m.premium_base, c)} |")
    w(f"| Annual aggregate | {fmt_m(m.agg_cap, c)} |")
    rem, _, _ = layers_after_prior(m)
    w(f"| Prior recoveries | {fmt_m(m.prior_recovered, c)}; remaining by layer: "
      + "; ".join(f"{('initial' if i == 0 else f'reinst. {i}')} {fmt_m(r, c)}" for i, r in enumerate(rem)) + " |")
    w(f"| Hours clause | {m.H // 60} h, {'closed [T, T+H]' if m.closed else 'half-open [T, T+H)'}, "
      f"starts every {m.step} min, next window starts >= {m.gap} min after previous ends, start rule: {m.start_rule} |")
    w(f"| Excluded-loss policy | {m.excluded_policy} |")
    w("")
    w("## Losses")
    w("")
    w(f"| ID | Timestamp (UTC) | Native | {c} | Attribution |\n|---|---|---|---|---|")
    for x in m.losses:
        w(f"| {x.lid} | {fmt_t(x.t)} | {x.native} | {fmt_m(x.amount)} | {x.attribution} |")
    for sc in out["scenarios"]:
        w("")
        w(f"## Scenario: {sc['scenario']}")
        w("")
        w(f"Eligible: {', '.join(sc['eligible']) or '-'} | excluded: {', '.join(sc['excluded']) or '-'} | "
          f"feasible allocations: {sc['feasible_allocations']} | optimal allocations: {len(sc['optimal'])}")
        if "cross_check" in sc:
            cc = sc["cross_check"]
            w("")
            w(f"Independent grid cross-check: {'AGREES' if cc['agrees'] else 'DISAGREES'} "
              f"({cc['grid_allocations']} allocations){' -- ' + cc['note'] if cc['note'] else ''}")
        for n, r in enumerate(sc["optimal"], 1):
            t = r["tot"]
            w("")
            w(f"### Optimal allocation {n}: {r['key']}  ({r['tuples']:,} admissible start-time combinations)")
            w("")
            if r["windows"]:
                w("| Window | Start (UTC) from .. to | End (UTC) from .. to | Starts |\n|---|---|---|---|")
                for wd in r["windows"]:
                    w(f"| {{{wd['losses']}}} | {wd['start_from']} .. {wd['start_to']} | {wd['end_from']} .. {wd['end_to']} "
                      f"| {wd['admissible_starts']} |")
                w("")
            w(f"| Occurrence | Ground-up | Layer | Drawn from | RP | Net |\n|---|---|---|---|---|---|")
            for row in r["rows"]:
                dr = "; ".join(f"{k} {fmt_m(v)}" for k, v in row["draws"]) or "-"
                w(f"| {{{row['occurrence']}}} | {fmt_m(row['ground_up'])} | {fmt_m(row['layer_recovery'])} | {dr} | "
                  f"{fmt_m(row['reinstatement_premium'])} | {fmt_m(row['net'])} |")
            w("")
            w(f"**Gross {fmt_m(t['gross'], c)} | reinstatement premium {fmt_m(t['rp'], c)} | net {fmt_m(t['net'], c)} | "
              f"residual aggregate {fmt_m(t['residual'], c)}** "
              f"(lost to occurrence limit {fmt_m(t['cap_lost'])}; lost to aggregate {fmt_m(t['agg_lost'])})")
        nxt = [r for r in sc["ranked"] if r not in sc["optimal"]][:5]
        if nxt:
            w("")
            w("Next-best allocations: " + "; ".join(f"{r['key']} = {fmt_m(r['tot']['gross'])}" for r in nxt))
        if sc["optimal"]:
            t = sc["optimal"][0]["tot"]
            w("")
            w("**Ledger (this scenario)**")
            w("")
            w("| Line | Amount | Status |\n|---|---|---|")
            w(f"| Prior recoveries | {fmt_m(m.prior_recovered, c)} | contractual |")
            if m.prior_cash is not None:
                w(f"| of which cash received | {fmt_m(m.prior_cash, c)} | cash |")
            if m.prior_outstanding is not None:
                w(f"| of which outstanding | {fmt_m(m.prior_outstanding, c)} | receivable |")
            w(f"| This event gross | {fmt_m(t['gross'], c)} | estimate |")
            w(f"| This event reinstatement premium | {fmt_m(t['rp'], c)} | estimate |")
            w(f"| This event net | {fmt_m(t['net'], c)} | estimate |")
            w(f"| Aggregate used / residual | {fmt_m(m.prior_recovered + t['gross'], c)} / {fmt_m(t['residual'], c)} | |")
            w(f"| Reinstatement premium for the year | {fmt_m(out['prior_rp'] + t['rp'], c)} | estimate |")
    if m.notes:
        w("")
        w("## Notes")
        for n in m.notes:
            w(f"- {n}")
    w("")
    return "\n".join(L)


def to_jsonable(out: dict) -> dict:
    def conv(o):
        if isinstance(o, Fraction):
            return {"exact": cents(o), "display": fmt_m(o)}
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items() if k != "model"}
        if isinstance(o, (list, tuple)):
            return [conv(v) for v in o]
        return o
    return dict(notes=out["model"].notes, prior_reinstatement_premium=conv(out["prior_rp"]),
                scenarios=conv(out["scenarios"]))


def self_test() -> int:
    ex = Path(__file__).resolve().parents[1] / "references" / "example-cat-event.json"
    out = run(json.loads(ex.read_text()), cross_check=True)
    want = {
        "L4 included": (Fraction(11_650_000), Fraction(1_158_000), Fraction(10_492_000), Fraction(350_000),
                        {"{L1+L2+L3} | {L4+L5}": 165, "{L1+L2} | {L3+L4+L5}": 406}),
        "L4 excluded": (Fraction(6_150_000), Fraction(498_000), Fraction(5_652_000), Fraction(5_850_000),
                        {"{L1} | {L2+L3+L5}": 9}),
    }
    ok = True
    for sc in out["scenarios"]:
        g, rp, net, res, ties = want[sc["scenario"]]
        t = sc["optimal"][0]["tot"]
        got_ties = {r["key"]: r["tuples"] for r in sc["optimal"]}
        checks = [t["gross"] == g, t["rp"] == rp, t["net"] == net, t["residual"] == res,
                  got_ties == ties, sc["cross_check"]["agrees"],
                  all(r["tot"]["gross"] == g and r["tot"]["rp"] == rp for r in sc["optimal"])]
        print(f"{sc['scenario']}: {'PASS' if all(checks) else 'FAIL'} {checks}")
        ok &= all(checks)
    print("SELF-TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("input", nargs="?", help="input JSON file")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of markdown")
    ap.add_argument("--cross-check", action="store_true", help="also run the independent grid search")
    ap.add_argument("--self-test", action="store_true", help="run the bundled example and assert results")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.input:
        ap.error("input JSON is required (or use --self-test)")
    try:
        out = run(json.loads(Path(a.input).read_text()), cross_check=a.cross_check)
    except (InputError, KeyError) as e:
        print(f"INPUT ERROR: {e}", file=sys.stderr)
        return 2
    print(json.dumps(to_jsonable(out), indent=2) if a.json else report_md(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
