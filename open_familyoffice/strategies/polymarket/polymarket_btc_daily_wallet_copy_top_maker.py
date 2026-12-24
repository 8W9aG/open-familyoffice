"""Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets with a maker's bid.

This revises :mod:`polymarket_btc_daily_wallet_copy_top`. That rule bought as a taker in the
hour after its decision, so it paid for that hour's move (``papers/polymarket-wallet-copy/``). The
wallets and the side are the same: :func:`wallet_book.follow`, with the wallets ranked by
skill. Here each order rests on the book as a maker, with a bid at the side's last price at
the decision. :mod:`open_familyoffice.betting.event_replay` fills it at the bid, at the trades of the
next hour that went below the bid. So the rule never pays more than the price at the decision.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import Book, follow, skill_rank

__all__ = ["step"]


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour: the copy-top orders, each as a bid at the side's last price.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window``, ``low``, ``high``, ``stake`` and the
            replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``. Each order has a ``limit``: the last trade's price of its side.
    """
    orders, book = follow(at, open_, params, state, skill_rank)
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    bids = [replace(o, limit=last[o.market].side_price(o.side)) for o in orders]
    return bids, book
