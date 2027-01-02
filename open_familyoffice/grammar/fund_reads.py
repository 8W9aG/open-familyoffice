"""The ``nav`` input: a closed-end fund's own net asset value, on its bars (#4585).

A closed-end fund has a fixed number of shares, so its price can differ from its net asset
value. Exchanges list that value under a symbol of its own: ``X``, the fund's ticker, ``X``.
Yahoo keeps it as a daily series with the same dates and the same delay as the price. So each
bar takes the value of its own day. The feed shows only what was known at the reading, and it
shows a day's price and value together.

A bar with no value of its own day takes the last one before it. A value outside :data:`WIDEST`
also does if it jumped by more than :data:`WIDEST` from the last true value (#5105). That catches
a false spike while keeping a persistent premium or discount.

The store divides some prices before an ex-rights day (:mod:`store.rights_values`, #5012). The net
asset value doesn't fall on that day, so the gap reads the price as it traded.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice.rules.tracks import _extend_track
from open_familyoffice.store import rights_values

if TYPE_CHECKING:  # the context imports this module when it reads, so its type is for checks
    from open_familyoffice.rules.interpreter_context import Context

DATASET = "yahoo-finance"
CLOSE = "Close"
FIELDS = ("value", "gap")  # the value itself, or the log of the price over it
WIDEST = 0.5  # the widest log gap or single-bar value jump that counts (#4585, #5105)
DAY = 86_400  # seconds


def symbol(ticker: str) -> str:
    """The symbol of a fund's net asset value.

    Args:
        ticker: The fund's ticker.

    Returns:
        The symbol.

    Examples:
        >>> symbol("PDI")
        'XPDIX'
    """
    return f"X{ticker}X"


def matched(
    stamps: Sequence[float], closes: Sequence[float], days: Sequence[float], navs: Sequence[float]
) -> tuple[Any, Any]:
    """Each bar's close and net asset value, from the first bar that has a true value.

    Args:
        stamps: The times of the fund's bars, in seconds since 1970, oldest first.
        closes: The close of each bar.
        days: The times of the values, oldest first.
        navs: The values.

    Returns:
        The closes and the values, as arrays of one length that end at the last bar.
    """
    empty = np.array([])
    if not len(stamps) or not len(days):
        return empty, empty
    price, value = np.asarray(closes), np.asarray(navs)
    midnights = np.asarray(days) // DAY * DAY
    at = np.searchsorted(midnights, np.asarray(stamps), side="right") - 1
    near = np.where(at >= 0, value[at], math.nan)
    with np.errstate(divide="ignore", invalid="ignore"):  # a false value can be 0 or missing
        in_band = np.abs(np.log(price / near)) <= WIDEST
    if not in_band.any():
        return empty, empty
    start = int(np.argmax(in_band))  # the first true value
    # A positive value outside WIDEST still counts if it stayed within WIDEST of the last true
    # value (#5105).
    out = near[start:]
    for i in np.flatnonzero(~in_band[start:]):
        v, prev = float(out[i]), float(out[i - 1])
        if not (v > 0 and abs(math.log(v / prev)) <= WIDEST):
            out[i] = prev
    return price[start:], out


def on_bars(ctx: Context, field: str) -> list[float]:
    """The ticker's net asset value, or its gap, at each of its bars with a close.

    Args:
        ctx: The reading.
        field: One of :data:`FIELDS`.

    Returns:
        The values, oldest first. The last one is at the ticker's newest bar. The bars before
        the first true value are left out.
    """
    key = ("nav", ctx.ticker, field)  # pragma: no mutate, equivalent: any key of its own works
    found = ctx.cache.get(key)  # pragma: no mutate, equivalent: a miss works it out again
    if found is not None:
        return found
    own = symbol(ctx.ticker)
    navs = ctx.values("series", {"dataset": DATASET, "symbol": own, "field": CLOSE})
    days = _extend_track(
        ctx.history,
        (DATASET, own, "nav days"),  # pragma: no mutate, equivalent: any key of its own works
        ctx._series_bars(DATASET, own),
        lambda bs: [datetime.fromisoformat(b.time).timestamp() for b in bs if CLOSE in b.values],
    )
    closes = ctx.values("price", {})  # pragma: no mutate, equivalent: price has no fields
    stamps = ctx.priced_stamps()
    traded = rights_values.as_traded(ctx.ticker, stamps, closes)
    price, value = matched(stamps, traded, days, navs)
    out: list[float] = (np.log(price / value) if field == "gap" else value).tolist()
    ctx.cache[key] = out  # pragma: no mutate, equivalent: a miss works it out again
    return out
