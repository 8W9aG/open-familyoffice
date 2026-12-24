"""Compute the recorded results for the paper on the capped shared pool (#3781).

``scripts/idle_capital_pool.py`` holds the four members' own runs under each rule of capital.
This study first checks the pool against its recorded backtest. It then asks four questions:

- Which change made the pool better than its parent: the football member's size, or the rest?
- Does the pool beat the football member alone?
- What is left when the football bets are settled at worse prices?
- How many trials, and how long a paper trade, does the ratio stand?

It writes ``papers/commodities-daily-four-drawn-rules-shared-pool/results.jsonl``.

    uv run python scripts/idle_capital_study.py --store <a store with every member's series>
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

# One BLAS thread a process: the workers share the cores, and more threads slow them down.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import past_risk_pool  # noqa: E402
from bonds_events_credit_study import _aggregate, _boot_sr_diff, _summary  # noqa: E402
from commodities_three_sleeves_study import (  # noqa: E402
    DAILY_BLOCK,
    MONTHLY_BLOCK,
    _drawdown,
)
from idle_capital_measures import (  # noqa: E402
    ALL_FOUR,
    END,
    FIXED,
    MINVAR,
    POOL,
    SAME,
    SPANS,
    THREE,
    Frame,
    bet_dates,
    cap_rows,
    cut,
    factor_rows,
    length_row,
    parent_gap,
    path_rows,
    record,
    shares,
    sharpe,
    split,
    trial_rows,
    window_rows,
    year_rows,
)
from idle_capital_pool import (  # noqa: E402
    FOOTBALL,
    MEMBERS,
    PARENT,
    PRICED,
    PRICES,
    TAKEN,
    UNIT,
    Book,
    at_price,
    quarters,
    swapped,
)

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import betting  # noqa: E402
from open_familyoffice.betting import betting_portfolios as bp  # noqa: E402
from open_familyoffice.schedule import DAILY  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / UNIT / "results.jsonl"
WORKERS = 6  # the processes that share the bootstraps and the football replays
SCALES = tuple(k / 4 for k in range(17))  # multiples of the price members' quarter: 0 to 4
RULES = (POOL, MINVAR, FIXED, FOOTBALL, THREE)


def span_rows(frames: Mapping[str, Frame]) -> list[dict[str, Any]]:
    """Each book and each member on each span, and the pool against football alone.

    Args:
        frames: The daily and the monthly series.

    Returns:
        The ``span`` rows, then the ``versus`` rows.
    """
    rows, versus, asked = [], [], []
    for freq, frame in frames.items():
        block = DAILY_BLOCK if freq == "daily" else MONTHLY_BLOCK
        for label, lo, hi in SPANS:
            ser, ppy = cut(frame, lo, hi)
            rf = ser["bills"]
            names = tuple(dict.fromkeys((*RULES, *MEMBERS)))
            rows.append({"kind": "span", "freq": freq, "span": label, "ppy": ppy,
                         "periods": len(rf), "bills": _summary(rf, 0 * rf, ppy)["cagr"],
                         "series": {n: _summary(ser[n], rf, ppy) for n in names}})  # fmt: skip
            if label == "before football":
                continue
            for other in (FOOTBALL, MINVAR, FIXED):
                asked.append((ser[POOL], ser[other], rf, ppy, block))
                versus.append({"kind": "versus", "freq": freq, "span": label, "other": other})
    with ProcessPoolExecutor(WORKERS) as pool:
        found = pool.map(_boot_sr_diff, *zip(*asked, strict=True))
        return rows + [{**row, **boot} for row, boot in zip(versus, found, strict=True)]


def split_rows(book: Book, held: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The gain over the parent, split between football's weight and the others'.

    Args:
        book: The members' runs.
        held: Each rule's path.

    Returns:
        One ``split`` row a span. ``cost`` is the parent's own cost of moving money, in ratio.
    """
    mixed = {
        (ball, rest): swapped(book.bills, book.excess,
                              {s: held[ball if s == FOOTBALL else rest].weights[s]
                               for s in MEMBERS})
        for ball in (POOL, MINVAR) for rest in (POOL, MINVAR)
    }  # fmt: skip
    series = {"|".join(k): v for k, v in mixed.items()}
    series |= {"bills": book.bills, "net": held[MINVAR].returns}
    frame = _aggregate(book.times, series, lambda t: t[:10])
    rows = []
    for label, lo, hi in SPANS:
        if label == "before football":
            continue
        ser, ppy = cut(frame, lo, hi)
        ratio = {k: sharpe(ser["|".join(k)] - ser["bills"], ppy) for k in mixed}
        rows.append({"kind": "split", "span": label, **split(ratio),
                     "ratio": {"|".join(k): v for k, v in ratio.items()},
                     "cost": ratio[MINVAR, MINVAR] - sharpe(ser["net"] - ser["bills"], ppy),
                     })  # fmt: skip
    return rows


def swap_rows(book: Book, held: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Each member's weight while it is in the market, and what its weight alone changes.

    Args:
        book: The members' runs.
        held: Each rule's path.

    Returns:
        One ``swap`` row a member: its mean weight in the parent and in the pool while it holds
        a position or a bet, and its excess return there in sum. ``first`` is the change of the
        full run's daily ratio when only its weight moves from the parent's to the pool's, and
        ``last`` when it moves after the other three.
    """
    base = {rule: dict(held[rule].weights) for rule in (MINVAR, POOL)}
    mixes = {"old": base[MINVAR], "new": base[POOL]}
    for sid in MEMBERS:
        mixes[f"first {sid}"] = {**base[MINVAR], sid: base[POOL][sid]}
        mixes[f"last {sid}"] = {**base[POOL], sid: base[MINVAR][sid]}
    series = {k: swapped(book.bills, book.excess, w) for k, w in mixes.items()}
    frame = _aggregate(book.times, {**series, "bills": book.bills}, lambda t: t[:10])
    ser, ppy = cut(frame, *SPANS[0][1:])
    ratio = {k: sharpe(ser[k] - ser["bills"], ppy) for k in mixes}
    rows = []
    for sid in MEMBERS:
        busy = np.array(book.rows[sid][2]) > 0
        rows.append({"kind": "swap", "member": sid,
                     "weight": {r: float(base[r][sid][busy].mean()) for r in base},
                     "points": {r: float(held[r].parts[sid].sum()) for r in base},
                     "first": ratio[f"first {sid}"] - ratio["old"],
                     "last": ratio["new"] - ratio[f"last {sid}"]})  # fmt: skip
    return rows


def member_rows(book: Book, pool: Any, daily: Frame, monthly: Frame) -> list[dict[str, Any]]:
    """Each member alone, and in the pool.

    Args:
        book: The members' runs.
        pool: The pool's path.
        daily: The daily series, with each member's part.
        monthly: The monthly series.

    Returns:
        One ``member`` row a member, then one ``parts`` row a span and one ``correlation`` row.
    """
    rows: list[dict[str, Any]] = []
    for sid in MEMBERS:
        rec, run = record(sid), book.runs[sid]
        ser, ppy = cut(daily, run.times[0][:10], END)
        ex = ser[sid] - ser["bills"]
        asked = np.array(run.exposures)  # in each of the member's own periods
        grant = pool.weights[sid][np.array(book.rows[sid][2]) > 0]
        rows.append({"kind": "member", "member": sid, "verdict": rec["verdict"],
                     "start": run.times[0][:10], "sharpe": sharpe(ex, ppy),
                     "a_year": float(ex.mean()) * ppy,
                     "t": sharpe(ex, ppy) * (len(ex) / ppy) ** 0.5,
                     "ex_vol": float(ex.std(ddof=1)) * ppy**0.5,
                     "drawdown": float(_drawdown(ser[sid]).min()),
                     "busy": float((asked > 0).mean()), "most": float(asked.max()),
                     "weight_when_busy": float(grant.mean())})  # fmt: skip
    for label, lo, hi in SPANS:
        ser, ppy = cut(daily, lo, hi)
        parts = {s: ser[f"part {s}"] for s in MEMBERS}
        risk, back = shares(parts)
        total = sum(parts.values())
        rows.append({"kind": "parts", "span": label, "risk": risk, "return": back,
                     "without": {s: sharpe(total - parts[s], ppy) for s in MEMBERS},
                     "a_year": {s: float(x.mean()) * ppy
                                for s, x in parts.items()}})  # fmt: skip
    for freq, frame in (("daily", daily), ("monthly", monthly)):
        ser, _ = cut(frame, ALL_FOUR, END)
        x = np.column_stack([ser[s] - ser["bills"] for s in MEMBERS])
        rows.append({"kind": "correlation", "freq": freq, "members": MEMBERS,
                     "matrix": np.corrcoef(x.T).tolist()})  # fmt: skip
    return rows


def scale_rows(daily: Frame) -> list[dict[str, Any]]:
    """The pool with its three price members at other sizes, and football as it is.

    Args:
        daily: The daily series, with each member's part.

    Returns:
        One ``scale`` row a span: the daily ratio at each multiple of the price members' size,
        and the multiple with the best ratio on known data.
    """
    rows = []
    for label, lo, hi in SPANS:
        if label == "before football":
            continue
        ser, ppy = cut(daily, lo, hi)
        ball = ser[f"part {FOOTBALL}"]
        rest = sum(ser[f"part {s}"] for s in PRICED)
        ratios = [sharpe(ball + k * rest, ppy) for k in SCALES]
        # The best mix's weights are in proportion to the inverse covariance times the means.
        # So the multiple is the second weight over the first.
        best = np.linalg.solve(np.cov(np.vstack([ball, rest])), [ball.mean(), rest.mean()])
        k = max(float(best[1] / best[0]), 0.0)
        rows.append({"kind": "scale", "span": label, "scales": SCALES, "ratios": ratios,
                     "best": k, "best_ratio": sharpe(ball + k * rest, ppy),
                     "corr": float(np.corrcoef(ball, rest)[0, 1])})  # fmt: skip
    return rows


def price_run(price: str, store: Path, at: datetime, bills: Sequence[dict[str, Any]]) -> Any:
    """The football member's run with its bets settled at one of ``PRICES``.

    Args:
        price: The price.
        store: The store, with the match tables.
        at: The time of the record.
        bills: The stored lines of the bill rate.

    Returns:
        The run.
    """
    reg = units.load()
    unit = reg.strategies[FOOTBALL]
    divisions = sorted({reg.tickers[t].sources[0].symbol for t in unit.tickers})
    matches = betting.load_matches(store, divisions, at)
    params = dict(unit.parameters)
    return betting.replay(matches, at_price(betting.step_for(unit), price), params, bills,
                          unit_stake=float(params["unit_stake"]))  # fmt: skip


def price_runs(store: Path, at: datetime, bills: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The football member's run at each of ``PRICES``, side by side.

    Args:
        store: The store, with the match tables.
        at: The time of the record.
        bills: The stored lines of the bill rate.

    Returns:
        Each run, by its price.
    """
    with ProcessPoolExecutor(WORKERS) as pool:
        jobs = {p: pool.submit(price_run, p, store, at, bills) for p in PRICES}
        return {p: job.result() for p, job in jobs.items()}


def price_rows(book: Book, kept: Mapping[str, Any], runs: Mapping[str, Any],
               at: datetime) -> list[dict[str, Any]]:  # fmt: skip
    """The pool, and football alone, with the bets at each price, as the harness judges them.

    Args:
        book: The members' runs.
        kept: What ``past_risk_pool.replay`` returned.
        runs: The football member's run at each price.
        at: The time of the record.

    Returns:
        One ``price`` row a price.
    """
    pool = units.load().portfolios[UNIT]
    rows = []
    for price, run in runs.items():
        replays = {**book.runs, FOOTBALL: run}
        ev = bp.evaluate(pool, replays, DAILY, at, bill_records=kept["bills"], seed=0)
        other = Book({"replays": replays, "bills": kept["bills"]})
        held = other.hold(pool)
        series = {POOL: held.returns, FOOTBALL: other.alone[FOOTBALL], "bills": other.bills,
                  THREE: other.bills + sum(held.parts[s] for s in PRICED)}  # fmt: skip
        frame = _aggregate(other.times, series, lambda t: t[:10])
        spans = {}
        for label, lo, hi in SPANS:
            ser, ppy = cut(frame, lo, hi)
            spans[label] = {n: _summary(ser[n], ser["bills"], ppy) for n in (POOL, FOOTBALL)}
        profit = np.array(run.unit_pnls)
        failed = {c.name: c.reason for c in ev.checks if not c.passed}
        rows.append({"kind": "price", "price": price, "bets": run.bets,
                     "profit": float(profit.mean()),
                     "profit_t": float(profit.mean() / profit.std(ddof=1) * len(profit) ** 0.5),
                     "verdict": ev.verdict, "dsr": ev.metrics["dsr"].value,
                     "failed": failed, "spans": spans})  # fmt: skip
        print(price, ev.verdict, round(spans["full"][POOL]["sharpe"], 3), flush=True)
    return rows


def main() -> None:  # long-function: one deterministic pass over the books, row kind by kind
    """Replay the members, hold them under each rule, and write ``results.jsonl``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    home = CACHE.parent / "paper-3781"
    parser.add_argument("--store", type=Path, default=home / "store")
    parser.add_argument("--runs", type=Path, default=home / "runs.pkl",
                        help="the file that keeps the members' runs")  # fmt: skip
    args = parser.parse_args()
    rec = record(UNIT)
    at = datetime.fromisoformat(rec["run"])
    print("replaying the four members, or reading their kept runs", flush=True)
    with patch.object(past_risk_pool, "UNIT", UNIT):
        kept = past_risk_pool.replay(args.store, at, args.runs)
    book, folios = Book(kept), units.load().portfolios
    held = {POOL: book.hold(folios[UNIT]), MINVAR: book.hold(folios[PARENT]),
            FIXED: book.hold(quarters(folios[UNIT]))}  # fmt: skip
    pool = held[POOL]
    recorded = {t: r for t, r, _ in rec["series"]}
    gap = max(abs(recorded[t] - r) for t, r in zip(book.times, pool.returns, strict=True))
    if gap > SAME or len(recorded) != len(book.times):
        raise SystemExit(f"the replay is {gap} from the record of {UNIT}: check the store")
    rows: list[dict[str, Any]] = [
        {"kind": "record", "verdict": rec["verdict"], "start": rec["start"][:10],
         "end": rec["end"][:10], "periods": rec["periods"], "net": rec["strategy, net"],
         "parent_net": record(PARENT)["strategy, net"], "parent_verdict": record(PARENT)["verdict"],
         "metrics": rec["metrics"], "checks": {c["name"]: c["reason"] for c in rec["checks"]},
         "failed": [c["name"] for c in rec["checks"] if not c["passed"]]},
        {"kind": "replay", "periods": len(book.times), "largest_gap": gap,
         "parent": parent_gap(book, held[MINVAR].returns),
         "cost": {n: p.cost for n, p in held.items()},
         "mean_weight": {n: {s: float(p.weights[s].mean()) for s in MEMBERS}
                         for n, p in held.items()}},
    ]  # fmt: skip
    series = {**{n: p.returns for n, p in held.items()}, "bills": book.bills, **book.alone,
              THREE: book.bills + sum(pool.parts[s] for s in PRICED),
              **{f"part {s}": pool.parts[s] for s in MEMBERS}}  # fmt: skip
    daily = _aggregate(book.times, series, lambda t: t[:10])
    monthly = _aggregate(book.times, series, lambda t: t[:7])
    print("the spans and their bootstraps", flush=True)
    rows += span_rows({"daily": daily, "monthly": monthly})
    rows += split_rows(book, held)
    rows += swap_rows(book, held)
    rows.append(bet_dates(book.runs[FOOTBALL]))
    rows += member_rows(book, pool, daily, monthly)
    rows += scale_rows(daily)
    rows += trial_rows(rec, pool.returns, book)
    rows += cap_rows(book, folios[UNIT])
    rows += window_rows(daily)
    rows += year_rows(daily)
    rows += factor_rows(book, pool.returns, args.store, at)
    print("the football bets at each price", flush=True)
    rows += price_rows(book, kept, price_runs(args.store, at, kept["bills"]), at)
    if next(r for r in rows if r.get("price") == TAKEN)["bets"] != rec["metrics"]["bets"]:
        raise SystemExit("the football member's own bets differ from the record's")
    rows.append(length_row(rows, monthly))
    rows += path_rows(monthly)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
