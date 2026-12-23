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
from dataclasses import replace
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
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _drawdown,
    _episode,
    _mask,
)
from eight_sources_study import COVID, GFC, _lo_sharpe, _ppy  # noqa: E402
from idle_capital_pool import (  # noqa: E402
    CAPPED,
    FOOTBALL,
    MEMBERS,
    PARENT,
    PRICED,
    PRICES,
    TAKEN,
    UNDER,
    UNIT,
    Book,
    at_price,
    quarters,
    swapped,
)

from open_familyoffice import betting, factors, metrics, units  # noqa: E402
from open_familyoffice import betting_portfolios as bp  # noqa: E402
from open_familyoffice.pooling.search import per_period  # noqa: E402
from open_familyoffice.pullcache import CACHE  # noqa: E402
from open_familyoffice.schedule import DAILY  # noqa: E402
from open_familyoffice.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / UNIT / "results.jsonl"
RECORDS = ROOT / "backtests"
SAME = 1e-6  # a record rounds its returns, so a replay can be this far from it
END = "2027-01-01"
BETS_FROM = "2005-07-29"  # the football member's first match date
ALL_FOUR = "2007-04-17"  # the high-yield member's first day, the last of the four to start
WORKERS = 6  # the processes that share the bootstraps and the football replays
SPANS = (
    ("full", "2000-10-03", END),
    ("before football", "2000-10-03", BETS_FROM),
    ("with football", BETS_FROM, END),
    ("all four", ALL_FOUR, END),
    ("2005-2015", BETS_FROM, "2016-01-01"),
    ("2016-2026", "2016-01-01", END),
    ("from 2019/20", "2019-08-01", END),
)
CAPS = (0.05, 0.1, 0.25, 0.5, 1.0)
SCALES = tuple(k / 4 for k in range(17))  # multiples of the price members' quarter: 0 to 4
TRIALS = (1, 2, 3, 5, 10, 20)
POOL, FIXED, MINVAR = "pool", "quarters", "minimum variance"
THREE = "price members"  # the pool with no football
RULES = (POOL, MINVAR, FIXED, FOOTBALL, THREE)

Frame = tuple[list[str], dict[str, np.ndarray]]  # the keys, and each series by name


def record(unit: str) -> dict[str, Any]:
    """A unit's recorded backtest.

    Args:
        unit: The strategy's or the portfolio's id.

    Returns:
        The record.
    """
    own = RECORDS / f"{unit}.json"
    path = own if own.is_file() else RECORDS / "portfolios" / f"{unit}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def cut(frame: Frame, lo: str, hi: str) -> tuple[dict[str, np.ndarray], float]:
    """A frame's series on one span, and its periods a year.

    Args:
        frame: The daily or the monthly series.
        lo: The span's first day.
        hi: The day after its last.

    Returns:
        The series, and the periods a year.
    """
    keys, ser = frame
    m = _mask(keys, lo, hi)
    inside = [k for k, x in zip(keys, m, strict=True) if x]
    monthly = len(inside[0]) == len("2026-01")
    return {k: v[m] for k, v in ser.items()}, MONTHLY_PPY if monthly else _ppy(inside)


def sharpe(ex: np.ndarray, ppy: float) -> float:
    """A Sharpe ratio a year.

    Args:
        ex: Returns over the bills.
        ppy: The periods a year.

    Returns:
        The ratio, or 0 when the returns never vary.
    """
    sd = float(ex.std(ddof=1))
    return float(ex.mean()) / sd * ppy**0.5 if sd > 0 else 0.0


def shares(parts: Mapping[str, np.ndarray]) -> tuple[dict[str, float], dict[str, float]]:
    """Each member's share of a book's variance and of its mean excess return.

    Args:
        parts: What each member adds in each period, by its id.

    Returns:
        The shares of the risk, then of the return. Each sums to 1.
    """
    x = np.column_stack(list(parts.values()))
    cov, mean = np.cov(x.T), x.mean(axis=0)
    return (dict(zip(parts, (cov.sum(1) / cov.sum()).tolist(), strict=True)),
            dict(zip(parts, (mean / mean.sum()).tolist(), strict=True)))  # fmt: skip


def split(ratio: Mapping[tuple[str, str], float]) -> dict[str, float]:
    """The gain from the parent's weights to the pool's, in two parts.

    The football member's weight can change first or last. Each part is the mean of the two
    orders, so the parts sum to the gain.

    Args:
        ratio: The Sharpe ratio by (whose football weight, whose other weights).

    Returns:
        The gain, and the part of the football weight and of the other weights.
    """
    old, new = (MINVAR, MINVAR), (POOL, POOL)
    ball, rest = (POOL, MINVAR), (MINVAR, POOL)  # one change each
    return {
        "gain": ratio[new] - ratio[old],
        "football": ((ratio[ball] - ratio[old]) + (ratio[new] - ratio[rest])) / 2,
        "others": ((ratio[rest] - ratio[old]) + (ratio[new] - ratio[ball])) / 2,
    }


def parent_gap(book: Book, returns: np.ndarray) -> dict[str, float]:
    """How closely the parent's weights on these runs give the parent's own record.

    Args:
        book: The members' runs.
        returns: The returns under the parent's weights.

    Returns:
        The periods that the two share, the share of them within ``SAME`` and the largest gap.
    """
    recorded = {t: r for t, r, _ in record(PARENT)["series"]}
    pairs = zip(book.times, returns, strict=True)
    gaps = np.array([abs(recorded[t] - r) for t, r in pairs if t in recorded])
    return {"shared": len(gaps), "same": float((gaps <= SAME).mean()),
            "largest_gap": float(gaps.max())}  # fmt: skip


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
        # The best mix of two assets has weights in proportion to the inverse covariance times
        # the means, so the multiple is the second weight over the first.
        best = np.linalg.solve(np.cov(np.vstack([ball, rest])), [ball.mean(), rest.mean()])
        k = max(float(best[1] / best[0]), 0.0)
        rows.append({"kind": "scale", "span": label, "scales": SCALES, "ratios": ratios,
                     "best": k, "best_ratio": sharpe(ball + k * rest, ppy),
                     "corr": float(np.corrcoef(ball, rest)[0, 1])})  # fmt: skip
    return rows


def trial_rows(rec: Mapping[str, Any], returns: np.ndarray, book: Book) -> list[dict[str, Any]]:
    """The deflated Sharpe ratio at more trials than the one that the record counts.

    The variance across the trials is that of the six recorded ratios: the four members', the
    parent's and the pool's.

    Args:
        rec: The pool's record.
        returns: The pool's returns.
        book: The members' runs.

    Returns:
        One ``trials`` row.
    """
    found = [record(s)["strategy, net"]["sharpe"] for s in (*MEMBERS, PARENT, UNIT)]
    var = float(np.var(found, ddof=1))
    each = per_period(var, book.times)
    ex = (returns - book.bills).tolist()
    values = {n: metrics.psr(ex) if n == 1 else metrics.dsr(ex, n, each) for n in TRIALS}
    return [{"kind": "trials", "ratios": found, "variance": var, "dsr": values,
             "recorded": rec["metrics"]["dsr"]}]  # fmt: skip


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


def cap_rows(book: Book, pool: units.Portfolio) -> list[dict[str, Any]]:
    """The pool with other caps on each member's capital.

    Args:
        book: The members' runs.
        pool: The portfolio.

    Returns:
        One ``cap`` row a cap.
    """
    rows = []
    for cap in CAPS:
        path = book.hold(replace(pool, cap=cap))
        frame = _aggregate(book.times, {"x": path.returns, "bills": book.bills}, lambda t: t[:10])
        ratio = {}
        for label, lo, hi in SPANS:
            ser, ppy = cut(frame, lo, hi)
            ratio[label] = sharpe(ser["x"] - ser["bills"], ppy)
        need = np.array(book.rows[FOOTBALL][2])
        rows.append({"kind": "cap", "cap": cap, "sharpe": ratio,
                     "drawdown": float(_drawdown(path.returns).min()),
                     "scaled": path.report["pool scaled down"],
                     "football_over": float(np.mean(need[need > 0] > cap)),
                     "football_most": float(need.max()),
                     "football_dates": int((need > 0).sum()),
                     "football_dates_over": int((need > cap).sum())})  # fmt: skip
    return rows


def window_rows(daily: Frame) -> list[dict[str, Any]]:
    """The deepest falls, and the pool and each member's part in the two crises.

    Args:
        daily: The daily series, with each member's part.

    Returns:
        The ``episode`` rows, then the ``window`` rows.
    """
    days, ser = daily
    rows: list[dict[str, Any]] = []
    for name in (POOL, FOOTBALL, MINVAR, THREE):
        found = _episode(days, ser[name])
        m = np.array([found["peak"] < d <= found["trough"] for d in days])
        parts = {s: float(ser[f"part {s}"][m].sum()) for s in MEMBERS}
        rows.append({"kind": "episode", "rule": name, **found, "pool_parts": parts})
    for name, (lo, hi) in (("covid", COVID), ("gfc", GFC)):
        m = np.array([lo <= d <= hi for d in days])
        rows.append({"kind": "window", "name": name, "first": lo, "last": hi,
                     "pool": float(np.prod(1 + ser[POOL][m]) - 1),
                     "football": float(np.prod(1 + ser[FOOTBALL][m]) - 1),
                     "parts": {s: float(ser[f"part {s}"][m].sum())
                               for s in MEMBERS}})  # fmt: skip
    return rows


def year_rows(daily: Frame) -> list[dict[str, Any]]:
    """Each calendar year's return, and each member's part of it.

    Args:
        daily: The daily series, with each member's part.

    Returns:
        One ``year`` row a year.
    """
    days, ser = daily
    rows = []
    for year in sorted({d[:4] for d in days}):
        m = np.array([d.startswith(year) for d in days])
        rows.append({"kind": "year", "year": year,
                     **{n: float(np.prod(1 + ser[n][m]) - 1) for n in (POOL, "bills")},
                     "parts": {s: float(ser[f"part {s}"][m].sum())
                               for s in MEMBERS}})  # fmt: skip
    return rows


def factor_rows(book: Book, returns: np.ndarray, store: Path, at: datetime) -> list[dict[str, Any]]:
    """The pool's loadings on the US stock factors, by the harness's own regression.

    Args:
        book: The members' runs.
        returns: The pool's returns.
        store: The store, with the factors.
        at: The time of the record.

    Returns:
        One ``factors`` row.
    """
    data = Store(store)
    lines = {s: data.records(s) for s in factors.SOURCES}
    stamps = [datetime.fromisoformat(t) for t in (book.times[0], *book.times)]
    fits = factors.fits(stamps, (returns - book.bills).tolist(), lines, at)
    return [{"kind": "factors", "fits": {k: {"value": v.value, "se": v.se}
                                         for k, v in fits.items()}}]  # fmt: skip


def length_row(rows: Sequence[Mapping[str, Any]], monthly: Frame) -> dict[str, Any]:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rows: The rows so far.
        monthly: The monthly series.

    Returns:
        One ``length`` row.
    """
    ratio: dict[str, float] = {}
    for label, lo, hi in SPANS:
        if label in ("with football", "2016-2026", "from 2019/20"):
            ser, _ = cut(monthly, lo, hi)
            found = _lo_sharpe(ser[POOL] - ser["bills"])
            ratio |= {label: found["naive"], f"{label}, lo": found["lo"]}
    ratio["half"] = ratio["with football"] / 2
    for row in rows:
        if row["kind"] == "price" and row["price"] in (CAPPED, UNDER):
            ratio[row["price"]] = row["spans"]["with football"][POOL]["sharpe"]
    return {"kind": "length", "ratio": ratio,
            "years": {k: PAPER_TRADE_CONST / v**2 for k, v in ratio.items()}}  # fmt: skip


def path_rows(monthly: Frame) -> list[dict[str, Any]]:
    """Month-end wealth of each book, and each member's part so far, for the figures.

    Args:
        monthly: The monthly series, with each member's part summed in the month.

    Returns:
        One ``path`` row a month.
    """
    months, ser = monthly
    names = (POOL, FOOTBALL, MINVAR, "bills")
    wealth = {n: np.cumprod(1 + ser[n]) for n in names}
    parts = {s: np.cumsum(ser[f"part {s}"]) for s in MEMBERS}
    return [{"kind": "path", "month": m, **{n: round(float(wealth[n][i]), 5) for n in names},
             "parts": {s: round(float(parts[s][i]), 5) for s in MEMBERS}}
            for i, m in enumerate(months)]  # fmt: skip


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
