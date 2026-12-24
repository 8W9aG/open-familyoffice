"""The inputs ``overnight_news``, ``log_range``, ``log_hold`` and ``gap`` on a ticker's bars.

``overnight_news`` and ``log_range`` are from #2092, ``gap`` from #2481 and ``log_hold`` from #2600.

A backtest reads a rule again at each bar, on a feed that only grows (:mod:`tracks`). So each
ticker keeps the counts of the nights that are over, and a reading adds only the new ones.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, time
from typing import Any

from open_familyoffice.data.macro import gdelt
from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.overnight import gaps
from open_familyoffice.overnight.counts import (
    WINDOW,
    mean_before,
    parkinson,
    surprise,
    window_count,
)
from open_familyoffice.overnight.opens import NEW_YORK, OPENING, opening
from open_familyoffice.rules.tracks import _extend_track

HOLD = "log_hold"  # the log of the variance from the bar's open to the next open (#2600)
INPUTS = ("log_range", HOLD, "overnight_news", gaps.NAME)  # the inputs that :func:`read` gives
DAY = 86_400.0  # seconds
NIGHTS, TIMES, MENTIONS = "nights", "times", "mentions"  # the names of what a reading keeps
CLOSING = time(16)  # a night starts at this time in New York (#2076)


@dataclass
class Nights:
    """One ticker's nights, worked out up to the newest bar that a reading has seen."""

    bars: Any  # the feed's list of the ticker's prices, which grows in place
    start: int  # the index of the first bar whose night GDELT can cover
    ends: list[float] = field(default_factory=list)  # when each night ended
    counts: list[float | None] = field(default_factory=list)  # each night's count
    values: list[float] = field(default_factory=list)  # each value from the first full window


def log_ranges(bars: Sequence[Any]) -> list[float]:
    """The log of each bar's variance by its range (:func:`counts.parkinson`).

    Args:
        bars: The ticker's bars.

    Returns:
        One value for each bar with a close, as ``price`` reads them. It is NaN for a bar with
        no high, no low or no range.
    """
    out = []
    for b in bars:
        if CLOSE in b.values:
            found = parkinson(b.values.get("High", 0.0), b.values.get("Low", 0.0))
            out.append(math.nan if found is None else math.log(found))
    return out


def _closes(bars: Sequence[Any]) -> list[float]:
    """Each bar's close, for each bar with a close.

    Args:
        bars: The ticker's bars.

    Returns:
        The closes.
    """
    return [b.values[CLOSE] for b in bars if CLOSE in b.values]


def _opens(bars: Sequence[Any]) -> list[float]:
    """Each bar's open plus its dividend, for each bar with a close.

    Args:
        bars: The ticker's bars.

    Returns:
        The values, 0 for a bar with no open.
    """
    return [b.values.get("Open", 0.0) + b.values.get(DIVIDEND, 0.0)
            for b in bars if CLOSE in b.values]  # fmt: skip


def hold(log_range: float, close: float, opened: float) -> float:
    """The log of the variance from one open to the next: ln(range variance + gap²) (#2600).

    Args:
        log_range: The log of the session's range variance (:func:`log_ranges`).
        close: The session's close.
        opened: The next open, plus the next bar's dividend, so an ex-date isn't a fall.

    Returns:
        The value. NaN when ``log_range`` is NaN or a price isn't positive.

    Examples:
        >>> round(hold(math.log(0.0001), 100.0, 101.0), 4)
        -8.5222
        >>> math.isnan(hold(math.log(0.0001), 100.0, 0.0))
        True
        >>> math.isnan(hold(math.log(0.0001), 0.0, 1.0)), round(hold(math.log(0.0001), 0.5, 0.5), 4)
        (True, -9.2103)
    """
    if not (opened > 0 and close > 0):
        return math.nan
    return math.log(math.exp(log_range) + math.log(opened / close) ** 2)


def log_holds(ctx: Any) -> list[float]:
    """The log of each bar's variance from its open to the next bar's open (#2600).

    A position that fills at the open of day t is held to the open of the next day. So it
    carries day t's session and the night after it. The value is :func:`hold` of the bar's
    range variance, its close, and the open of the next bar with a close. The feed gives every
    bar on one share basis, so a split gives no gap. The newest value waits for the next open,
    so each reading works it out again.

    Args:
        ctx: The reading (``interpreter_context.Context``).

    Returns:
        One value for each bar with a close, oldest first. It is NaN for the newest bar, whose
        next open isn't known yet.
    """
    bars, key = ctx.data.ticker(ctx.ticker), (ctx.ticker, HOLD)
    ranges = _extend_track(ctx.history, (ctx.ticker, "log_range"), bars, log_ranges)
    # Equivalent mutants: any key that no other track uses gives the same values.
    closes = _extend_track(ctx.history, (*key, CLOSE), bars, _closes)  # pragma: no mutate
    opens = _extend_track(ctx.history, (*key, "Open"), bars, _opens)  # pragma: no mutate
    kept = ctx.history.get(key)
    if kept is None or kept[0] is not ranges:  # new, or the feed rebuilt its view
        kept = ctx.history[key] = (ranges, [])
    values: list[float] = kept[1]
    del values[-1:]  # pragma: no mutate, equivalent: the values worked out again are the same
    for i in range(len(values), len(ranges)):
        later = opens[i + 1] if i + 1 < len(opens) else math.nan
        values.append(hold(ranges[i], closes[i], later))
    return values


def _add(state: Nights, count: float | None, end: float) -> None:
    """Add one night's count, and its value once the trailing window is full.

    Args:
        state: The ticker's nights.
        count: The night's count, or None when GDELT served too few batches.
        end: When the night ended.
    """
    mean = mean_before(state.counts[-WINDOW:])
    state.ends.append(end)
    state.counts.append(count)
    if state.values or mean is not None:
        found = surprise(count, mean)
        state.values.append(0.0 if found is None else found)  # no reading: a normal night


def on_bars(ctx: Any) -> list[float]:
    """A ticker's abnormal overnight news count, on its bars with a close (#2076, #2092).

    Bar i's night runs from 16:00 in New York on its day to 09:30 on the next bar's day. The
    newest bar's night ends at 09:30 on the day of the reading. The value is ln(1 + count) less
    ln(1 + the mean count of the 60 nights before). It is 0, a normal night, when GDELT served
    too few batches or the ticker's mean is under the floor. So an outage at GDELT doesn't sell
    the book. The bars before the trailing mean has its 40 nights are left out.

    Args:
        ctx: The reading (``interpreter_context.Context``), at or after 09:30 of its day.

    Returns:
        One value per bar, oldest first. The last is at the newest bar. None when the reading
        is before its day's open.
    """
    stamps = ctx.priced_stamps()
    key = (NIGHTS, ctx.ticker)
    batches = ctx._series_bars(gdelt.DATASET, gdelt.ALL)
    served = _extend_track(ctx.history, (NIGHTS, gdelt.ALL), batches, _times)
    if not stamps or not served or ctx.now is None:
        return []
    today = datetime.combine(ctx.now.astimezone(NEW_YORK).date(), OPENING, NEW_YORK)
    if not stamps[-1] < today.timestamp() <= ctx.now.timestamp():
        return []
    prices, news = ctx.data.ticker(ctx.ticker), ctx._series_bars(gdelt.DATASET, ctx.ticker)
    state: Nights | None = ctx.history.get(key)
    if state is None or state.bars is not prices:
        # The first batch can come in the night after a bar, up to a day after the bar's stamp.
        state = ctx.history[key] = Nights(prices, bisect.bisect_left(stamps, served[0] - DAY))
    if state.ends and _end(stamps, state.start + len(state.ends) - 1, today) != state.ends[-1]:
        # The ticker had no bar since, so its newest night runs on to today.
        state.ends.pop()
        state.counts.pop()
        del state.values[-1:]
    times = _extend_track(ctx.history, (*key, TIMES), news, _times)
    mentions = _extend_track(ctx.history, (*key, MENTIONS), news, _mentions)
    for i in range(state.start + len(state.ends), len(stamps)):
        day = trading_date(datetime.fromtimestamp(stamps[i], UTC))
        begin, end = datetime.combine(day, CLOSING, NEW_YORK).timestamp(), _end(stamps, i, today)
        _add(state, window_count(begin, end, served, times, mentions), end)
    return state.values


def read(ctx: Any, op: str, args: Mapping[str, Any] | None = None) -> list[float]:
    """One of :data:`INPUTS` on the ticker's bars with a close.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        op: The input.
        args: The input's fields. Only ``gap`` has fields: ``hours`` and ``hold``.

    Returns:
        The values, oldest first.
    """
    if op == "overnight_news":
        return on_bars(ctx)
    if op == gaps.NAME:
        return gaps.on_bars(ctx, args or {})
    if op == HOLD:
        return log_holds(ctx)
    return _extend_track(ctx.history, (ctx.ticker, op), ctx.data.ticker(ctx.ticker), log_ranges)


def _end(stamps: Sequence[float], i: int, today: datetime) -> float:
    """When bar ``i``'s night ends: at the open of the next bar's day, or of today.

    Args:
        stamps: The times of the ticker's bars.
        i: The bar's index.
        today: The open of the reading's day.

    Returns:
        The time, in seconds since 1970.
    """
    if i + 1 < len(stamps):
        return opening(datetime.fromtimestamp(stamps[i + 1], UTC)).timestamp()
    return today.timestamp()


def _times(bars: Sequence[Any]) -> list[float]:
    """Each bar's time.

    Args:
        bars: The bars.

    Returns:
        The times, in seconds since 1970.
    """
    return [datetime.fromisoformat(b.time).timestamp() for b in bars]


def _mentions(bars: Sequence[Any]) -> list[float]:
    """Each bar's mentions of the ticker.

    Args:
        bars: The ticker's ``gdelt`` bars.

    Returns:
        The mentions, 0 for a bar with none.
    """
    return [float(b.values.get(MENTIONS, 0.0)) for b in bars]
