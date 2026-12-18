"""The measures of the paper on the fund-copy family (#3391).

The paper asks two questions of the 13F filers' opened and closed positions in S&P 100 stocks,
beside the family's backtests. First, does a filer's skill when a report becomes public predict
the outcome of its positions (:func:`insider_copy_measures.persistence`)? Second, what does a
follower earn after an opened position, by how the rule chose the filer
(:func:`insider_copy_measures.follow`)?

A filer's record, skill and choice are those of the ``followed`` input
(:mod:`open_familyoffice.grammar.filer_reads`), worked out in the same order. The bars of all
stocks are read in time order. At each time, the outcomes that end then are added first, in
every stock. Then the events of that time are read. So no measure here ranks a filer on a
price after the event.
"""

from __future__ import annotations

import bisect
import heapq
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from open_familyoffice.grammar.copy_reads import Record, chosen, hashed


@dataclass(frozen=True)
class Event:
    """One filer's net opened or closed position in one stock on one bar, as the rule saw it.

    Attributes:
        ticker: The stock.
        bar: The first bar at which it was public.
        filer: The filer's CIK.
        sign: +1 for an opened position, -1 for a closed one.
        n: The filer's outcomes, in any stock, that had ended by the bar.
        t: The filer's skill at the bar.
        skilled: Whether ``pick: skill`` chose the filer at the bar.
        hashed: Whether ``pick: hash`` chose the filer at the bar.
    """

    ticker: str
    bar: int
    filer: int
    sign: float
    n: int
    t: float
    skilled: bool
    hashed: bool


Stock = tuple[Sequence[float], Sequence[float], Iterable[tuple[float, int, float]]]


def _placed(stamps: Sequence[float], found: Iterable[tuple[float, int, float]]
            ) -> dict[int, dict[int, float]]:  # fmt: skip
    """Each bar's events, by filer: the net sign.

    Args:
        stamps: The POSIX times of the stock's bars with a close.
        found: Each event: when it was public, the filer's CIK and the sign.

    Returns:
        The net sign of each filer at the first bar at or after its event. An event before
        the first bar, or after the last, is left out, as ``followed`` leaves it out.
    """
    at: dict[int, dict[int, float]] = {}
    for known, filer, sign in found:
        j = bisect.bisect_left(stamps, known)
        if stamps and known >= stamps[0] and j < len(stamps):
            day = at.setdefault(j, {})
            day[filer] = day.get(filer, 0.0) + sign
    return at


def events(stocks: Mapping[str, Stock], hold: int, least: int, share: float) -> list[Event]:
    """Each filer's events in every stock, with the filer's record across them at each.

    Args:
        stocks: Each stock's bar times, closes, and events (when public, filer and sign).
        hold: The bars of an outcome.
        least: The fewest outcomes of an eligible filer.
        share: The share of filers that each pick chooses.

    Returns:
        The events with a net sign, in time order, then by stock and filer.
    """
    at = {t: _placed(s[0], s[2]) for t, s in stocks.items()}
    records: dict[int, Record] = {}
    out: list[Event] = []
    heap = [(s[0][0], t, 0) for t, s in stocks.items() if s[0]]
    heapq.heapify(heap)
    while heap:
        now = heap[0][0]
        group = []
        while heap and heap[0][0] == now:
            group.append(heapq.heappop(heap)[1:])
        for t, j in group:
            closes = stocks[t][1]
            for filer, net in at[t].get(j - hold, {}).items():
                if net:
                    r = closes[j] / closes[j - hold] - 1.0
                    records.setdefault(filer, Record()).add(r if net > 0 else -r)
        skill: set[int] | None = None
        for t, j in sorted(group):
            for filer, net in sorted(at[t].get(j, {}).items()):
                if not net:
                    continue
                if skill is None:
                    skill = chosen(records, "skill", least, share)
                record = records.get(filer, Record())
                out.append(Event(t, j, filer, 1.0 if net > 0 else -1.0, record.n, record.t(),
                                 filer in skill,
                                 record.n >= least and hashed(filer, share)))  # fmt: skip
            if j + 1 < len(stocks[t][0]):
                heapq.heappush(heap, (stocks[t][0][j + 1], t, j + 1))
    return out


def held(nets: Mapping[str, Mapping[int, float]], dates: Mapping[str, Sequence[str]],
         window: int, since: str = "") -> dict[str, float | None]:  # fmt: skip
    """How many stocks had a net count above 0 over the last ``window`` bars, on each date.

    It is the count of the stocks that the rule's condition on ``followed`` holds.

    Args:
        nets: Each stock's net count of chosen filers at each bar with one.
        dates: Each stock's dates, one per bar.
        window: The bars of the sum.
        since: The first date counted, YYYY-MM-DD.

    Returns:
        ``mean``: the mean count over every date from ``since`` that any stock has,
        ``zero``: the share of those dates with none, and ``first``: the first date with one.
    """
    counts: dict[str, int] = {}
    for ticker, days in dates.items():
        marks = nets.get(ticker, {})
        total = 0.0
        for i, day in enumerate(days):
            total += marks.get(i, 0.0) - marks.get(i - window, 0.0)
            if day >= since:
                counts[day] = counts.get(day, 0) + (total > 0)
    found = list(counts.values())
    if not found:
        return {"mean": None, "zero": None, "first": None}
    return {"mean": sum(found) / len(found), "zero": sum(c == 0 for c in found) / len(found),
            "first": min((d for d, c in counts.items() if c), default=None)}  # fmt: skip


def since(series: Sequence[Sequence[Any]], day: str, per_year: float = 252.0
          ) -> dict[str, float]:  # fmt: skip
    """A unit's and its benchmark's growth and return a year from ``day`` on.

    Args:
        series: The record's rows: the time, the unit's net return and the benchmark's.
        day: The first date, YYYY-MM-DD.
        per_year: The periods in a year.

    Returns:
        ``days``, ``unit`` and ``benchmark`` (the growth of 1), and each one's ``a year``.
    """
    kept = [row for row in series if row[0][:10] >= day]
    unit = math.prod(1.0 + row[1] for row in kept)
    bench = math.prod(1.0 + row[2] for row in kept)
    years = len(kept) / per_year
    return {"days": len(kept), "unit": unit, "benchmark": bench,
            "unit a year": unit ** (1 / years) - 1.0,
            "benchmark a year": bench ** (1 / years) - 1.0}  # fmt: skip


# The events of sec-13f-filer-sizes (#3411), by kind and sign: each name's kind and sign.
KINDS = {"opened": (0.0, 1.0), "closed": (0.0, -1.0), "increased": (1.0, 1.0),
         "cut": (1.0, -1.0), "amended": (2.0, 1.0)}  # fmt: skip
Sized = tuple[float, int, float, float, float]  # when public, filer, sign, kind and weight


def sized(stamps: Sequence[float], found: Iterable[Sized]) -> list[tuple[int, int, str, float]]:
    """Each filer's net events of one stock in ``sec-13f-filer-sizes``, by bar and kind.

    Two events of one filer, bar and kind net out, as when the stock's CUSIP changed between
    two reports. An event before the first bar, or after the last, is left out.

    Args:
        stamps: The POSIX times of the stock's bars with a close.
        found: Each event: when it was public, the filer's CIK, the sign, the kind and the
            weight.

    Returns:
        Each net event's bar, filer, name (one of :data:`KINDS`) and weight, in order.
    """
    names = {v: k for k, v in KINDS.items()}
    nets: dict[tuple[int, int, float], list[float]] = {}
    for known, filer, sign, kind, weight in found:
        j = bisect.bisect_left(stamps, known)
        if stamps and known >= stamps[0] and j < len(stamps):
            net = nets.setdefault((j, filer, kind), [0.0, 0.0])
            net[0] += sign
            net[1] += sign * weight
    out = []
    for (j, filer, kind), (sign, weight) in sorted(nets.items()):
        side = (kind, 1.0 if sign > 0 else -1.0)
        if sign and side in names:
            out.append((j, filer, names[side], abs(weight)))
    return out


def monthly(rows: Sequence[Mapping[str, Any]], key: str) -> dict[str, float]:
    """Each month's mean outcome.

    Args:
        rows: The rows, each with a ``month`` and the outcome under ``key``.
        key: The outcome's field. An outcome of None is left out.

    Returns:
        The mean of each month with an outcome.
    """
    months: dict[str, list[float]] = {}
    for row in rows:
        if row[key] is not None:
            months.setdefault(row["month"], []).append(row[key])
    return {m: sum(v) / len(v) for m, v in months.items()}


def paired(a: Sequence[Mapping[str, Any]], b: Sequence[Mapping[str, Any]], key: str,
           lags: int = 6) -> dict[str, Any]:  # fmt: skip
    """The monthly mean of one group's outcome less another's, with Newey-West errors.

    Args:
        a: The first group's rows, each with a ``month`` and the outcome under ``key``.
        b: The second group's rows.
        key: The outcome's field. An outcome of None is left out.
        lags: The Newey-West lags, in months.

    Returns:
        ``n`` (the months with both groups), ``mean``, ``se`` and ``t`` of the differences.
    """
    from insider_copy_measures import newey_west

    first, second = monthly(a, key), monthly(b, key)
    return newey_west([first[m] - second[m] for m in sorted(first) if m in second], lags)
