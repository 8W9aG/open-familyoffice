"""Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets only below their price.

This revises :mod:`polymarket_btc_daily_wallet_copy_top_maker`. The wallets and the side are the
same: :func:`wallet_book.follow`, with the wallets ranked by skill. The earlier copies bought at
any price from ``low`` to ``high``. This rule also reads the mean price that those wallets paid
for the side in the last ``window`` hours. It buys only when the side's last price is at least
``discount`` below that mean. So it doesn't buy a side that has risen since the wallets bought
it. :mod:`open_familyoffice.betting.event_replay` fills each order as a taker at the trades of the next
hour, and holds it to its payout. It buys each market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import YES, Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import Book, follow, skill_rank

__all__ = ["paid_price", "step"]

DISCOUNT = 0.02  # how far below the wallets' mean price the side must last trade, in dollars


def paid_price(
    contract: Contract, side: str, wallets: frozenset[float], since: datetime
) -> float | None:
    """The mean price that some wallets paid for a side, weighted by the contracts bought.

    Args:
        contract: The contract, with its trades up to the decision.
        side: The side: ``YES`` or ``NO``.
        wallets: The wallets to read.
        since: The start of the window. Only trades after it count.

    Returns:
        Their dollars over their contracts, or None when they bought none of the side.
    """
    bought = [
        t
        for t in contract.trades
        if t.time > since and t.wallet in wallets and t.yes_taker == (side == YES)
    ]
    size = sum(t.size for t in bought)
    return sum(t.size * t.side_price(side) for t in bought) / size if size else None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour: the copy-top orders whose side now costs less than it did.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window``, ``discount``, ``low``, ``high``,
            ``stake`` and the replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``.
    """
    orders, book = follow(at, open_, params, state, skill_rank)
    since = at - timedelta(hours=float(params["window"]))
    discount = float(params.get("discount", DISCOUNT))
    contracts = {c.market: c for c in open_}
    kept = []
    for order in orders:
        contract = contracts[order.market]
        paid = paid_price(contract, order.side, book.ranked, since)
        last = contract.trades[-1].side_price(order.side)
        # Prices are decimals, so round away the float error of a fall of exactly the discount.
        if paid is not None and round(paid - last, 9) >= discount:
            kept.append(order)
    return kept, book
