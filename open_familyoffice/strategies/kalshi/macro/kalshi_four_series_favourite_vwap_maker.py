"""Bid as a maker for a favourite in four Kalshi macro series after a quiet day's 10c fall.

This revises :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_quiet_favourite_vwap_maker`
(draw-1230220625), in the ``kalshi-daily-reversal`` family. The spec adds Kalshi's GDP markets
to the Fed, CPI and payrolls markets. The rule and its parameters are the same, with one more
condition. It also skips each decision when a GDP release fell in the two spans whose prices it
compares. That release settles the added series, as the earlier rule's releases settle the
first three.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_quiet_favourite_vwap_maker as parent
from open_familyoffice.strategies.kalshi.trading.kalshi_daily_vwap_reversal import LOOKBACK
from open_familyoffice.units import Source

GDP_RELEASE = Source("macro-calendar", "release.53")  # as the spec's datasets names it


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The resting maker bids for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: The parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_quiet_favourite_vwap_maker.step`,
            with the GDP releases' bars in ``params["signals"]``, by :data:`GDP_RELEASE`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``, with no order when a GDP release fell in the two spans.
    """
    start = at - 2 * timedelta(days=float(params.get("lookback", LOOKBACK)))
    releases = params.get(SIGNALS, {}).get(GDP_RELEASE, ())
    if any(start < datetime.fromisoformat(bar.time) <= at for bar in releases):
        return [], state
    return parent.step(at, open_, params, state)
