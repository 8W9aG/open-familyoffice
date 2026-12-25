"""The measures of the paper on the capped shared pool, one kind of result each (#3781).

``scripts/idle_capital_study.py`` calls them, and writes what they return. They read the members'
runs, the daily and monthly series and the recorded backtests, and they replay nothing.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_study import _aggregate  # noqa: E402
from commodities_three_sleeves_study import (  # noqa: E402
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _drawdown,
    _episode,
    _mask,
)
from eight_sources_study import COVID, GFC, _lo_sharpe, _ppy  # noqa: E402
from idle_capital_pool import CAPPED, FOOTBALL, MEMBERS, PARENT, UNDER, UNIT, Book  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation import factors  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402
from open_familyoffice.pooling.search import per_period  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "backtests"
SAME = 1e-6  # a record rounds its returns, so a replay can be this far from it
END = "2027-01-01"
BETS_FROM = "2005-07-29"  # the football member's first match date
ALL_FOUR = "2007-04-17"  # the high-yield member's first day, the last of the four to start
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
TRIALS = (1, 2, 3, 5, 10, 20)
POOL, FIXED, MINVAR = "pool", "quarters", "minimum variance"
THREE = "price members"  # the pool with no football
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


def bet_dates(run: Any) -> dict[str, Any]:
    """The dates on which the football member had a bet, by calendar year.

    Args:
        run: The football member's run.

    Returns:
        One ``bet dates`` row: the count by year, the last date with a bet and the last date
        with a match.
    """
    dates = [t[:10] for t, x in zip(run.times, run.exposures, strict=True) if x > 0]
    years = sorted({t[:4] for t in run.times})
    return {"kind": "bet dates", "years": {y: sum(d[:4] == y for d in dates) for y in years},
            "last_bet": dates[-1], "last_match": run.times[-1][:10]}  # fmt: skip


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
