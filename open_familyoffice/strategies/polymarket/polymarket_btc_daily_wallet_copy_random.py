"""The control of the wallet-copy family: follow 20 wallets chosen by a hash, not by skill (#3041).

It is :mod:`open_familyoffice.strategies.polymarket.polymarket_btc_daily_wallet_copy_top` with
one change. Of the wallets with at least ``min_markets`` settled markets, it follows the
``top`` that :func:`wallet_book.hashed_rank` chooses, which ignores their records. When the
skill ranking adds nothing, the two members do about as well.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import Book, follow, hashed_rank

__all__ = ["step"]


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour (:func:`wallet_book.follow`, with wallets chosen by a hash).

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window``, ``low``, ``high``, ``stake`` and the
            replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``.
    """
    return follow(at, open_, params, state, hashed_rank)
