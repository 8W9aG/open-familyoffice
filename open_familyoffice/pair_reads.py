"""Another ticker's close, read on the reading ticker's bars: the ``ticker`` input (#1188).

``ratio(price, ticker(SLV))`` in a rule on GLD and SLV is the gold/silver ratio. At each bar of
the reading ticker, the value is the other ticker's last close at or before that bar's time.
The reading ticker's own ``price`` follows the same rule. The feed shows each ticker's
bars only up to ``now``, so no later close can be read.

The named ticker must be in the strategy's ``tickers`` or ``reads`` (``spec.check``, #1411),
so the harness and the tick already pull its bars.

Within a backtest, the incremental feed appends bars in place (:func:`feed.incremental`, #839).
So each other ticker's stamps and closes extend from new bars instead of parsing again (#1722).
Each pair's aligned closes extend the same way.
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any, cast

from open_familyoffice.tracks import _extend_track

if TYPE_CHECKING:  # the context imports this module, so its type comes in only for checks
    from open_familyoffice.interpreter_context import Context

CLOSE = "Close"  # the field that a ticker's close is in, as ``price`` reads it
PREFIX = "ticker"  # pragma: no mutate, equivalent: any prefix that no other cache key starts with
_STAMPS = "stamps"  # pragma: no mutate, equivalent: any distinct key tag works
_CLOSES = "closes"  # pragma: no mutate, equivalent: any distinct key tag works
_ALIGNED = "aligned"  # pragma: no mutate, equivalent: any distinct key tag works


@dataclass
class _Aligned:
    """Incrementally aligned closes of one ``other`` ticker on a reading ticker's bars (#1722)."""

    a_stamps: list[float]  # reading ticker's priced timestamps, grown in place by _extend_track
    b_stamps: list[float]  # other ticker's priced timestamps, grown in place by _extend_track
    b_closes: list[float]  # other ticker's closes, grown in place by _extend_track
    seen_a: int = 0  # reading bars already aligned
    seen_b: int = 0  # other bars present when seen_a bars were aligned
    skip: int = 0  # leading reading bars before b_stamps[0]
    values: list[float] = field(default_factory=list)  # aligned closes for a_stamps[skip:seen_a]


def _other_series(ctx: Context, other: str) -> tuple[list[float], list[float]]:
    """``other``'s priced timestamps and closes, extended incrementally across reads (#1722).

    Args:
        ctx: The reading.
        other: The ticker whose closes are read.

    Returns:
        ``(stamps, closes)`` of ``other``'s bars that carry :data:`CLOSE`, oldest first.
    """
    bars = ctx.data.ticker(other)
    stamps = _extend_track(
        ctx.history,
        (PREFIX, other, _STAMPS),
        bars,
        lambda bs: [datetime.fromisoformat(b.time).timestamp() for b in bs if CLOSE in b.values],
    )
    closes = _extend_track(
        ctx.history,
        (PREFIX, other, _CLOSES),
        bars,
        lambda bs: [float(b.values[CLOSE]) for b in bs if CLOSE in b.values],
    )
    return stamps, closes


def _advance(state: _Aligned) -> list[float]:
    """Extend ``state.values`` to cover every reading bar in ``state.a_stamps`` (#1722).

    Args:
        state: The pair's alignment state.

    Returns:
        The aligned closes for ``state.a_stamps[state.skip:]``, oldest first.
    """
    a, b, closes = state.a_stamps, state.b_stamps, state.b_closes
    na, nb = len(a), len(b)
    if not nb:
        state.seen_a = state.skip = na
        return state.values
    start = state.seen_a
    # Rewind only the affected tail if a newly arrived bar of other lands at or before a[start-1].
    if nb > state.seen_b and start > 0 and b[state.seen_b] <= a[start - 1]:
        start = bisect.bisect_left(a, b[state.seen_b])
        if state.seen_b == 0:
            state.skip = start
        else:
            del state.values[start - state.skip :]
    for t in a[start:]:
        idx = bisect.bisect_right(b, t) - 1
        if idx < 0:
            state.skip += 1
        else:
            state.values.append(closes[idx])
    state.seen_a, state.seen_b = na, nb
    return state.values


def aligned(ctx: Context, other: str) -> tuple[list[float], int]:
    """``other``'s close at each of the reading ticker's bars, from its first close on.

    Args:
        ctx: The reading.
        other: The ticker whose close is read.

    Returns:
        The closes, oldest first, and how many there are. A bar of the reading ticker before
        ``other``'s first close has none, so the list starts at the first bar that has one. It
        ends at the reading ticker's last bar, so an offset counts bars as ``price``'s does.
    """
    key = (PREFIX, ctx.ticker, other)
    found = ctx.cache.get(key)  # pragma: no mutate, equivalent: a miss aligns again
    if found is not None:
        return found, len(found)
    a_stamps = ctx.priced_stamps()
    b_stamps, b_closes = _other_series(ctx, other)
    history = cast(dict[tuple[str, ...], Any], ctx.history)  # pragma: no mutate, equivalent: no-op
    state_key = (PREFIX, _ALIGNED, ctx.ticker, other)
    kept: _Aligned | None = history.get(state_key)
    if kept is not None and kept.a_stamps is a_stamps and kept.b_stamps is b_stamps:
        state = kept
    else:
        state = _Aligned(a_stamps, b_stamps, b_closes)
        history[state_key] = state
    out = _advance(state)
    ctx.cache[key] = out  # pragma: no mutate, equivalent: a miss aligns again
    return out, len(out)
