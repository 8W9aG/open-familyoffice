"""Fade a jump of a Polymarket daily Bitcoin market's price in hours when Bitcoin is quiet.

Each market of the series asks whether Bitcoin's price at noon New York time is above its price
at noon the day before. Its first outcome, yes, is "Up". The rule acts each hour, from
``lookback`` hours after the first noon to 1 hour before the second. It reads Coinbase's hourly
closes of Bitcoin, as known then (``params["signals"]``, from the spec's ``datasets``).
:func:`open_familyoffice.strategies.polymarket.polymarket_btc_daily_quiet_flow_fade.quiet`
tells whether Bitcoin's move over the last ``lookback`` hours is small, with ``days`` and
``quiet``. When it is, :func:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_jump_fade.jump`
finds the side whose price fell by ``move`` or more, with ``fresh`` and ``base`` in hours. The
rule buys that side when its price is from ``low`` to ``high``. Each order spends ``stake`` of
the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker within the hour and
holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_hourly_jump_fade import jump
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import (
    HOUR,
    SIGNAL,
    window,
)
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_quiet_flow_fade import quiet

__all__ = ["SIGNAL", "step"]

DAYS = 7  # the days of hourly returns in the volatility
LOOKBACK = 3  # the hours of Bitcoin's move that the rule reads
QUIET = 0.5  # the largest move, in the volatility of the lookback's hours, that is quiet
FRESH = 1  # the oldest last trade, in hours, that is read as the price now
BASE = 3  # the oldest trade, in hours, that is read as the price before
MOVE = 0.10  # the smallest move of the Up price, in dollars, that is faded
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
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
        params: ``days``, ``lookback``, ``quiet``, ``fresh``, ``base``, ``move``, ``low``,
            ``high`` and ``stake``, with Bitcoin's hourly bars in ``params["signals"]``, by
            :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when Bitcoin moved, or when its move is unknown.
    """
    hours = int(params.get("lookback", LOOKBACK))
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    days, limit = int(params.get("days", DAYS)), float(params.get("quiet", QUIET))
    # A jump while Bitcoin moved may be news, so the rule fades only jumps in quiet hours.
    if not quiet(bars, at, hours, days, limit):
        return [], state
    fresh = timedelta(hours=float(params.get("fresh", FRESH)))
    base = timedelta(hours=float(params.get("base", BASE)))
    move = float(params.get("move", MOVE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        # The quiet hours must be in the market's life, and the market must not be in its last hour.
        noons = window(c.closes)
        if noons is None or not noons[0] + hours * HOUR <= at <= noons[1] - HOUR:
            continue
        chosen = jump(c, at, fresh, base, move)
        if chosen is None:
            continue
        price = round(c.trades[-1].side_price(chosen), 2)
        if low <= price <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
