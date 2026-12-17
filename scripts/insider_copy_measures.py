"""The measures of the paper on the insider-copy family (#3385).

The paper asks two questions of the Form 4 trades of S&P 100 insiders, beside the family's
backtests. First, does an insider's skill when a trade becomes public predict that trade's
outcome (:func:`persistence`)? Second, what does a follower earn after a purchase, by how the
rule chose the insider, and by how long the follower holds (:func:`follow`)?

An insider's record, skill and choice are those of the ``copied`` input
(:mod:`open_familyoffice.grammar.copy_reads`), worked out in the same order. At each bar, the
outcomes that end there are added first. Then the bar's events are read. So no measure here ranks
an insider on a price after the event.

"""

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from open_familyoffice.grammar.copy_reads import Record, chosen, hashed

HORIZONS = (5, 21, 63, 126)  # the bars that a follower holds a stock after a purchase
QUINTILES = 5
LAGS = 6  # the Newey-West lags, in months: a 126-bar outcome spans about six of them


@dataclass(frozen=True)
class Event:
    """One insider's net open-market trade on one bar, as the rule saw it.

    Attributes:
        bar: The first bar at which it was public.
        owner: The insider's CIK.
        net: The net dollars bought; below 0 for a net sale.
        n: The insider's outcomes that had ended by the bar.
        t: The insider's skill at the bar.
        skilled: Whether ``pick: skill`` chose the insider at the bar.
        hashed: Whether ``pick: hash`` chose the insider at the bar.
    """

    bar: int
    owner: int
    net: float
    n: int
    t: float
    skilled: bool
    hashed: bool


def events(stamps: Sequence[float], closes: Sequence[float],
           owners: Iterable[tuple[float, int, float]], hold: int, least: int,
           share: float) -> list[Event]:  # fmt: skip
    """Each insider's events in one company, with the insider's record at each.

    Args:
        stamps: The POSIX times of the company's bars with a close.
        closes: Their closes.
        owners: Each insider's day: when it was public, the insider's CIK and the net dollars.
        hold: The bars of an outcome.
        least: The fewest outcomes of an eligible insider.
        share: The share of insiders that each pick chooses.

    Returns:
        The events, in the order of their bars, and of their insiders within a bar. A day
        public after the last bar has none.
    """
    at: dict[int, dict[int, float]] = {}
    for known, owner, net in owners:
        j = bisect.bisect_left(stamps, known)
        if j < len(stamps):
            day = at.setdefault(j, {})
            day[owner] = day.get(owner, 0.0) + net
    records: dict[int, Record] = {}
    out = []
    for j in range(len(stamps)):
        if (start := j - hold) in at:
            r = closes[j] / closes[start] - 1.0
            for owner, net in at[start].items():
                if net:
                    records.setdefault(owner, Record()).add(math.copysign(r, net))
        if j not in at:
            continue
        skill = chosen(records, "skill", least, share)
        for owner, net in sorted(at[j].items()):
            record = records.get(owner, Record())
            eligible = record.n >= least
            out.append(Event(j, owner, net, record.n, record.t(), owner in skill,
                             eligible and hashed(owner, share)))  # fmt: skip
    return out


def forward(closes: Sequence[float], bar: int, bars: int) -> float | None:
    """The return of a close ``bars`` bars after ``bar``.

    Args:
        closes: The closes.
        bar: The first bar.
        bars: How many bars later.

    Returns:
        The return, or None when the data end first.
    """
    end = bar + bars
    return closes[end] / closes[bar] - 1.0 if end < len(closes) else None


def summary(values: Sequence[float]) -> dict[str, Any]:
    """The count, mean, standard error and t-statistic of values.

    Args:
        values: The values.

    Returns:
        ``n``, ``mean``, ``se`` and ``t``; the last three are None with fewer than 2 values.
    """
    n = len(values)
    if n < 2:
        return {"n": n, "mean": values[0] if n else None, "se": None, "t": None}
    mean = statistics.fmean(values)
    se = statistics.stdev(values) / math.sqrt(n)
    return {"n": n, "mean": mean, "se": se, "t": mean / se if se else None}


def newey_west(values: Sequence[float], lags: int = LAGS) -> dict[str, Any]:
    """The mean of a series, with a standard error robust to its autocorrelation.

    The weights are Bartlett's: ``1 - k / (lags + 1)`` at lag ``k`` (Newey & West, 1987).

    Args:
        values: The series, such as a spread in each month.
        lags: The lags.

    Returns:
        ``n``, ``mean``, ``se`` and ``t``; the last two are None when the variance is not
        above 0 or there are fewer than 2 values.
    """
    n = len(values)
    if n < 2:
        return {"n": n, "mean": values[0] if n else None, "se": None, "t": None}
    mean = statistics.fmean(values)
    d = [v - mean for v in values]
    var = sum(x * x for x in d) / n
    for k in range(1, min(lags, n - 1) + 1):
        weight = 1.0 - k / (lags + 1)
        var += 2.0 * weight * sum(d[i] * d[i - k] for i in range(k, n)) / n
    if var <= 0:
        return {"n": n, "mean": mean, "se": None, "t": None}
    se = math.sqrt(var / n)
    return {"n": n, "mean": mean, "se": se, "t": mean / se}


def quintile(rank: int, count: int, groups: int = QUINTILES) -> int:
    """The group of a rank among ``count`` ranks, from 1 (lowest) to ``groups``.

    Args:
        rank: The rank, from 0 for the lowest.
        count: The ranks.
        groups: The groups.

    Returns:
        The group.
    """
    return rank * groups // count + 1


def persistence(rows: Sequence[Mapping[str, Any]], key: str) -> dict[str, Any]:
    """Whether the skill at an event predicts its outcome, in monthly cross-sections.

    In each month, the eligible insiders' events are ranked by skill into quintiles. A
    month with fewer events than quintiles is left out.

    Args:
        rows: Each event's ``month``, ``t`` and outcome under ``key``, of eligible insiders
            only. An outcome of None is left out.
        key: The outcome's field.

    Returns:
        Each quintile's summary over all its events (``quintiles``), and the monthly spread
        of the top quintile's mean outcome over the bottom's, with Newey-West errors
        (``spread``).
    """
    months: dict[str, list[Mapping[str, Any]]] = {}
    for row in rows:
        if row[key] is not None:
            months.setdefault(row["month"], []).append(row)
    pooled: dict[int, list[float]] = {q: [] for q in range(1, QUINTILES + 1)}
    spreads = []
    for month in sorted(months):
        found = sorted(months[month], key=lambda r: r["t"])
        if len(found) < QUINTILES:
            continue
        groups: dict[int, list[float]] = {q: [] for q in range(1, QUINTILES + 1)}
        for i, row in enumerate(found):
            groups[quintile(i, len(found))].append(row[key])
        for q, values in groups.items():
            pooled[q] += values
        spreads.append(statistics.fmean(groups[QUINTILES]) - statistics.fmean(groups[1]))
    return {"quintiles": [{"quintile": q, **summary(v)} for q, v in pooled.items()],
            "spread": newey_west(spreads)}  # fmt: skip


def follow(rows: Sequence[Mapping[str, Any]], keys: Sequence[str]) -> dict[str, Any]:
    """A follower's mean return after purchases, by month, at each holding.

    Each month's purchases are averaged first, so a busy month counts once. The months'
    means then have Newey-West errors.

    Args:
        rows: Each purchase's ``month`` and its outcomes under ``keys``.
        keys: The outcomes' fields.

    Returns:
        Each key's summary over the months, and the count of purchases with that outcome.
    """
    out = {}
    for key in keys:
        months: dict[str, list[float]] = {}
        for row in rows:
            if row[key] is not None:
                months.setdefault(row["month"], []).append(row[key])
        means = [statistics.fmean(months[m]) for m in sorted(months)]
        out[key] = newey_west(means) | {"purchases": sum(len(v) for v in months.values())}
    return out


def index_levels(series: Mapping[str, tuple[Sequence[str], Sequence[float]]]) -> dict[str, float]:
    """An equal-weighted index of stocks, rebalanced each day, by date.

    Args:
        series: Each stock's dates (YYYY-MM-DD, ascending) and closes.

    Returns:
        The index's level on each date that any stock has, from 1 on the first. A day's
        return is the mean of the stocks that have a close on that day and on their
        previous date.
    """
    returns: dict[str, list[float]] = {}
    for dates, closes in series.values():
        for i in range(1, len(dates)):
            returns.setdefault(dates[i], []).append(closes[i] / closes[i - 1] - 1.0)
        if dates:
            returns.setdefault(dates[0], [])
    level, out = 1.0, {}
    for day in sorted(returns):
        if returns[day]:
            level *= 1.0 + statistics.fmean(returns[day])
        out[day] = level
    return out


def held(bars: Mapping[str, Sequence[int]], dates: Mapping[str, Sequence[str]],
         window: int, since: str = "") -> dict[str, Any]:  # fmt: skip
    """How many stocks had a purchase in the last ``window`` bars, on each date.

    Args:
        bars: Each stock's bars with a purchase.
        dates: Each stock's dates, one per bar.
        window: The bars that a purchase keeps a stock held.
        since: The first date counted, YYYY-MM-DD.

    Returns:
        ``mean``: the mean count over every date from ``since`` that any stock has, and
        ``zero``: the share of those dates with none.
    """
    counts: dict[str, int] = {}
    for ticker, days in dates.items():
        marks = set(bars.get(ticker, ()))
        last = None
        for i, day in enumerate(days):
            if i in marks:
                last = i
            if day >= since:
                counts[day] = counts.get(day, 0) + (last is not None and i - last < window)
    found = list(counts.values())
    if not found:
        return {"mean": None, "zero": None}
    return {"mean": statistics.fmean(found), "zero": sum(c == 0 for c in found) / len(found)}
