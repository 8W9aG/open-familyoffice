"""A strategy's recorded returns, split by the market's condition on each day (#2345).

The regime study (``scripts/regime_study.py``, #1532) gates or sizes a strategy by its rule.
A strategy with code and no rule can't take a gate. So this script reads its recorded daily
returns (``backtests/<id>.json``, ``series``). It gives each day the most likely condition of
the hidden Markov model (``conditions.Expanding``), with the study's settings. The model is
fitted on earlier factor rows only. A day takes the condition of the last factor row that was
visible at the start of the day. The visibility is ``vintages.released``, as the harness
reads it. So the split uses no later data. It describes the strategy's result in each
condition. It is not a gate.

The rows at a time are those whose values are all visible then, as the rule's own
``regime(<model>)`` reads them (``regimes.reads``). A row that becomes visible after a later
row did is left out until it is visible. Then the model is fitted again on the rows with it.
The rule's reading does the same: a bar that comes in before the bars it has makes it build
its rows again (#2679). FRED's ``VIXCLS`` of 2021-04-16 is such a row: it was first
published on 2021-06-04.
"""

from __future__ import annotations

import contextlib
import json
import statistics
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from regime_study_stats import per_year, sharpe

from open_familyoffice.evaluation import conditions

ROOT = Path(__file__).resolve().parents[1]
MODEL = True  # the hidden Markov model, as ``regime(markov)`` in the study
VALUE = "value"  # the field that a factor is read from
# One reading of the rows: when it starts to hold, when each row can be read (rising), and the
# model's output on each row.
Reading = tuple[float, np.ndarray, list[Any]]


@contextlib.contextmanager
def shared_fits() -> Iterator[None]:
    """Fit each model once in a process, however many runs read the same factor rows (#4620).

    A study runs many strategies on the same factors, and most of its time went into the same
    refits again. A fit depends only on its rows, its settings and the model that it starts
    from. So, inside this context, ``conditions.fit`` keeps each fit by those.

    Yields:
        Nothing.
    """
    real, kept = conditions.fit, {}

    def fit(rows: Any, k: int, memory: bool, start: Any = None) -> conditions.Fit:
        """``conditions.fit``, or the fit that it gave for the same arguments.

        Args:
            rows: The factors, one row per period.
            k: The number of conditions.
            memory: True for the hidden Markov model.
            start: The last refit's model, or None. ``kept`` holds it, so its id stays its own.

        Returns:
            The model.
        """
        key = (np.asarray(rows, dtype=float).tobytes(), k, memory, id(start) if start else None)
        if key not in kept:
            kept[key] = (real(rows, k, memory, start), start)
        return kept[key][0]

    # ``Expanding`` looks the name up in the module at each refit, so it gets the kept fits.
    conditions.fit = fit
    try:
        yield
    finally:
        conditions.fit = real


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


def row_sets(known: Sequence[float]) -> list[tuple[float, list[int]]]:
    """The sets of rows that a rule reads over time, each from the time that it holds.

    A row is late when it becomes visible after a later row. Up to the time a late row is
    visible, the rule reads the rows that are visible without it. From that time, it reads a
    new set, which has the late row, and its model is fitted again from the first row. So each
    late row's time starts a set. A set has the rows visible before the next set starts, in row
    order. The last set has every row.

    Args:
        known: When each row became visible, in seconds since 1970, in row order.

    Returns:
        One item per set, oldest first: the time from which it holds (minus infinity for the
        first), and its rows' indices, in row order.

    Examples:
        >>> row_sets([1.0, 9.0, 3.0, 4.0])
        [(-inf, [0, 2, 3]), (9.0, [0, 1, 2, 3])]
    """
    ahead = np.minimum.accumulate(np.asarray(known, dtype=float)[::-1])[::-1]
    late = sorted({known[i] for i in range(len(known) - 1) if known[i] > ahead[i + 1]})
    starts = [-np.inf, *late]
    ends = [*late, np.inf]
    return [(start, [i for i, k in enumerate(known) if k < end])
            for start, end in zip(starts, ends, strict=True)]  # fmt: skip


def readings(known: Sequence[float], rows: Sequence[Sequence[float]],
             fit: Callable[[list[list[float]]], list[Any]]) -> list[Reading]:  # fmt: skip
    """The model's output on each set of rows of :func:`row_sets`.

    In a set, a row can be read when it and every earlier row of the set are visible, as
    ``regimes.reads.factors`` adds them.

    Args:
        known: When each row became visible, in seconds since 1970, in row order.
        rows: The rows.
        fit: The model on a list of rows, with one output for each row
            (``conditions.labels`` or ``conditions.probabilities``).

    Returns:
        One reading per set: the time from which it holds, when each of its rows can be read,
        and the model's output on each row.
    """
    out: list[Reading] = []
    for start, kept in row_sets(known):
        seen = np.maximum.accumulate(np.asarray([known[i] for i in kept], dtype=float))
        out.append((start, seen, fit([list(rows[i]) for i in kept])))
    return out


def read_at(sets: Sequence[Reading], time: float) -> Any:
    """The model's output on the last row that the rule reads at a time.

    Args:
        sets: The readings of :func:`readings`, oldest first.
        time: The time, in seconds since 1970.

    Returns:
        The output, or None when no row is visible then.
    """
    starts = [start for start, _, _ in sets]
    _, seen, outputs = sets[int(np.searchsorted(starts, time, side="right")) - 1]
    i = int(np.searchsorted(seen, time, side="right")) - 1
    return outputs[i] if i >= 0 else None


def day_labels(days: Sequence[str], sets: Sequence[Reading]) -> list[int | None]:
    """Each day's condition: the label of the last row that the rule reads at its start.

    Args:
        days: The days, as ISO times at the start of each day.
        sets: The readings of :func:`readings`, with ``conditions.labels`` as the model.

    Returns:
        One label per day, or None when no row with a label was visible.
    """
    return [read_at(sets, _seconds(day)) for day in days]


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
    from open_familyoffice.data.markets.fetchers import BACKFILL
    from open_familyoffice.store import vintages
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store

    record = json.loads((ROOT / "backtests" / f"{unit}.json").read_text())
    store = Store(Path(CACHE) / "shared")
    lines = [store.records(s) for s in conditions.FACTORS]
    released = [vintages.released(ls, BACKFILL.get(s.dataset), False,
                                  s.dataset in vintages.ESTIMATED)
                for ls, s in zip(lines, conditions.FACTORS, strict=True)]  # fmt: skip
    known, rows = factor_rows(lines, released)
    sets = readings(known, rows, lambda rs: conditions.labels(rs, MODEL))
    series = record["series"]
    days = day_labels([str(p[0]) for p in series], sets)
    return {"strategy": unit, "start": series[0][0], "end": series[-1][0],
            "periods": len(series), "conditions": split(series, days)}  # fmt: skip
