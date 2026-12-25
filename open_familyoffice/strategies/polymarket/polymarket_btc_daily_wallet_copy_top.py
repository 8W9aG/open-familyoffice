"""Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets (#3041).

Each market asks if Bitcoin's price at noon New York time is above its price a day before.
Each hour, :mod:`open_familyoffice.strategies.polymarket.wallet_book` ranks each wallet by its
record in the markets that settled by then. The record is the t-statistic of its return per
dollar, over at least ``min_markets`` markets. The rule follows the ``top`` wallets with the
highest. They may have bought one side of an open market on net in the last ``window`` hours.
If that side last traded from ``low`` to ``high``, the rule buys it with ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker at the trades of the next
hour, so never at a leader's own trade. It holds the side to its payout, and it buys each
market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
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
    """The orders for one hour (:func:`wallet_book.follow`, with the wallets ranked by skill).

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window``, ``low``, ``high``, ``stake`` and the
            replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``.
    """
    return follow(at, open_, params, state, skill_rank)
