"""The factor controls of the follower's returns in the fund-copy paper (#3458).

The paper measures a follower's return after each 13F event over an equal-weighted book of the
140 stocks (``scripts/fund_copy_study.py``). This study asks whether the factors explain that
excess. These are the Fama-French five factors and momentum, the model ``FF5 + momentum`` of
:mod:`open_familyoffice.evaluation.factors`. The benchmark was set on the issue before any run:

- A stock's daily *excess* is its return less the universe's return over the same bars.
- Its *loadings* in a month come from an OLS of the excess on an intercept and the six daily
  factors. The fit reads the :data:`WINDOW` bars before the month's first bar. A fit needs
  :data:`LEAST` bars with every factor. So a loading uses no price after the event.
- An event's *adjusted* outcome is its excess outcome less each loading times the factor
  compounded over the holding. The intercept is not taken away.

Beside them go the fits of the same model to each rule's daily return over bills, which the
harness recorded with each backtest. The rows are added to ``papers/fund-copy/results.jsonl``,
after those of the other studies:

    uv run python scripts/fund_copy_factor_study.py

No run here is a new trial: each is a diagnostic of the recorded rules.
"""

from __future__ import annotations

import bisect
import json
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fund_copy_measures as fm  # noqa: E402
import insider_copy_measures as cm  # noqa: E402
from fund_copy_size_study import MEMBERS as SIZED  # noqa: E402
from fund_copy_study import EXCESS, FAMILY, MEMBERS, OUT, read_stocks, rows_of  # noqa: E402
from insider_copy_study import STORE  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.factors import MODELS  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

MODEL = "FF5 + momentum"
NAMES = tuple(MODELS[MODEL])  # the factors, in the model's order
WINDOW = 252  # the bars before a month that its loadings are fitted on
LEAST = 126  # the fewest of those bars with every factor that a fit needs
ADJUSTED = tuple(f"a{h}" for h in cm.HORIZONS)  # the outcomes after the factors
SAME = tuple(f"e{h}" for h in cm.HORIZONS)  # the excess outcomes of the same events
LOADS = tuple(f"b {n}" for n in NAMES)  # the event's stock's loadings
PARTS = tuple(f"c {n}" for n in NAMES)  # each factor's part of the 126-bar excess outcome
MINE = {"factor sample", "factor follow", "factor persistence", "factor fit"}

Factors = dict[str, tuple[list[str], list[float]]]  # each factor's dates and daily returns


def growth(days: Sequence[str], cumulative: Sequence[float], start: str,
           end: str) -> float | None:  # fmt: skip
    """A factor's return compounded over its days after ``start``, up to and with ``end``.

    Args:
        days: The factor's dates, YYYY-MM-DD, ascending.
        cumulative: The factor's growth from 1 before its first day: 1, then one per day.
        start: The date before the span.
        end: The span's last date.

    Returns:
        The return, or None when the span has no factor day or ends after the factor's last.
    """
    lo, hi = bisect.bisect_right(days, start), bisect.bisect_right(days, end)
    if hi == lo or end > days[-1]:
        return None
    return cumulative[hi] / cumulative[lo] - 1.0


def cumulate(values: Sequence[float]) -> list[float]:
    """A daily return's growth from 1, before the first day and after each day.

    Args:
        values: The daily returns.

    Returns:
        One more value than ``values``.
    """
    out = [1.0]
    for v in values:
        out.append(out[-1] * (1.0 + v))
    return out


def per_bar(dates: Sequence[str], factors: Factors) -> list[list[float] | None]:
    """Each factor's return over each bar of a stock, from the bar before.

    Args:
        dates: The stock's dates, YYYY-MM-DD, ascending.
        factors: Each factor's dates and daily returns, by name, in :data:`NAMES`.

    Returns:
        For each bar, each factor's return, or None for the first bar and a bar that a
        factor has no value for.
    """
    grown = {n: (d, cumulate(v)) for n, (d, v) in factors.items()}
    out: list[list[float] | None] = [None]
    for before, end in zip(dates, dates[1:], strict=False):
        found = [growth(d, c, before, end) for d, c in grown.values()]
        out.append(None if None in found else [float(f or 0.0) for f in found])
    return out


def loadings(excess: Sequence[float | None], bars: Sequence[list[float] | None], end: int,
             window: int = WINDOW, least: int = LEAST) -> list[float] | None:  # fmt: skip
    """The OLS loadings of a stock's excess on the factors, over the bars before ``end``.

    Args:
        excess: The stock's daily excess over the universe, None for its first bar.
        bars: Each factor's return over each bar (:func:`per_bar`).
        end: The first bar after the fit.
        window: The bars before ``end`` that the fit reads.
        least: The fewest bars with an excess and every factor that a fit needs.

    Returns:
        One loading per factor, without the intercept, or None with too few bars.
    """
    rows = [(excess[i], bars[i]) for i in range(max(0, end - window), end)
            if excess[i] is not None and bars[i] is not None]  # fmt: skip
    if len(rows) < least:
        return None
    y = np.array([r for r, _ in rows], dtype=float)
    x = np.column_stack([np.ones(len(rows)), np.array([f for _, f in rows], dtype=float)])
    fitted = np.linalg.lstsq(x, y, rcond=None)[0]
    return [float(b) for b in fitted[1:]]


def monthly(dates: Sequence[str], excess: Sequence[float | None],
            bars: Sequence[list[float] | None]) -> dict[str, list[float] | None]:  # fmt: skip
    """A stock's loadings in each month, fitted on the bars before the month's first.

    Args:
        dates: The stock's dates, YYYY-MM-DD, ascending.
        excess: The stock's daily excess over the universe.
        bars: Each factor's return over each bar.

    Returns:
        The loadings, or None, by month (YYYY-MM).
    """
    out: dict[str, list[float] | None] = {}
    for i, day in enumerate(dates):
        if day[:7] not in out:
            out[day[:7]] = loadings(excess, bars, i)
    return out


Grown = Mapping[str, tuple[Sequence[str], Sequence[float]]]  # each factor's dates and growth


def adjust(row: Mapping[str, Any], dates: Sequence[str], betas: Sequence[float] | None,
           grown: Grown) -> dict[str, Any]:  # fmt: skip
    """An event's outcomes after the factors, with its excess on the same events.

    Args:
        row: The event's row, with its ``bar`` and its excess outcomes under ``EXCESS``.
        dates: The stock's dates.
        betas: The stock's loadings in the event's month, or None.
        grown: Each factor's dates and growth (:func:`cumulate`), in :data:`NAMES`.

    Returns:
        The row's fields under :data:`ADJUSTED`, :data:`SAME`, :data:`LOADS` and
        :data:`PARTS`. An outcome is None when the excess is None, the stock has no
        loadings, or a factor has no value over the holding.
    """
    out: dict[str, Any] = dict.fromkeys(ADJUSTED + SAME + PARTS)
    out |= dict(zip(LOADS, betas or [None] * len(NAMES), strict=True))
    for h, key, adjusted, same in zip(cm.HORIZONS, EXCESS, ADJUSTED, SAME, strict=True):
        if row[key] is None or betas is None:
            continue
        start, end = dates[row["bar"]], dates[row["bar"] + h]
        found = [growth(d, c, start, end) for d, c in grown.values()]
        if None in found:
            continue
        parts = [b * float(f or 0.0) for b, f in zip(betas, found, strict=True)]
        out[adjusted], out[same] = row[key] - math.fsum(parts), row[key]
        if h == cm.HORIZONS[-1]:
            out |= dict(zip(PARTS, parts, strict=True))
    return out


def excess_of(dates: Sequence[str], closes: Sequence[float],
              index: Mapping[str, float]) -> list[float | None]:  # fmt: skip
    """A stock's return over each bar less the universe's over the same dates.

    Args:
        dates: The stock's dates.
        closes: Its closes.
        index: The universe's level by date (:func:`insider_copy_measures.index_levels`).

    Returns:
        None for the first bar, then one excess per bar.
    """
    out: list[float | None] = [None]
    for i in range(1, len(dates)):
        moved = index[dates[i]] / index[dates[i - 1]] - 1.0
        out.append(closes[i] / closes[i - 1] - 1.0 - moved)
    return out


def experiments(rows: Sequence[Mapping[str, Any]], least: int) -> list[dict[str, Any]]:
    """The sample, follow and persistence lines after the factors.

    Args:
        rows: The events' rows, with the fields of :func:`adjust`.
        least: The outcomes that make a filer eligible.

    Returns:
        The lines.
    """
    opened = [r for r in rows if r["net"] > 0]
    eligible = [r for r in rows if r["n"] >= least]
    hold = cm.HORIZONS[-2]
    out: list[dict[str, Any]] = [{
        "experiment": "factor sample", "model": MODEL, "window": WINDOW, "least": LEAST,
        "events": len(rows), "opened": len(opened),
        "with loadings": sum(r[LOADS[0]] is not None for r in rows),
        "last factor": max((r["date"] for r in rows if r[ADJUSTED[0]] is not None), default=None),
    }]  # fmt: skip
    groups = {"all opened": opened, "eligible": [r for r in eligible if r["net"] > 0],
              "skilled": [r for r in opened if r["skilled"]],
              "hashed": [r for r in opened if r["hashed"]]}  # fmt: skip
    for name, found in groups.items():
        out.append({"experiment": "factor follow", "group": name,
                    **cm.follow(found, ADJUSTED + SAME + LOADS + PARTS)})  # fmt: skip
    key = f"a{hold}"
    signed = [r | {"signed": None if r[key] is None else r["net"] * r[key]} for r in eligible]
    out.append({"experiment": "factor persistence", "outcome": f"signed adjusted, {hold} bars",
                **cm.persistence(signed, "signed")})  # fmt: skip
    return out


def read_factors(store: Store) -> Factors:  # pragma: no cover (reads the local store)
    """Each factor's dates and daily returns, as the store holds them now.

    Args:
        store: The shared local store.

    Returns:
        The factors, by name, in :data:`NAMES`.
    """
    out: Factors = {}
    for name, source in MODELS[MODEL].items():
        bars = [b for b in store.bars(source) if "value" in b.values]
        out[name] = ([b.time[:10] for b in bars], [float(b.values["value"]) for b in bars])
    return out


def main() -> None:  # pragma: no cover (reads the local store)
    """Add the study's results to the paper's."""
    registry = units.load()
    unit = registry.strategies[FAMILY]
    p = dict(unit.parameters)
    stocks, closes_by = read_stocks(registry, unit)
    found = fm.events(stocks, int(p["hold"]), int(p["least"]), float(p["share"]))
    rows = rows_of(found, closes_by)
    factors = read_factors(Store(STORE))
    grown = {n: (d, cumulate(v)) for n, (d, v) in factors.items()}
    index = cm.index_levels(closes_by)
    betas: dict[str, dict[str, list[float] | None]] = {}
    progress = Progress("stocks fitted", len(closes_by))
    for ticker, (dates, closes) in closes_by.items():
        progress.step()
        betas[ticker] = monthly(dates, excess_of(dates, closes, index), per_bar(dates, factors))
    done = []
    for r in rows:
        dates = closes_by[r["ticker"]][0]
        done.append(r | adjust(r, dates, betas[r["ticker"]].get(r["month"]), grown))
    out = experiments(done, int(p["least"]))
    for member in MEMBERS + SIZED:  # each rule's own fit, which the harness recorded
        kept = json.loads((OUT.parents[2] / "backtests" / f"{member}.json").read_text("utf-8"))
        out.append({"experiment": "factor fit", "member": member, **kept["factors"][MODEL]})
    old = [line for line in OUT.read_text(encoding="utf-8").splitlines()
           if json.loads(line)["experiment"] not in MINE]  # fmt: skip
    with OUT.open("w", encoding="utf-8") as fh:
        for line in old:
            fh.write(line + "\n")
        for row in out:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
