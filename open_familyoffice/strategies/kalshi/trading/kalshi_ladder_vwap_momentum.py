"""Follow a week's volume-weighted move in a Kalshi market when its ladder moved the same way.

This revises :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_weekly_vwap_momentum`, which could not
tell a move on news from one-sided order flow. News about the number that settles a ladder
moves every threshold the same way. Order flow in one threshold moves only that threshold.
Each day, the rule reads each open market that closes within ``days_to_close`` days and whose
id ends in a threshold. It takes the volume-weighted mean yes price of the last ``lookback``
days. It also takes that price for the ``lookback`` days before them. Each span must trade at
least ``min_contracts`` contracts. A rise of ``move`` or more to at most ``cap`` buys yes. A fall of
``move`` or more to at least 1 − ``cap`` buys no. The rule reads the other markets of the
same ladder that have both prices. It buys only when their mean change has the sign of the
move. Each
order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker and holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import YES, Contract, Order
from open_familyoffice.strategies.kalshi.trading.kalshi_daily_vwap_reversal import (
    MIN_CONTRACTS,
    vwap,
)
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import _THRESHOLD, DIGITS
from open_familyoffice.strategies.kalshi.trading.kalshi_momentum import (
    CAP,
    DAYS_TO_CLOSE,
    LOOKBACK,
    MOVE,
    STAKE,
    side,
)


def ladder(market: str) -> str | None:
    """The id of the ladder that a market is a threshold of.

    Args:
        market: The market id, such as ``KXFED-25DEC-T4.25``.

    Returns:
        The id with its threshold taken off, such as ``KXFED-25DEC``, or None when the id ends
        in no threshold.
    """
    found = _THRESHOLD.search(market)
    return None if found is None else market[: found.start()]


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
        params: ``days_to_close``, ``lookback``, ``min_contracts``, ``move``, ``cap`` and
            ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    least = float(params.get("min_contracts", MIN_CONTRACTS))
    move, cap = float(params.get("move", MOVE)), float(params.get("cap", CAP))
    stake = float(params.get("stake", STAKE))
    # Each ladder's markets with both prices: (market, now, before).
    ladders: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for c in open_:
        name = ladder(c.market)
        if name is None:
            continue
        now = vwap(c.trades, at - lookback, at, least)
        before = vwap(c.trades, at - 2 * lookback, at - lookback, least)
        if now is not None and before is not None:
            ladders[name].append((c.market, now, before))
    closes = {c.market: c.closes for c in open_}
    orders = []
    for rungs in ladders.values():
        for market, now, before in rungs:
            if closes[market] - at > window:
                continue
            chosen = side(now, before, move, cap)
            others = [n - b for m, n, b in rungs if m != market]
            if chosen is None or not others:
                continue
            # The sum has the sign of the mean. It is rounded, so +0.10 and −0.10 sum to 0.
            total = round(sum(others), DIGITS)
            if (total > 0) if chosen == YES else (total < 0):
                orders.append(Order(market, chosen, stake))
    return orders, state
