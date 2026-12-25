"""Follow large-dollar wallets against the wallet-count crowd in Polymarket daily Bitcoin markets.

Each market asks if Bitcoin's price at noon New York time is above its price a day before.
Its first outcome, yes, is "Up". Each hour, for each open market closing within
``days_to_close`` days, the rule reads taker trades from the last ``window`` hours that
record a wallet. It sums each wallet's net dollars spent: positive for Up and negative for
Down. It acts when at least ``min_wallets`` directional wallets spent at least
``min_dollars`` in all. When at least ``dollar_share`` of those dollars are on the opposite
side of most wallets, it buys the dollar-majority side at ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker
within the hour and holds it to resolution. The replay buys each market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade

__all__ = ["signal", "step"]

DAYS_TO_CLOSE = 1  # trade only markets that close within this many days
WINDOW = 3  # the lookback window of taker trades, in hours
MIN_WALLETS = 10  # the smallest count of directional wallets needed to act
MIN_DOLLARS = 1000.0  # the smallest directional net dollar volume needed to act
DOLLAR_SHARE = 0.70  # the smallest share of directional dollars on the whale side
LOW, HIGH = 0.15, 0.85  # the band of the side's last price in which the rule buys
STAKE = 0.05  # the share of the bankroll for each market


def signal(
    trades: Sequence[Trade],
    since: datetime,
    min_wallets: int,
    min_dollars: float,
    dollar_share: float,
) -> str | None:
    """Return the whale side when dollar flow disagrees with wallet count.

    Args:
        trades: A contract's trades up to the decision, in time order.
        since: The start of the lookback window; only trades after it count.
        min_wallets: The smallest number of non-zero wallets required.
        min_dollars: The smallest sum of absolute wallet nets required.
        dollar_share: The smallest share of directional dollars on the whale side.

    Returns:
        ``YES`` or ``NO`` when dollars and wallet counts disagree, or ``None``.
    """
    # Net each wallet's spend so one trader splitting orders counts as one wallet.
    nets: dict[float, float] = {}
    for trade in trades:
        if trade.time <= since or trade.wallet is None:
            continue
        side = YES if trade.yes_taker else NO
        paid = trade.size * trade.side_price(side)
        nets[trade.wallet] = nets.get(trade.wallet, 0.0) + (paid if side == YES else -paid)
    # Count directional wallets and their dollars; wallets that net to zero are neutral.
    yes_wallets = no_wallets = 0
    yes_dollars = no_dollars = 0.0
    for net in nets.values():
        if net > 0:
            yes_wallets += 1
            yes_dollars += net
        elif net < 0:
            no_wallets += 1
            no_dollars += -net
    total_dollars = yes_dollars + no_dollars
    if yes_wallets + no_wallets < min_wallets or total_dollars < min_dollars:
        return None
    # Follow the concentrated dollar majority only when most wallets take the opposite side.
    if yes_dollars / total_dollars >= dollar_share and no_wallets > yes_wallets:
        return YES
    if no_dollars / total_dollars >= dollar_share and yes_wallets > no_wallets:
        return NO
    return None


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
        params: ``days_to_close``, ``window``, ``min_wallets``, ``min_dollars``,
            ``dollar_share``, ``low``, ``high`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    since = at - timedelta(hours=float(params.get("window", WINDOW)))
    min_wallets = int(params.get("min_wallets", MIN_WALLETS))
    min_dollars = float(params.get("min_dollars", MIN_DOLLARS))
    dollar_share = float(params.get("dollar_share", DOLLAR_SHARE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or c.closes - at > horizon:
            continue
        chosen = signal(c.trades, since, min_wallets, min_dollars, dollar_share)
        if chosen is None:
            continue
        price = round(c.trades[-1].side_price(chosen), 2)
        if low <= price <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
