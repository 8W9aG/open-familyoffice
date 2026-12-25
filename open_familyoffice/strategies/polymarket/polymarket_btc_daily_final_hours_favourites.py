"""Buy the favourite of Polymarket's daily Bitcoin up-or-down market in its last hours.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". The rule acts each hour, from ``hours`` hours
before the second noon to 1 hour before it. It reads the last traded Up price, which must be at
most ``fresh`` hours old. Then :func:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites.side`
chooses the favourite side in the band from ``low`` to ``high``. Each order spends ``stake`` of
the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and
holds it to its payout. The replay buys a market at most once, so the rule buys at the first
hour at which a side is in the band.

It is the rule of :mod:`open_familyoffice.strategies.polymarket.polymarket_btc_daily_favourites`
at another time, near the close. Page and Clemen (2013) expect a small bias there.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import side
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import HOUR, window

__all__ = ["step"]

HOURS = 3  # the first decision, in hours before the second noon
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
LOW, HIGH = 0.70, 0.95  # the band of a favourite's price, from the family's first member
STAKE = 0.05  # the share of the bankroll for each market


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``hours``, ``fresh``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has none outside its last ``hours`` hours, with no trade
        in the last ``fresh`` hours, or with no side in the band.
    """
    hours = int(params.get("hours", HOURS))
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        noons = window(c.closes)
        if noons is None or not noons[1] - hours * HOUR <= at <= noons[1] - HOUR:
            continue
        if not c.trades or at - c.trades[-1].time > fresh:
            continue
        chosen = side(c.trades[-1].price, low, high)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
