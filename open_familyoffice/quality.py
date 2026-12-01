"""A series' data quality, as it was known at the time of a read (#441).

Osborne asks that every analysis report its data cleaning, even when nothing changes
(``docs/literature/best-practices-in-data-cleaning.md``). This module reports four faults of
one series: gaps, runs of the same value, suspect moves and revisions. It reads only what
was known at the time of the read, as ``Store.as_of`` does, so the report has no look-ahead.

It never removes or fills a value. A flagged value stays, because an extreme return may be
the crash that matters most (#151). The harness shows the report as a check that doesn't
change the verdict, beside the survivorship check (#231).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from itertools import pairwise
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice.actions import consistent, suspect_splits
from open_familyoffice.evaluation import Check
from open_familyoffice.fetchers import BACKFILL
from open_familyoffice.store import known_times

if TYPE_CHECKING:
    from open_familyoffice.units import Registry, Source

GAP = 3  # the longest run of missing expected days that passes: a holiday is one
STALE = 5  # the shortest run of the same close that counts as stale
JUMP = 8.0  # a return beyond this many trailing standard deviations is suspect
WINDOW = 60  # the trailing returns that give the standard deviation
WARNING = "a warning that doesn't change the verdict (#441)"


@dataclass(frozen=True)
class Quality:
    """What a read of one series found.

    Attributes:
        bars: The bars known at the read.
        missing: The expected days with no bar, or None when gaps weren't counted.
        gaps: The runs of missing expected days.
        longest_gap: The longest of those runs, in expected days.
        stale: The runs of at least :data:`STALE` bars with the same close.
        longest_stale: The longest of those runs, in bars.
        suspect: The times of the suspect moves, in ISO 8601.
        revised: The bar times whose value changed after it was first seen.
    """

    bars: int
    missing: int | None
    gaps: int
    longest_gap: int
    stale: int
    longest_stale: int
    suspect: tuple[str, ...]
    revised: int


def gaps(days: Sequence[date], every_day: bool) -> tuple[int, int, int]:
    """The expected days between the first and the last day that have no bar.

    Args:
        days: The days with a bar, in order.
        every_day: True when every day is expected, as for crypto. Else Monday to Friday.

    Returns:
        How many days are missing, in how many runs, and the longest run.
    """
    missing = runs = longest = 0
    for before, after in pairwise(sorted(set(days))):
        run = sum(1 for k in range(1, (after - before).days)
                  if every_day or (before + timedelta(k)).weekday() < 5)  # fmt: skip
        if run:
            missing, runs, longest = missing + run, runs + 1, max(longest, run)
    return missing, runs, longest


def stale(closes: Sequence[float]) -> tuple[int, int]:
    """The runs of the same close that are at least :data:`STALE` bars long.

    Args:
        closes: The closes, in time order.

    Returns:
        How many such runs there are, and the longest one in bars, or 0.
    """
    runs, longest, run = 0, 0, 1
    for before, after in pairwise([*closes, None]):
        if after == before:
            run += 1
            continue
        if run >= STALE:
            runs, longest = runs + 1, max(longest, run)
        run = 1
    return runs, longest


def jumps(times: Sequence[datetime], closes: Sequence[float]) -> list[datetime]:
    """The bars whose return is beyond :data:`JUMP` trailing standard deviations.

    The deviation comes from the :data:`WINDOW` returns before the bar, so no bar looks ahead.

    Args:
        times: The bars' times.
        closes: Their closes, all positive.

    Returns:
        The times of the suspect bars.
    """
    if len(closes) <= WINDOW + 1:
        return []
    arr = np.asarray(closes, dtype=float)
    returns = arr[1:] / arr[:-1] - 1.0
    wins = np.lib.stride_tricks.sliding_window_view(returns[:-1], WINDOW)
    sds = np.std(wins, axis=1, ddof=1)
    flagged = np.flatnonzero((sds > 0.0) & (np.abs(returns[WINDOW:]) > JUMP * sds))
    return [times[int(i) + WINDOW + 1] for i in flagged]


def revisions(records: Sequence[dict[str, Any]], t: datetime) -> int:
    """How many bar times had a value revised, by the revisions known at ``t``.

    A line is a revision when an earlier line has the same time. A FRED vintage counts as
    one too. Only lines known at ``t`` count, by the rule of ``store.known_times``. The
    back-fill delay is left out, because it moves only a time's first line earlier. A
    revision is known at its own ``seen_at``, which is after that first line.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.

    Returns:
        The number of bar times with more than one value known at ``t``.
    """
    cutoff = t.timestamp()
    counts = Counter(line["time"] for at, line in known_times(list(records), None)
                     if at <= cutoff)  # fmt: skip
    return sum(1 for n in counts.values() if n > 1)


def report(records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None,
           every_day: bool | None = False) -> Quality:  # fmt: skip
    """The data quality of one series, as it was known at ``t``.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read. It must have a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        every_day: Whether every day is expected (True), only Monday to Friday (False), or
            the series isn't daily, so gaps aren't counted (None).

    Returns:
        The report.
    """
    bars = [(b.time, b.close) for b in consistent(records, t, delay)
            if b.close is not None and b.close > 0]  # fmt: skip
    times, closes = [time for time, _ in bars], [close for _, close in bars]
    missing, runs, longest = (None, 0, 0) if every_day is None else gaps(
        [time.date() for time in times], every_day)  # fmt: skip
    suspects = sorted({*suspect_splits(records, t, delay), *jumps(times, closes)})
    found = tuple(s.isoformat() for s in suspects)
    return Quality(len(bars), missing, runs, longest, *stale(closes), found,
                   revisions(records, t))  # fmt: skip


def check(name: str, q: Quality) -> Check:
    """The report as a check that doesn't change the verdict.

    It passes when no gap is longer than :data:`GAP` days, and no run is stale, no move is
    suspect and no value was revised.

    Args:
        name: The series, as the reason names it.
        q: The series' report.

    Returns:
        The check.
    """
    gap = (
        "gaps not counted"
        if q.missing is None
        else (f"{q.missing} expected days missing in {q.gaps} runs, the longest {q.longest_gap}")
    )
    runs = f"{q.stale} runs of {STALE} or more equal closes" + (
        f", the longest {q.longest_stale}" if q.stale else "")  # fmt: skip
    moves = f"{len(q.suspect)} suspect moves" + (f", first {q.suspect[0]}" if q.suspect else "")
    passed = q.longest_gap <= GAP and not q.stale and not q.suspect and not q.revised
    return Check("data quality", passed, f"{WARNING}: {name}, {q.bars} bars: {gap}, {runs}, "
                 f"{moves}, {q.revised} times revised")  # fmt: skip


def checks(registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
           firsts: Mapping[str, Source], at: datetime,
           horizon: str) -> tuple[Check, ...]:  # fmt: skip
    """A check for each ticker's first source, as it was known at ``at``.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        firsts: Each ticker's first source.
        at: When the evaluation is made.
        horizon: The strategy's horizon. Gaps are counted for a daily one only.

    Returns:
        The checks, in the order of the tickers. None changes the verdict.
    """
    return tuple(
        check(ticker, report(
            records[src], at, BACKFILL.get(src.dataset),
            None if horizon != "daily" else registry.tickers[ticker].market == "crypto"))
        for ticker, src in firsts.items())  # fmt: skip
