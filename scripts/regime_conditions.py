"""A strategy's recorded returns, split by the market's condition on each day (#2345).

The regime study (``scripts/regime_study.py``, #1532) gates or sizes a strategy by its rule.
A strategy with code and no rule can't take a gate. So this script reads its recorded daily
returns (``backtests/<id>.json``, ``series``). It gives each day the most likely condition of
the hidden Markov model (``conditions.Expanding``), with the study's settings. The model is
fitted on earlier factor rows only. A day takes the condition of the last factor row that was
visible at the start of the day. The visibility is ``vintages.released``, as the harness
reads it. So the split uses no later data. It describes the strategy's result in each
condition. It is not a gate.
"""

from __future__ import annotations

import json
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from regime_study_stats import per_year, sharpe

from open_familyoffice import conditions

ROOT = Path(__file__).resolve().parents[1]
MODEL = True  # the hidden Markov model, as ``regime(markov)`` in the study
VALUE = "value"  # the field that a factor is read from


def _seconds(time: str) -> float:
    """An ISO time in seconds since 1970.

    Args:
        time: The time.

    Returns:
        The seconds.
    """
    return datetime.fromisoformat(time).timestamp()


def factor_rows(
    lines: Sequence[Sequence[Mapping[str, Any]]], released: Sequence[Mapping[float, float]]
) -> tuple[list[float], list[list[float]]]:
    """The factor rows: one per date on which every factor has a value, oldest first.

    A row's value for each factor is the first line of its date. The row becomes visible when
    the last of its values does.

    Args:
        lines: Each factor's stored lines (``Store.records``), in the order written.
        released: Each factor's first visibility of each time (``vintages.released``).

    Returns:
        When each row became visible, in seconds since 1970, and the rows.
    """
    firsts: list[dict[float, float]] = []
    for factor in lines:
        first: dict[float, float] = {}
        for line in factor:
            if VALUE in line["values"]:
                first.setdefault(_seconds(line["time"]), float(line["values"][VALUE]))
        firsts.append(first)
    shared = sorted(set.intersection(*(set(f) for f in firsts)))
    known = [max(r[t] for r in released) for t in shared]
    rows = [[f[t] for f in firsts] for t in shared]
    return known, rows


def day_labels(days: Sequence[str], known: Sequence[float],
               labels: Sequence[int | None]) -> list[int | None]:  # fmt: skip
    """Each day's condition: the label of the last row visible at the start of the day.

    The rows are read in time order, as ``regimes.reads.factors`` reads them. A row counts
    only when it and every earlier row are visible. So a row that became visible after a
    newer row holds that newer row back until it is visible too.

    Args:
        days: The days, as ISO times at the start of each day.
        known: When each row became visible, in seconds since 1970, in row order.
        labels: Each row's label (``conditions.labels``), or None before the first fit.

    Returns:
        One label per day, or None when no row with a label was visible.
    """
    seen = np.maximum.accumulate(np.asarray(known, dtype=float))
    out: list[int | None] = []
    for day in days:
        i = int(np.searchsorted(seen, _seconds(day), side="right")) - 1
        out.append(labels[i] if i >= 0 else None)
    return out


def split(series: Sequence[Sequence[Any]], labels: Sequence[int | None],
          k: int = conditions.STATES) -> list[dict[str, Any]]:  # fmt: skip
    """The strategy's figures in each condition.

    Args:
        series: The record's ``series``: the time, the strategy's return and the bill rate of
            each period.
        labels: Each period's condition, or None when it has none.
        k: The number of conditions.

    Returns:
        One row per condition, from 0 (the calmest), and a last row for the periods with no
        condition when there are any. Each row has the periods, the periods held (a return
        that differs from the bill rate), the mean excess return a period, the Sharpe ratio
        and the share of the strategy's total excess return.
    """
    times = [str(p[0]) for p in series]
    rate = per_year(times)
    total = sum(float(p[1]) - float(p[2]) for p in series)
    groups: list[int | None] = list(range(k))
    if None in labels:
        groups.append(None)
    out = []
    for group in groups:
        rows = [p for p, label in zip(series, labels, strict=True) if label == group]
        returns, bills = [float(p[1]) for p in rows], [float(p[2]) for p in rows]
        excess = [r - b for r, b in zip(returns, bills, strict=True)]
        out.append({
            "condition": group,
            "periods": len(rows),
            "held": sum(r != b for r, b in zip(returns, bills, strict=True)),
            "mean excess": statistics.fmean(excess) if excess else None,
            "sharpe": sharpe(returns, bills, rate) if rows else None,
            "share": sum(excess) / total if total and rows else None,
        })  # fmt: skip
    return out


def by_condition(unit: str) -> dict[str, Any]:  # pragma: no cover (reads the local store)
    """Split a strategy's recorded returns by the Markov condition of each day.

    Args:
        unit: The strategy's id. Its record is ``backtests/<unit>.json``.

    Returns:
        The strategy, its span and its rows from :func:`split`.
    """
    from open_familyoffice import vintages
    from open_familyoffice.fetchers import BACKFILL
    from open_familyoffice.pullcache import CACHE
    from open_familyoffice.store import Store

    record = json.loads((ROOT / "backtests" / f"{unit}.json").read_text())
    store = Store(Path(CACHE) / "shared")
    lines = [store.records(s) for s in conditions.FACTORS]
    released = [vintages.released(ls, BACKFILL.get(s.dataset), False,
                                  s.dataset in vintages.ESTIMATED)
                for ls, s in zip(lines, conditions.FACTORS, strict=True)]  # fmt: skip
    known, rows = factor_rows(lines, released)
    labels = conditions.labels(rows, MODEL)
    series = record["series"]
    days = day_labels([str(p[0]) for p in series], known, labels)
    return {"strategy": unit, "start": series[0][0], "end": series[-1][0],
            "periods": len(series), "conditions": split(series, days)}  # fmt: skip
