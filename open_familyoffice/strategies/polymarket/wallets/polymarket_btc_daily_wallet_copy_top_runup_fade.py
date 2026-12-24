"""Fade a price run-up after the 20 most skilled wallets buy Polymarket's daily Bitcoin markets.

This revises :mod:`.polymarket_btc_daily_wallet_copy_top_discount`. The wallet ranking and the
leaders' side come from :func:`wallet_book.follow`, with the wallets ranked by skill. The parent
bought the leaders' side when it traded at least ``discount`` below what they paid. This rule
checks the opposite move. It finds when the leaders' side last traded at least ``premium`` above
their mean price in the last ``window`` hours. Then it buys the opposite side if that side's last
price is from ``low`` to ``high``. :mod:`open_familyoffice.betting.event_replay` fills each order as a
taker at the trades of the next hour, and holds it to its payout. It buys each market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import (
    HIGH,
    LOW,
    Book,
    follow,
    skill_rank,
)
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_wallet_copy_top_discount as discount,
)

__all__ = ["PREMIUM", "step"]

PREMIUM = 0.02  # how far above the wallets' mean price their side must last trade, in dollars


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour: buy the opposite side when the leaders' side rose enough.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window``, ``premium``, ``low``, ``high``, ``stake``
            and the replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``. A market has no order when no leader traded it in the window, when
        the leaders' side rose less than ``premium``, or when the opposite side is outside the
        price band.
    """
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    # follow() checks its band on the leaders' side. The band here is on the opposite side, so
    # follow() takes every price and the band is checked below.
    given = {**params, "low": 0.0}
    given["high"] = 1.0  # pragma: no mutate, equivalent: no price is above 1, so 2 is the same
    orders, book = follow(at, open_, given, state, skill_rank)
    since = at - timedelta(hours=float(params["window"]))
    premium = float(params.get("premium", PREMIUM))
    contracts = {c.market: c for c in open_}
    kept = []
    for order in orders:
        contract = contracts[order.market]
        paid = discount.paid_price(contract, order.side, book.ranked, since)
        last = contract.trades[-1].side_price(order.side)
        opposite = NO if order.side == YES else YES
        opp_price = contract.trades[-1].side_price(opposite)
        # Prices are decimals, so round away the float error of a rise of exactly the premium.
        if paid is not None and round(last - paid, 9) >= premium and low <= opp_price <= high:
            kept.append(Order(order.market, opposite, order.stake))
    return kept, book
