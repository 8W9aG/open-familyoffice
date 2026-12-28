"""A series' data quality, as it was known at the time of a read (#441).

Osborne asks that every analysis report its data cleaning, even when nothing changes
(``docs/literature/best-practices-in-data-cleaning.md``). This module reports four faults of
one series: gaps, runs of the same value, suspect moves and revisions. It reads only what
was known at the time of the read, as ``Store.as_of`` does, so the report has no look-ahead.

It never removes or fills a value. A flagged value stays, because an extreme return may be
the crash that matters most (#151). One rule is stricter, and the harness skips the bars
it finds: a close far from two neighbours that agree (``storage.bad_prints``, #2414). The
harness shows the report as a check that doesn't change the verdict, beside the
survivorship check (#231).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from itertools import pairwise
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice.data.markets.actions import consistent, suspect_splits
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.evaluation import evaluation
from open_familyoffice.evaluation.evaluation import Check
from open_familyoffice.schedule import bar_horizon
from open_familyoffice.store.store import known_times

if TYPE_CHECKING:
    from open_familyoffice.units import Registry, Source, Strategy

GAP = 3  # the longest run of missing expected days that passes: a holiday is one
STALE = 5  # the shortest run of the same close that counts as stale
JUMP = 8.0  # a return beyond this many trailing standard deviations is suspect
BAD_TICK = 4.0  # Chan's threshold in trailing standard deviations (#439)
WINDOW = 60  # the trailing returns that give the standard deviation
WARNING = f"{evaluation.WARNING} (#441)"
BAD_TICK_WARNING = f"{evaluation.WARNING} (#439)"


@dataclass(frozen=True)
class BadTick:
    """One bar whose return is beyond a set number of trailing standard deviations (#439).

    Attributes:
        time: The bar's time.
        move: The bar's return, ``close_t / close_{t-1} - 1``.
        z: How many trailing standard deviations the move is from zero.
    """

    time: datetime
    move: float
    z: float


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


def bad_ticks(
    times: Sequence[datetime],
    closes: Sequence[float],
    sigmas: float = BAD_TICK,
    window: int = WINDOW,
) -> list[BadTick]:
    """The bars whose return is beyond ``sigmas`` trailing standard deviations (#439).

    The deviation comes from the ``window`` returns before the bar, so no bar looks ahead.
    Chan uses :data:`BAD_TICK` (4).

    Args:
        times: The bars' times.
        closes: Their closes, all positive.
        sigmas: The threshold in trailing standard deviations, positive.
        window: How many past returns give the standard deviation, at least 2.

    Returns:
        Each flagged bar's time, return and trailing standard-deviation multiple.

    Raises:
        ValueError: ``sigmas`` isn't positive, or ``window`` is under 2.
    """
    if sigmas <= 0 or window < 2:
        raise ValueError(f"sigmas must be positive and window at least 2: {sigmas}, {window}")
    if len(closes) <= window + 1:
        return []
    arr = np.asarray(closes, dtype=float)
    returns = arr[1:] / arr[:-1] - 1.0
    wins = np.lib.stride_tricks.sliding_window_view(returns[:-1], window)
    sds = np.std(wins, axis=1, ddof=1)
    tail = returns[window:]
    flagged = np.flatnonzero((sds > 0.0) & (np.abs(tail) > sigmas * sds))
    return [
        BadTick(
            times[int(i) + window + 1],
            float(tail[int(i)]),
            float(abs(tail[int(i)]) / sds[int(i)]),
        )
        for i in flagged
    ]


def jumps(times: Sequence[datetime], closes: Sequence[float]) -> list[datetime]:
    """The bars whose return is beyond :data:`JUMP` trailing standard deviations.

    The deviation comes from the :data:`WINDOW` returns before the bar, so no bar looks ahead.

    Args:
        times: The bars' times.
        closes: Their closes, all positive.

    Returns:
        The times of the suspect bars.
    """
    return [tick.time for tick in bad_ticks(times, closes, JUMP, WINDOW)]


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


def _quality(
    times: Sequence[datetime],
    closes: Sequence[float],
    records: Sequence[dict[str, Any]],
    t: datetime,
    delay: timedelta | None,
    every_day: bool | None,
) -> Quality:
    """Build :class:`Quality` from already-adjusted ``times`` and ``closes``.

    Args:
        times: Each valid bar's time, in order.
        closes: Its positive close.
        records: The series' raw lines, for split checks and revision counts.
        t: The time of the read.
        delay: The dataset's back-fill delay, or None.
        every_day: Calendar mode passed to :func:`gaps`, or None to skip gap counts.

    Returns:
        The quality report.
    """
    missing, runs, longest = (None, 0, 0) if every_day is None else gaps(
        [time.date() for time in times], every_day)  # fmt: skip
    suspects = sorted({*suspect_splits(records, t, delay), *jumps(times, closes)})
    found = tuple(s.isoformat() for s in suspects)
    return Quality(len(times), missing, runs, longest, *stale(closes), found,
                   revisions(records, t))  # fmt: skip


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
    return _quality(times, closes, records, t, delay, every_day)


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


def bad_tick_checks(
    name: str, flagged: Sequence[BadTick], sigmas: float = BAD_TICK
) -> tuple[Check, ...]:
    """A warning for each flagged bar, naming the series, bar, move and multiple (#439).

    Args:
        name: The series, as each warning names it.
        flagged: The bars flagged by :func:`bad_ticks`.
        sigmas: The threshold in trailing standard deviations.

    Returns:
        One check per flagged bar, or none when no bar was flagged. None changes the verdict.
    """
    return tuple(
        Check(
            "bad tick",
            False,
            f"{BAD_TICK_WARNING}: {name} bar {tick.time.isoformat()} moved {tick.move:+.2%} "
            f"({tick.z:.1f}σ, over {sigmas:g}σ)",
        )
        for tick in flagged
    )


def checks(registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
           firsts: Mapping[str, Source], at: datetime, horizon: str,
           sigmas: float = BAD_TICK) -> tuple[Check, ...]:  # fmt: skip
    """Quality and bad-tick checks for each ticker's first source, as known at ``at``.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        firsts: Each ticker's first source.
        at: When the evaluation is made.
        horizon: The strategy's horizon. Gaps are counted for a daily one only.
        sigmas: The bad-tick threshold in trailing standard deviations (#439).

    Returns:
        Each ticker's data-quality check followed by any bad-tick warnings. None changes
        the verdict.
    """
    quality_out: list[Check] = []
    tick_out: list[Check] = []
    delays = backfill(bar_horizon(horizon))  # an hourly strategy's bars are hourly (#1229)
    for ticker, src in firsts.items():
        delay = delays.get(src.dataset)
        every_day = None if horizon != "daily" else registry.tickers[ticker].market == "crypto"
        bars = [(b.time, b.close) for b in consistent(records[src], at, delay)
                if b.close is not None and b.close > 0]  # fmt: skip
        times, closes = [time for time, _ in bars], [close for _, close in bars]
        quality_out.append(check(ticker, _quality(times, closes, records[src], at, delay,
                                                  every_day)))  # fmt: skip
        tick_out.extend(bad_tick_checks(ticker, bad_ticks(times, closes, sigmas), sigmas))
    return tuple(quality_out + tick_out)


def holes(times: Sequence[datetime], limit: timedelta) -> list[tuple[datetime, timedelta]]:
    """The bars after which no bar comes for longer than ``limit``, though a later one does.

    Args:
        times: The bars' times, in order.
        limit: The longest time between two bars that is not a hole.

    Returns:
        The last bar's time before each hole, and the time from it to the next bar.
    """
    return [(a, b - a) for a, b in pairwise(times) if b - a > limit]


def read_checks(
    registry: Registry,
    records: Mapping[Source, Sequence[dict[str, Any]]],
    strategy: Strategy,
    at: datetime,
    ended: timedelta,
) -> tuple[Check, ...]:
    """Quality checks of the tickers that a rule only reads, and of each ticker's holes (#2219).

    A rule reads a ticker as ended once its last bar is older than ``ended``. So inside a hole
    in the data it has no value, and a gate on it closes. These checks run after the simulate
    phase, so that they don't change the key of its cached bundle.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategy: The strategy.
        at: When the evaluation is made. Only what was known by then is used.
        ended: How old a ticker's last bar can be before a rule reads it as ended
            (``strategies.ENDED``).

    Returns:
        A report for each ticker in ``strategy.reads``, then a warning for each ticker, held
        or read, that has a hole. None changes the verdict.
    """
    reports: list[Check] = []
    warnings: list[Check] = []
    delays = backfill(bar_horizon(strategy.horizon))
    for ticker in dict.fromkeys((*strategy.tickers, *strategy.reads)):
        src = registry.tickers[ticker].price_in(records)
        delay = delays.get(src.dataset)
        name = ticker if ticker in strategy.tickers else f"{ticker} (read, not held)"
        bars = [(b.time, b.close) for b in consistent(records[src], at, delay)
                if b.close is not None and b.close > 0]  # fmt: skip
        times, closes = [time for time, _ in bars], [close for _, close in bars]
        if ticker not in strategy.tickers:
            every_day = (None if strategy.horizon != "daily"
                         else registry.tickers[ticker].market == "crypto")  # fmt: skip
            reports.append(check(name, _quality(times, closes, records[src], at, delay,
                                                every_day)))  # fmt: skip
        if found := holes(times, ended):
            longest = max(gap for _, gap in found)
            warnings.append(Check("data quality", False, (
                f"{evaluation.WARNING} (#2219): {name}, {len(found)} gaps of more than "
                f"{ended.days} days between two bars, the first after "
                f"{found[0][0].date().isoformat()}, the longest {longest.days} days. "
                f"{ended.days} days into a gap, a rule reads the ticker as ended")))  # fmt: skip
    return tuple(reports + warnings)
