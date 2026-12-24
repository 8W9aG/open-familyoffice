"""The ``cup`` input on a ticker's bars: its national team's cup matches (#1912).

A ticker's ``team`` names its country's national team. The team's series in
``international-results`` has two lines for each match of the World Cup or a continental cup
(:mod:`cups`). Each line keeps when the fixture was public (:data:`cups.ANNOUNCED`). A result
line also keeps when the result was public (:data:`store.KNOWN`).

- ``cup(plays)`` is 1 at a bar when two things hold. The team plays a match from the bar's
  date to the day before the next weekday. The fixture is public by the bar's time. A rule
  acts at a bar and holds to the close of the next bar. So on a US fund's daily bars, a rule
  that reads ``cup(plays)`` holds the session after each match. For a match on Wednesday,
  that is Wednesday's close to Thursday's. For a match at the weekend, it is Friday's close
  to Monday's.
- ``cup(loss)`` is 1 at the first bar that can see a loss of the team. So a loss counts once,
  as a jump does for ``emotion``. A loss public before the ticker's first bar counts at no
  bar, so a fund's first bar doesn't act on old losses.

The bar's date is its date in UTC, as for ``month_end``. A US fund's daily bar starts at
00:00 New York time, so its date in UTC is its trading day. A ticker with no ``team`` is 0 at
each bar.

A bar's value depends only on its own time and on the times stored on the lines. The feed
shows a line only from the time that the line was public. So a line that the feed shows
later can't change an earlier bar. So a reading keeps the values of the bars before the
newest, and works out only the new bars.
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any

from open_familyoffice.data.markets import cups
from open_familyoffice.store.store import KNOWN
from open_familyoffice.units import Source

PLAYS, LOSS = "plays", "loss"  # the fields of spec.CUP_FIELDS
FRIDAY = 4  # date.weekday() of a Friday


@dataclass
class Kept:
    """The values of one ticker's bars before its newest, as a reading worked them out."""

    stamps: list[float] = field(default_factory=list)  # the bars' times, as read then
    values: list[float] = field(default_factory=list)


def next_weekday(day: date) -> date:
    """The first weekday after a day.

    Args:
        day: The day.

    Returns:
        The day after it, or the Monday after it from a Friday, a Saturday or a Sunday.

    Examples:
        >>> next_weekday(date(2024, 6, 19)).isoformat()  # a Wednesday
        '2024-06-20'
        >>> next_weekday(date(2024, 6, 21)).isoformat()  # a Friday
        '2024-06-24'
        >>> next_weekday(date(2024, 6, 22)).isoformat()  # a Saturday
        '2024-06-24'
    """
    ahead = 1 if day.weekday() < FRIDAY else 7 - day.weekday()
    return day + timedelta(days=ahead)


def _plays(stamp: float, day: date, fixtures: list[tuple[date, float]]) -> float:
    """1 when the team plays from ``day`` to the day before the next weekday, public by then.

    Args:
        stamp: The bar's time, or the reading's for the newest bar, in POSIX seconds.
        day: The bar's date in UTC.
        fixtures: Each match's date and when its fixture was public, by date.

    Returns:
        1.0 or 0.0.
    """
    end = next_weekday(day)
    at = bisect.bisect_left(fixtures, (day,))  # (day,) sorts before each (day, time)
    while at < len(fixtures) and fixtures[at][0] < end:
        if fixtures[at][1] <= stamp:
            return 1.0
        at += 1
    return 0.0


def _lost(stamp: float, before: float, losses: list[float]) -> float:
    """1 when a loss was public after the bar before and by this bar.

    Args:
        stamp: The bar's time, or the reading's for the newest bar, in POSIX seconds.
        before: The time of the bar before. For the first bar, its own time: a loss public
            before the ticker's first bar counts at no bar.
        losses: When each loss was public, in order.

    Returns:
        1.0 or 0.0.
    """
    at = bisect.bisect_right(losses, before)
    return 1.0 if at < len(losses) and losses[at] <= stamp else 0.0


def on_bars(ctx: Any, name: str) -> list[float]:
    """One field of the ticker's team's cup matches, on its bars with a close (#1912).

    Args:
        ctx: The reading (``interpreter_context.Context``): its ticker, data, history and time.
        name: :data:`PLAYS` or :data:`LOSS`.

    Returns:
        One value per bar, oldest first: 1.0 or 0.0. All 0.0 when the ticker has no team.
    """
    stamps = list(ctx.priced_stamps())
    team = ctx.data.registry.tickers[ctx.ticker].team  # the ticker's ``team`` field
    if team is None or not stamps:
        return [0.0] * len(stamps)
    lines = ctx.data.series.get(Source(cups.DATASET, cups.slug(team)), [])
    fixtures = sorted({(datetime.fromisoformat(b.time).date(), b.values[cups.ANNOUNCED])
                       for b in lines})  # fmt: skip
    losses = sorted(b.values[KNOWN] for b in lines if b.values.get(cups.RESULT) == cups.LOSS)
    key = ("cup", ctx.ticker, name)  # pragma: no mutate, equivalent: any other key works too
    kept = ctx.history.get(key)
    if not isinstance(kept, Kept) or kept.stamps != stamps[: len(kept.stamps)]:
        kept = Kept()
    ctx.history[key] = kept
    now = max(stamps[-1], ctx.cutoff(0))  # the newest bar sees what the reading sees

    def value(i: int, stamp: float) -> float:
        """The value of the bar at index ``i`` with the time ``stamp``.

        Args:
            i: The bar's index.
            stamp: The time that it reads at.

        Returns:
            1.0 or 0.0.
        """
        if name == PLAYS:
            return _plays(stamp, datetime.fromtimestamp(stamps[i], UTC).date(), fixtures)
        return _lost(stamp, stamps[max(i - 1, 0)], losses)

    for i in range(len(kept.values), len(stamps) - 1):
        kept.values.append(value(i, stamps[i]))
    kept.stamps = stamps[:-1]
    return [*kept.values, value(len(stamps) - 1, now)]
