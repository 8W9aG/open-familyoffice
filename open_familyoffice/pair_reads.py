"""Another ticker's close, read on the reading ticker's bars: the ``ticker`` input (#1188).

``ratio(price, ticker(SLV))`` in a rule on GLD and SLV is the gold/silver ratio. At each bar of
the reading ticker, the value is the other ticker's last close at or before that bar's time.
The reading ticker's own ``price`` follows the same rule. The feed shows each ticker's
bars only up to ``now``, so no later close can be read.

The named ticker must be in the strategy's ``tickers`` or ``reads`` (``spec.check``, #1411),
so the harness and the tick already pull its bars.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:  # the context imports this module, so its type comes in only for checks
    from open_familyoffice.interpreter_context import Context

CLOSE = "Close"  # the field that a ticker's close is in, as ``price`` reads it
PREFIX = "ticker"  # pragma: no mutate, equivalent: any prefix that no other cache key starts with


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
    bars = [b for b in ctx.data.ticker(other) if CLOSE in b.values]
    stamps = [datetime.fromisoformat(b.time).timestamp() for b in bars]
    at = np.searchsorted(stamps, ctx.priced_stamps(), side="right") - 1
    out = [float(bars[i].values[CLOSE]) for i in at[int(np.searchsorted(at, 0)) :]]
    ctx.cache[key] = out
    return out, len(out)
