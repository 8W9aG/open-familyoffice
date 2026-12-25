"""Fade a week of one-sided taker buying in Kalshi's Fed, CPI and payrolls markets.

Bürgi, Deng and Whelan (2025) find that takers on Kalshi lose much more than makers. So the side
that takers crowd into should be too dear. Each day, the rule reads each open market that closes
within ``days_to_close`` days. Over its trades of the last ``lookback`` days, it adds the
contracts that takers bought on each side: Y on yes and N on no. With at least ``min_volume``
contracts, the imbalance is (Y − N) / (Y + N). An imbalance of ``imbalance`` or more buys no, and
one of −``imbalance`` or less buys yes. The rule trades only when the last traded yes price is
from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The replay
buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade

DAYS_TO_CLOSE = 30  # buy only in a market's last month
LOOKBACK = 7  # the days of trades whose taker flow is read
MIN_VOLUME = 500.0  # the fewest contracts traded in the lookback for a signal
IMBALANCE = 0.7  # the smallest imbalance that is faded: 85% of the contracts on one side
LOW, HIGH = 0.15, 0.85  # the band of the last yes price in which the rule trades
STAKE = 0.02  # the share of the bankroll for each market


def imbalance(trades: Sequence[Trade]) -> tuple[float, float]:
    """The takers' imbalance between yes and no, and the contracts it is read from.

    Args:
        trades: The trades to read.

    Returns:
        ``((Y − N) / (Y + N), Y + N)``, where Y is the contracts that takers bought on yes and N
        those on no. The imbalance is 0 when no contract traded.
    """
    yes = sum(t.size for t in trades if t.yes_taker)
    total = sum(t.size for t in trades)
    if total <= 0:
        return 0.0, 0.0
    return (2.0 * yes - total) / total, total


def side(flow: float, volume: float, price: float, params: Mapping[str, Any]) -> str | None:
    """The side against the takers' flow, or None when there is no signal.

    Args:
        flow: The takers' imbalance, from −1 (all no) to +1 (all yes).
        volume: The contracts that the imbalance is read from.
        price: The last traded yes price.
        params: ``min_volume``, ``imbalance``, ``low`` and ``high``.

    Returns:
        :data:`NO` after yes buying, :data:`YES` after no buying, or None when the volume is too
        small, the imbalance too weak or the price outside the band.
    """
    if volume < float(params.get("min_volume", MIN_VOLUME)):
        return None
    if not float(params.get("low", LOW)) <= price <= float(params.get("high", HIGH)):
        return None
    edge = float(params.get("imbalance", IMBALANCE))
    if flow >= edge:
        return NO
    if flow <= -edge:
        return YES
    return None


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
        params: ``days_to_close``, ``lookback``, ``min_volume``, ``imbalance``, ``low``,
            ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    since = at - timedelta(days=float(params.get("lookback", LOOKBACK)))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > window:
            continue
        flow, volume = imbalance([t for t in c.trades if t.time > since])
        chosen = side(flow, volume, c.trades[-1].price, params)
        if chosen is not None:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
