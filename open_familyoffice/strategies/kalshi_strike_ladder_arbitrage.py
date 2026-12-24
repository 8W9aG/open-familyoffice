"""Buy both sides of a crossed pair of strikes in a Kalshi CPI, payrolls or Fed event.

Kalshi lists each event as a ladder of "above" markets, such as ``KXCPI-25JAN-T0.3`` for "CPI
rises more than 0.3%". A higher strike can't pay unless each lower strike pays too. So the yes
price of a higher strike must be at most the yes price of a lower strike. When the last traded
prices cross by ``gap`` or more, the rule buys yes on the lower strike and no on the higher
strike. That pair pays at least 1 in each outcome, and costs less than 1.

Each day, the rule reads each open market that closes within ``days_to_close`` days and whose
last trade is at most ``fresh`` days old. It groups the markets by event and, in each event,
takes the crossed pair with the largest gap. Each leg spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills each leg as a taker and holds it to its payout. The
replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order

DAYS_TO_CLOSE = 30  # buy only in a market's last month
FRESH = 1  # the oldest last trade, in days, that is read as the price now
GAP = 0.05  # the smallest crossing, in dollars, that is bought
STAKE = 0.02  # the share of the bankroll for each leg
STRIKE = "-T"  # what comes before the strike in a market's id


def strike(market: str) -> tuple[str, float] | None:
    """The event and the strike of a market's id.

    Args:
        market: The market's id, such as ``KXCPI-25JAN-T0.3`` or ``KXPAYROLLS-24DEC-T-100000``.

    Returns:
        ``(event, strike)``, or None when the id has no numeric strike.
    """
    event, sep, level = market.rpartition(STRIKE)
    if not sep:
        return None
    try:
        return event, float(level)
    except ValueError:
        return None


def crossed(prices: Mapping[float, tuple[str, float]], gap: float) -> tuple[str, str] | None:
    """The pair of one event's strikes that crosses most, if it crosses by ``gap`` or more.

    Args:
        prices: Each strike's market id and last traded yes price.
        gap: The smallest crossing that is bought.

    Returns:
        ``(lower market, higher market)``, or None when no pair crosses by ``gap``.
    """
    best: tuple[float, str, str] | None = None
    levels = sorted(prices)
    for i, low in enumerate(levels):
        for high in levels[i + 1 :]:
            # Prices are in cents, so the crossing is rounded to the cent.
            cross = round(prices[high][1] - prices[low][1], 2)
            if cross >= gap and (best is None or cross > best[0]):
                best = (cross, prices[low][0], prices[high][0])
    return None if best is None else (best[1], best[2])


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
        params: ``days_to_close``, ``fresh``, ``gap`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    gap, stake = float(params.get("gap", GAP)), float(params.get("stake", STAKE))
    events: dict[str, dict[float, tuple[str, float]]] = defaultdict(dict)
    for c in open_:
        parsed = strike(c.market)
        if parsed is None or not c.trades or c.closes - at > window:
            continue
        if at - c.trades[-1].time > fresh:
            continue
        events[parsed[0]][parsed[1]] = (c.market, c.trades[-1].price)
    orders = []
    for event in sorted(events):
        pair = crossed(events[event], gap)
        if pair is not None:
            orders += [Order(pair[0], YES, stake), Order(pair[1], NO, stake)]
    return orders, state
