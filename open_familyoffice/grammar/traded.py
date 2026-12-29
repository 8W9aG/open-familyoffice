"""A ticker's close as it traded on each day, for a rule with a floor in dollars (#4813).

A price series divides each close by the splits after it. So a stock that traded at USD 2 before
a reverse split of 1 for 100 has a stored close of USD 200. A floor on that close would let the
stock in, and the reason is a split that nobody knew of then. The operator ``traded`` undoes
the splits after each bar, so it reads the close that a trader saw.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

import numpy as np

from open_familyoffice.storage.split_basis import Splits

if TYPE_CHECKING:
    from open_familyoffice.rules.interpreter_context import Context


def undone(closes: Sequence[float], stamps: Sequence[float], splits: Splits) -> list[float]:
    """Closes with each later split undone.

    Args:
        closes: The closes, oldest first, each divided by every later split of ``splits``.
        stamps: The time of each close, in seconds since 1970.
        splits: The splits that the closes carry, each with its ex-date.

    Returns:
        The closes as they traded. The close of a split's ex-date traded after the split.

    Examples:
        >>> from datetime import UTC, datetime
        >>> undone([200.0, 210.0], [0.0, 86_400.0], [(datetime(1970, 1, 2, tzinfo=UTC), 0.01)])
        [2.0, 210.0]
    """
    out, days = np.array(closes, dtype=float), np.asarray(stamps)
    for ex, ratio in splits:
        out[days < ex.timestamp()] *= ratio
    traded: list[float] = out.tolist()
    return traded


def on_bars(ctx: Context) -> list[float]:
    """The ticker's close as it traded, at each of its bars with a close.

    Args:
        ctx: The reading.

    Returns:
        The closes, oldest first. They are the stored closes when the data gives no splits.
    """
    closes, data = ctx.values("price", {}), ctx.data  # pragma: no mutate, equivalent
    if data.splits is None:
        return closes
    source = data.registry.tickers[ctx.ticker].price_in(data.series)
    return undone(closes, ctx.priced_stamps(), data.splits(source))
