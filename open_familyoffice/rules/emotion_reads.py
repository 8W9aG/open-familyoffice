"""The ``emotion`` input on a ticker's bars, kept up to date as the feed grows (#1986).

A backtest reads a rule again at each bar, on a feed that only grows (:mod:`tracks`). To work
the days and jumps out again from every 15-minute ``gdelt`` bar at each bar is too slow over
years of news. So each ticker keeps its open days' sums, each emotion's scores of the public
days, and each emotion's jumps. A reading adds only the bars that came since the last one.
The result is the same as :func:`emotions.jumps` over :func:`emotions.daily`.
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.data.macro import emotions, gdelt
from open_familyoffice.store.store import KNOWN
from open_familyoffice.units import Source

DAY = timedelta(days=1)


@dataclass
class News:
    """One ticker's news, worked out up to the bars that a reading has seen."""

    bars: Any  # the feed's list of the ticker's gdelt bars, which grows in place
    seen: int = 0  # how many of them are added
    last: Any = None  # the last one added, to tell a grown list from a new one
    open: dict[datetime, dict[str, float]] = field(default_factory=dict)  # days not public yet
    scores: dict[str, list[float]] = field(default_factory=dict)  # each emotion's public days
    jumps: dict[str, list[tuple[float, float]]] = field(default_factory=dict)  # (known, value)
    full: dict[str, float] = field(default_factory=dict)  # when each emotion's window filled


def news(ctx: Any) -> News:
    """The ticker's news as the reading sees it, extended by the bars that came since.

    A day closes when it is public, at the start of the next UTC day. Then its scores join
    each emotion's list, and its jump, if it has one, joins that emotion's jumps.

    Args:
        ctx: The reading (``interpreter_context.Context``): its ticker, data, history and time.

    Returns:
        The ticker's news, kept in the reading's history.
    """
    bars = ctx.data.series.get(Source(gdelt.DATASET, ctx.ticker), [])
    key = ("emotion", ctx.ticker)  # pragma: no mutate, equivalent: any other key works too
    kept = ctx.history.get(key)
    grown = (kept is not None and bars is kept.bars and len(bars) >= kept.seen
             and (kept.seen == 0 or bars[kept.seen - 1] is kept.last))  # fmt: skip
    state = kept if grown else News(bars)
    ctx.history[key] = state
    for bar in bars[state.seen :]:
        emotions.add(state.open, bar)
    state.seen, state.last = len(bars), bars[-1] if bars else None
    now = ctx.cutoff(0)
    for day in sorted(d for d in state.open if (d + DAY).timestamp() <= now):
        found = emotions.scored(day, state.open.pop(day))
        if found is None:
            continue
        known = found.values[KNOWN]
        for name in emotions.EMOTIONS:
            if name not in found.values:
                continue  # pragma: no mutate, equivalent: a day has every score or none
            scores = state.scores.setdefault(name, [])
            if len(scores) >= emotions.WINDOW:
                value = emotions.jump(scores[-emotions.WINDOW :], found.values[name])
                if value is not None:
                    state.jumps.setdefault(name, []).append((known, value))
            scores.append(found.values[name])
            if len(scores) == emotions.WINDOW:  # from now on, a day can jump
                state.full[name] = known
    return state


def on_bars(ctx: Any, name: str) -> list[float]:
    """The jumps in one emotion in a ticker's news, on its bars with a close (#1986).

    At each bar, the value is the largest jump made public after the bar before and by this
    bar. It is 0 when no jump was. The newest bar reads at the time of the reading, as a
    ``series`` does. So a jump counts once, at the first bar that can see it. The bars before
    the ticker's window fills (:data:`emotions.WINDOW` days with a score) are left out. So the
    rule has no value there, and the run starts when it can act (``ready.first_ready``).

    Args:
        ctx: The reading (``interpreter_context.Context``).
        name: The emotion.

    Returns:
        One value per bar from the first bar that can see the full window, oldest first. None
        when no bar can.
    """
    state = news(ctx)
    if name not in state.full:
        return []
    stamps = ctx.priced_stamps()
    if not stamps:
        return []
    n = len(stamps)
    now = ctx.cutoff(0)
    # Locate the window-filled cutoff without copying the full price history.
    full = state.full[name]
    start = bisect.bisect_left(stamps, full)
    if start == n and full <= now:
        start = n - 1
    out = [0.0] * (n - start)
    for known, value in state.jumps.get(name, []):
        at = bisect.bisect_left(stamps, known)
        if at == n and known <= now:
            at = n - 1
        if start <= at < n:
            out[at - start] = max(out[at - start], value)
    return out
