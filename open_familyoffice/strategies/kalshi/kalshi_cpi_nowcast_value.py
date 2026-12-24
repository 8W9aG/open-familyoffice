"""Buy the side of Kalshi's CPI markets that the Cleveland Fed's nowcast says is too cheap.

Each Kalshi CPI market asks whether one month's published CPI change is above a threshold. The
id gives the month and the threshold. Each day, the rule reads the newest Cleveland Fed nowcast
of the market's month. It reads only a nowcast that was known then (``params["signals"]``, from
the spec's ``datasets``). With the nowcast's usual ``error``, the nowcast gives a chance of yes
(:func:`open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_gap.chance`). The rule reads each
market that closes within ``days_to_close`` days. It buys the side whose chance is ``gap`` or
more above its last traded price. That price must be from ``low`` to ``high``, and at most
``fresh`` days old. Unlike ``kalshi_cpi_nowcast_gap``, it needs no move of the price first.
Each order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker and holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_gap import ERROR, chance
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_momentum import NOWCAST, nowcast
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, threshold

DAYS_TO_CLOSE = 30  # trade only markets that close within this many days
FRESH = 1  # the oldest last trade, in days, that is read as the price now
GAP = 0.10  # the least chance less price, in dollars, at which a side is bought
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``fresh``, ``error``, ``gap``, ``low``, ``high`` and
            ``stake``, with the nowcast's bars known at ``at`` in ``params["signals"]``, by
            :data:`NOWCAST`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has none when its month, threshold or nowcast is
        unknown, or when neither side is cheap enough.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    error, gap = float(params.get("error", ERROR)), float(params.get("gap", GAP))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    bars = params.get(SIGNALS, {}).get(NOWCAST, [])
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window or at - c.trades[-1].time > fresh:
            continue
        month, level = reference_month(c.market), threshold(c.market)
        if month is None or level is None:
            continue
        forecast = nowcast(bars, month, at)
        if forecast is None:
            continue
        yes = chance(forecast, level, error)
        # The two gaps can't both be positive, so at most one side is bought.
        for side, fair in ((YES, yes), (NO, 1.0 - yes)):
            price = c.trades[-1].side_price(side)
            if round(fair - price, DIGITS) >= gap and low <= price <= high:
                orders.append(Order(c.market, side, stake))
    return orders, state
