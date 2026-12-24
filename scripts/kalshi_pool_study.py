"""Compute the recorded results for the paper on ``kalshi-daily-fade-maker-yield-pool`` (#4021).

The study replays each member through the harness once, and keeps its run and its positions in
a cache. Every measure then reads the cache. The pool never cuts a request, so its return is
the bill return plus each member's excess return. The study checks that against the record.

It writes ``papers/kalshi-daily-fade-maker-yield-pool/results.jsonl``:

    uv run python scripts/kalshi_pool_study.py --store <a store with the Kalshi series>

No run here is a new trial. Each one describes the recorded pool on known data.
"""

from __future__ import annotations

import argparse
import json
import pickle
import shutil
import statistics
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kalshi_pool_measures as km  # noqa: E402
import studentised_gap  # noqa: E402
from taker_flow_fade_measures import SHARPE_YEARS  # noqa: E402

from open_familyoffice.evaluation.stats.metrics import dsr, psr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "kalshi-daily-fade-maker-yield-pool"
RECORD = ROOT / "backtests" / "portfolios" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
HOME = Path.home() / ".cache" / "open-familyoffice" / "paper-4021"
FADE, MAKER, YIELD = ("kalshi-quiet-day-vwap-reversal", "kalshi-macro-yes-optimism-early-maker",
                      "kalshi-payrolls-two-year-yield")  # fmt: skip
MEMBERS = (FADE, MAKER, YIELD)
# The members of the parent, kalshi-daily-fade-optimism-equal.
OLD = ("kalshi-daily-reversal", "kalshi-macro-yes-optimism-maker", "kalshi-gdp-favourites")
TAKERS = (FADE, YIELD)  # the members that pay the taker's price
CAPITAL = 100_000.0  # harness.CAPITAL, which the tests compare
YEAR = 365.25  # Kalshi trades every day, so a period is a calendar day
WORKERS = 3
DRAWS, BLOCK, SEED = 5_000, 30, 0  # the paired circular block bootstrap, in days
CENTS = (0.0, 1.0, 2.0, 3.0, 5.0)
TRIALS = (1, 2, 3, 5, 10)
ALL_THREE = "2023-03-12"  # the first day of the payrolls member
SAME = 1e-6  # the record keeps 7 decimals
PULLED = "2026-12-10T03:00"  # the record read the pull of 02:11 UTC, the last one before this


def as_seen(source: Path, target: Path, before: str) -> int:
    """Copy a folder of stored series, without the lines that were pulled later.

    The record read a pull of 10 December 2026. The Volume has newer lines since then, so the
    study reads the Volume as it stood at that pull.

    Args:
        source: The folder of the series, one JSON Lines file each.
        target: The folder to write. A series with no line left has no file.
        before: The ISO 8601 time. A line pulled at or after it is left out.

    Returns:
        The lines kept.
    """
    target.mkdir(parents=True, exist_ok=True)
    kept = 0
    for path in sorted(source.glob("*.jsonl")):
        with path.open(encoding="utf-8") as lines:
            old = [x for x in lines if json.loads(x)["seen_at"] < before]
        if old:
            (target / path.name).write_text("".join(old), encoding="utf-8")
        kept += len(old)
    return kept


def replayed(member: str, store: str, at: str, folder: str) -> Path:  # pragma: no cover (store)
    """Replay one member, and keep its run and its positions.

    Args:
        member: The member's id.
        store: The store's root.
        at: The time of the record.
        folder: The cache's folder.

    Returns:
        The file that holds ``(replay, positions)``. A file that exists is not made again.
    """
    path = Path(folder) / f"{member}.pkl"
    if path.is_file():
        return path
    import gdp_stock_quarter_measures as gm

    from open_familyoffice import units
    from open_familyoffice.betting import event_replay as er
    from open_familyoffice.costs import cash
    from open_familyoffice.store.store import Store

    st, reg, end = Store(Path(store)), units.load(), datetime.fromisoformat(at)
    unit = reg.strategies[member]
    contracts = er.load(st, er.series_of(reg, unit), end, er.venues_of(reg, [unit]),
                        er.event_times(st, reg, [unit]))  # fmt: skip
    seen = gm.Recorder(er.fill, {})
    with mock.patch.object(er, "fill", seen):
        run = er.replay(contracts, er.step_for(unit), unit.parameters, end,
                        st.records(cash.RISK_FREE), CAPITAL, every=er.step_of(unit.horizon),
                        signals=er.held_signals(st, [unit]).get(member))  # fmt: skip
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps((run, seen.found)))
    print(f"replayed {member}: {run.filled} fills", flush=True)
    return path


def ratio(excess: np.ndarray) -> float:
    """The Sharpe ratio over bills a year of daily excess returns.

    Args:
        excess: The excess return of each day.

    Returns:
        The ratio, or 0 when the returns never vary.
    """
    sd = float(excess.std(ddof=1))
    return float(excess.mean()) / sd * YEAR**0.5 if sd > 0 else 0.0


def summary(excess: np.ndarray, bills: np.ndarray) -> dict[str, float]:
    """The return, the risk and the largest fall of one book.

    Args:
        excess: Its excess return on each day.
        bills: The bill return on each day.

    Returns:
        The measures. Each one but the largest fall is a year's.
    """
    wealth = np.cumprod(1 + excess + bills)
    peak = np.maximum.accumulate(np.concatenate([[1.0], wealth]))[1:]
    return {"a_year": float(wealth[-1] ** (YEAR / len(excess)) - 1), "sharpe": ratio(excess),
            "volatility": float(excess.std(ddof=1)) * YEAR**0.5,
            "drawdown": float((1 - wealth / peak).max()), "psr": psr(excess.tolist())}  # fmt: skip


def gap(first: np.ndarray, second: np.ndarray) -> dict[str, float]:
    """The difference of two books' Sharpe ratios, with a paired block bootstrap.

    Args:
        first: One book's excess returns.
        second: The other's, on the same days.

    Returns:
        The difference, its 95% percentile interval, and the two-sided p-value of Ledoit and
        Wolf's studentised test in the same blocks (#4022).
    """
    rng, n = np.random.default_rng(SEED), len(first)
    starts = rng.integers(0, n, size=(DRAWS, -(-n // BLOCK)))
    pair, draws = np.stack([first, second]), np.empty(DRAWS)
    for k, row in enumerate(starts):
        index = ((row[:, None] + np.arange(BLOCK)) % n).ravel()[:n]
        got = pair[:, index]
        means, sds = got.mean(axis=1), got.std(axis=1, ddof=1)
        draws[k] = (means[0] / sds[0] - means[1] / sds[1]) * YEAR**0.5
    low, high = np.percentile(draws, [2.5, 97.5])
    return {"diff": ratio(first) - ratio(second), "low": float(low), "high": float(high),
            "p_studentised": studentised_gap.p_value(first, second, BLOCK)}  # fmt: skip


def on_calendar(run: Any, times: Sequence[str]) -> np.ndarray:
    """A run's excess returns on a longer calendar, with cash outside the run's days.

    Args:
        run: The replay.
        times: The calendar, which holds each of the run's times.

    Returns:
        The excess return of each day.
    """
    own = {t: r - b for t, r, b in zip(run.times, run.returns, run.bills, strict=True)}
    return np.array([own.get(t, 0.0) for t in times])


def book_rows(excess: Mapping[str, np.ndarray], old: Mapping[str, np.ndarray],
              bills: np.ndarray, days: Sequence[str]) -> list[dict[str, Any]]:  # fmt: skip
    """The pool and its members by span, and the two rules of capital on the two sets of members.

    Args:
        excess: Each member's excess returns on the calendar.
        old: The parent's members' excess returns on it.
        bills: The bill returns.
        days: The day on which each period ends.

    Returns:
        The ``span``, ``versus``, ``capital`` and ``correlation`` rows.
    """
    pool, index, rows = sum(excess.values()), np.array(days), []
    spans = {"full": index >= "", "all three": index >= ALL_THREE,
             "to 2025": index < "2026", "2026": index >= "2026"}  # fmt: skip
    for name, m in spans.items():
        books = {"pool": pool, **excess, **{f"without {s}": pool - x for s, x in excess.items()}}
        rows.append({"kind": "span", "span": name, "days": int(m.sum()),
                     "books": {k: summary(x[m], bills[m]) for k, x in books.items()}})  # fmt: skip
    for name in ("full", "all three"):
        m = spans[name]
        rows += [{"kind": "versus", "span": name, "other": k, **gap(pool[m], x[m])}
                 for k, x in excess.items()]  # fmt: skip
    # Daily thirds stand in for the parent's fixed sleeves: moving cash between them is free.
    for name, sleeves in (("new", excess), ("old", old)):
        whole = sum(sleeves.values())
        rows.append({"kind": "capital", "members": name, "shared": summary(whole, bills),
                     "thirds": summary(whole / len(sleeves), bills)})  # fmt: skip
    m = spans["all three"]
    x = np.stack([excess[s][m] for s in MEMBERS])
    cov = np.cov(np.stack([excess[s] for s in MEMBERS]))
    rows.append({"kind": "correlation", "members": MEMBERS, "matrix": np.corrcoef(x).tolist(),
                 "risk": (cov.sum(1) / cov.sum()).tolist(),
                 "return": [float(excess[s].sum() / pool.sum()) for s in MEMBERS]})  # fmt: skip
    return rows


def release_rows(rows: Sequence[km.Stake]) -> list[dict[str, Any]]:
    """The pool's points by release, by series and by member.

    Args:
        rows: The settled positions of every member.

    Returns:
        The ``release``, ``evidence``, ``series`` and ``overlap`` rows.
    """
    events = km.by_event(rows)
    out = [{"kind": "release", "series": s, "day": d, "points": p,
            "total": sum(p.values())} for (s, d), p in events.items()]  # fmt: skip
    totals = [r["total"] for r in out]
    out.append({"kind": "evidence", "book": "pool", **km.evidence(totals)})
    for member in MEMBERS:
        own = [p[member] for p in events.values() if member in p]
        out.append({"kind": "evidence", "book": member, **km.evidence(own)})
    for name in dict.fromkeys(km.SERIES.values()):
        mine = [s for s in rows if km.series_of(s.market) == name]
        points = [sum(p.values()) for (s, _), p in events.items() if s == name]
        out.append({"kind": "series", "series": name, "positions": len(mine),
                    "won": sum(s.won for s in mine), **km.evidence(points),
                    "by_member": {m: sum(s.points for s in mine if s.member == m)
                                  for m in MEMBERS}})  # fmt: skip
    fade = [s for s in rows if s.member == FADE and km.series_of(s.market) == "payrolls"]
    fades = [sum(p.values()) for p in km.by_event(fade).values()]
    return [*out, {"kind": "overlap", **km.overlap(rows)},
            {"kind": "crossed", **km.crossed(rows, MAKER, YIELD)},
            {"kind": "fade payrolls", "positions": len(fade), "won": sum(s.won for s in fade),
             **km.evidence(fades)}]  # fmt: skip


def cost_rows(pool: np.ndarray, bills: np.ndarray, days: Sequence[str],
              rows: Sequence[km.Stake]) -> list[dict[str, Any]]:  # fmt: skip
    """The pool when its fills are worse than the last trades that the replay read.

    Args:
        pool: The pool's excess returns.
        bills: The bill returns.
        days: The day on which each period ends.
        rows: The positions of every member.

    Returns:
        One ``fills`` row for each extra cost, on the takers alone and on every member.
    """
    out = []
    for who, members in (("takers", TAKERS), ("all", MEMBERS)):
        for c in CENTS:
            worse = km.worse_fills(pool, days, rows, dict.fromkeys(members, c))
            out.append({"kind": "fills", "who": who, "cents": c, **summary(worse, bills)})
    return out


def trial_rows(pool: np.ndarray, others: Sequence[str]) -> list[dict[str, Any]]:
    """The pool's DSR at higher counts of trials.

    Args:
        pool: The pool's excess returns.
        others: The portfolios tried before it, whose records give the spread of the ratios.

    Returns:
        One ``trials`` row a count.
    """
    ratios = [float(pool.mean() / pool.std(ddof=1))]
    for unit in others:
        rec = json.loads((RECORD.parent / f"{unit}.json").read_text(encoding="utf-8"))
        x = np.array([r - b for (_, r, *_), b in zip(rec["series"], rec["bills"], strict=True)])
        ratios.append(float(x.mean() / x.std(ddof=1)))
    var = statistics.variance(ratios)
    return [{"kind": "trials", "trials": n, "variance": var,
             "dsr": psr(pool.tolist()) if n == 1 else dsr(pool.tolist(), n, var)}
            for n in TRIALS]  # fmt: skip


def length_row(pool: np.ndarray, points: Sequence[float]) -> dict[str, Any]:
    """The length of paper trade that a one-sided 5% test with 80% power needs.

    Args:
        pool: The pool's excess returns.
        points: Each release's points.

    Returns:
        The years at the pool's Sharpe ratio and at half of it, and the releases and years at
        the releases' own mean and spread.
    """
    sharpe, found = ratio(pool), km.evidence(points)
    need = SHARPE_YEARS * len(points) / found["t"] ** 2
    per_year = len(points) / (len(pool) / YEAR)
    return {"kind": "length", "sharpe": sharpe, "years": SHARPE_YEARS / sharpe**2,
            "years_half": 4 * SHARPE_YEARS / sharpe**2, "releases": need,
            "releases_a_year": per_year, "release_years": need / per_year}  # fmt: skip


def peak(runs: Sequence[Any]) -> float:
    """The most capital that a set of members asked for on one day.

    Args:
        runs: The members' replays.

    Returns:
        The largest sum of their exposures, as a share of the bankroll.
    """
    asked: dict[str, float] = {}
    for run in runs:
        for t, x in zip(run.times, run.exposures, strict=True):
            asked[t] = asked.get(t, 0.0) + x
    return max(asked.values())


LINE = ("kalshi-daily-fade-follow-invvol", "kalshi-daily-fade-optimism-equal",
        "kalshi-daily-fade-optimism-far-favourites-invvol",
        "kalshi-daily-vwap-fade-optimism-invvol")  # fmt: skip


def main() -> None:  # pragma: no cover (local store)  # long-function: one pass over the runs
    """Replay the members, measure the pool, and write the results."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--store", type=Path, default=HOME / "fresh")
    parser.add_argument("--before", default=PULLED, help="leave out the lines pulled later")
    parser.add_argument("--runs", type=Path, default=HOME / "runs", help="the replays' cache")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    from taker_flow_fade_study import factor_line

    record = json.loads(RECORD.read_text(encoding="utf-8"))
    names = (*MEMBERS, *OLD)
    snapshot = args.runs / "store"
    if not snapshot.is_dir():
        series, copy = args.store / "observations", snapshot / "observations"
        for name in ("fred", "macro-calendar"):
            shutil.copytree(series / name, copy / name)
        print(as_seen(series / "kalshi", copy / "kalshi", args.before), "lines kept", flush=True)
    with ProcessPoolExecutor(WORKERS) as jobs:
        paths = jobs.map(replayed, names, *([str(x)] * len(names) for x in
                                            (snapshot, record["run"], args.runs)))  # fmt: skip
        kept = {n: pickle.loads(p.read_bytes()) for n, p in zip(names, paths, strict=True)}  # noqa: S301
    times = [s[0] for s in record["series"]]
    days, bills = [t[:10] for t in times], np.array(record["bills"])
    excess = {s: on_calendar(kept[s][0], times) for s in MEMBERS}
    old = {s: on_calendar(kept[s][0], times) for s in OLD}
    pool = sum(excess.values())
    off = np.abs(pool + bills - np.array([s[1] for s in record["series"]]))
    found = [s for m in MEMBERS for s in
             km.stakes(m, kept[m][1], kept[m][0].times, kept[m][0].returns, CAPITAL)]  # fmt: skip
    now = {}
    for s in MEMBERS:  # the same rules on every line of the store, to the record's end
        path = replayed(s, str(args.store), record["run"], str(args.runs / "present"))
        now[s] = pickle.loads(path.read_bytes())  # noqa: S301
    fresh = {s: on_calendar(now[s][0], times) for s in MEMBERS}
    _, fits = factor_line(record, datetime.now(UTC))
    rows = [{"kind": "record", "verdict": record["verdict"], "net": record["strategy, net"],
             "metrics": record["metrics"], "start": days[0], "end": days[-1]},
            {"kind": "replay", "days": len(days), "days_off": int((off > SAME).sum()),
             "largest_gap": float(off.max()),
             "fills": {m: kept[m][0].filled for m in MEMBERS},
             "peak": {"new": peak([kept[m][0] for m in MEMBERS]),
                      "old": peak([kept[m][0] for m in OLD])}},
            *book_rows(excess, old, bills, days), *release_rows(found),
            *cost_rows(pool, bills, days, found), *trial_rows(pool, LINE),
            {"kind": "present", "fills": {s: now[s][0].filled for s in MEMBERS},
             "books": {k: summary(x, bills) for k, x in
                       {"pool": sum(fresh.values()), **fresh}.items()}},
            {**fits, "kind": "factors"}]  # fmt: skip
    rows.append(length_row(pool, [r["total"] for r in rows if r["kind"] == "release"]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} rows to {args.out}; {rows[1]['days_off']} day(s) off the record")


if __name__ == "__main__":
    main()
