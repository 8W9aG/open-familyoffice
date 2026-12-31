"""The months that ALFRED has no vintage for in the OECD's interbank rates (#2764).

FRED carries the OECD's three-month interbank rate of each country (:data:`PREFIX`). ALFRED,
FRED's archive, keeps their vintages from 2013-06-04. For months at a time it kept none. Then one
vintage was the first to hold all the values since the last one. The euro's vintage of 2018-01-03
is the first to hold January 2014 to October 2017. So a rule read the euro's rate for December
2013, 0.27%, until 2018. The Swiss rate has such a hole in 2022 and 2023, and each of the ten
series that this repository registers has one in 2014.

These are rates that the money market quoted each day. The market knew them, so the hole is in the
archive's record. It is no late release. So a value in a hole is dated at its own time plus the
series' usual lag. That lag is the median of the values outside the holes. The date is a model of
the past, as :func:`vintages.estimate` is for the values before a series' first vintage. It is
never later than the vintage that first holds the value. A later revision keeps its own vintage.

One vintage that is the first to hold up to :data:`MOST` months is a late post. That was a real
delay, so its values don't move. The limit is a quarter of a year, and it is a judgment. In the ten
series, read on 2027-01-01, all but 13 of the vintages after the first bring one to three months.
One brings four, one brings five, and the others bring seven to 48.

A month from before a series' first vintage doesn't count here, whichever vintage first holds it.
:func:`vintages.estimate` dates those, from the first vintage on. A date before that vintage would
move its start.

This is for market rates only. A statistic such as payrolls can come out months late, after a
government shutdown. Nobody knew it before then, so dating it earlier would be look-ahead.

The store's files keep the times as the fetcher made them. ``Store.records`` gives the corrected
ones.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from statistics import median
from typing import TYPE_CHECKING, Any

from open_familyoffice.store.records import KNOWN

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "fred"  # the dataset of every series with such holes
PREFIX = "IR3TIB01"  # the OECD's three-month interbank rates, one series for each country
MOST = 3  # the most months that a late post brings at once: a vintage with more ends a hole


def corrected(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with each value in a hole known after the series' usual lag.

    Args:
        source: The series.
        lines: Its lines as the file has them, in the order the tick wrote them.

    Returns:
        The lines, in the same order. A changed line is a new dict. A series that isn't one of
        :data:`PREFIX`, or that has no hole, gives ``lines`` itself.
    """
    if source.dataset != DATASET or not source.symbol.startswith(PREFIX):
        return lines
    first: dict[str, float] = {}  # each month's first vintage
    for line in lines:
        if KNOWN in line["values"]:
            known = line["values"][KNOWN]
            first[line["time"]] = min(known, first.get(line["time"], known))
    start = min(first.values(), default=0.0)  # pragma: no mutate, equivalent: no vintage, no hole
    # vintages.estimate dates the months from before the first vintage.
    since = {time: known for time, known in first.items() if _seconds(time) >= start}
    brought = Counter(since.values())  # how many months each vintage is the first to hold
    holes = {known for known, months in brought.items() if months > MOST}
    lags = [known - _seconds(time) for time, known in since.items() if known not in holes]
    if not holes or not lags:
        return lines
    usual = median(lags)
    filled = {time: known for time, known in since.items() if known in holes}
    return [_moved(line, usual) if KNOWN in line["values"]
            and line["values"][KNOWN] == filled.get(line["time"]) else line
            for line in lines]  # fmt: skip


def _seconds(time: str) -> float:
    """A line's time.

    Args:
        time: The time, in ISO format.

    Returns:
        The time, in seconds since 1970.
    """
    return datetime.fromisoformat(time).timestamp()


def _moved(line: dict[str, Any], usual: float) -> dict[str, Any]:
    """A line in a hole, with its :data:`KNOWN` at its own time plus the usual lag.

    Args:
        line: The line, which has a :data:`KNOWN`.
        usual: The series' usual lag, in seconds.

    Returns:
        A new line. Its :data:`KNOWN` is never later than it was.
    """
    known = min(line["values"][KNOWN], _seconds(line["time"]) + usual)
    return {**line, "values": {**line["values"], KNOWN: known}}
