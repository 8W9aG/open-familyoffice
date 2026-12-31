"""Buy a side of Polymarket's daily Bitcoin market when three top wallets agree (#5141).

This revises :mod:`polymarket_btc_daily_wallet_copy_consensus`. Each market asks whether
Bitcoin's price at noon New York time is above its price at noon the day before. Each hour,
:mod:`open_familyoffice.strategies.polymarket.wallet_book` ranks wallets by the t-statistic of
return per dollar over at least ``min_markets`` settled markets. It keeps the ``top`` wallets
with the highest t-statistic above 0. The rule reads each open market's trades of the last
``window`` hours. At least ``agree`` of those wallets must have bought one side on net, and
none the other side. That side must have last traded from ``low`` to ``high``. Then the rule
buys it with ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills
each order as a taker at the next hour's trades, and holds it to its payout. It buys each
market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import Book, follow, skill_rank

__all__ = ["AGREE", "WINDOW", "step"]

AGREE = 3  # fewest top-ranked wallets that must buy one side on net
WINDOW = 24.0  # hours of recent trades read before each decision


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour (:func:`wallet_book.follow`, with top-ranked consensus).

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``agree``, ``window``, ``low``, ``high``,
            ``stake`` and the replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``.
    """
    merged = {"agree": AGREE, "window": WINDOW, **params}
    return follow(at, open_, merged, state, skill_rank)
