"""Buy a side of Polymarket's daily Bitcoin market when several skilled wallets agree (#3041).

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Each hour, :mod:`open_familyoffice.strategies.polymarket.wallet_book` ranks each
wallet by its record in the markets that settled by then. A wallet is skilled when the
t-statistic of its return per dollar is at least ``t_min``, over at least ``min_markets``
markets. When at least ``agree`` skilled wallets bought one side of an open market on net in
the last ``window`` hours, and none bought the other side, and that side last traded from
``low`` to ``high``, the rule buys it with ``stake`` of the bankroll.
:mod:`open_familyoffice.event_replay` fills it as a taker at the trades of the next hour, and
holds it to its payout. It buys each market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.event_contracts import Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import Book, Record, follow

__all__ = ["step"]

T_MIN = 3.0  # the least t-statistic of a skilled wallet, as in Reichenbach and Walther (2026)


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour (:func:`wallet_book.follow`, with every skilled wallet).

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``t_min``, ``min_markets``, ``window``, ``agree``, ``low``, ``high``,
            ``stake`` and the replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``.
    """
    t_min = float(params.get("t_min", T_MIN))

    def skilled(eligible: dict[float, Record], _top: int) -> frozenset[float]:
        return frozenset(w for w, r in eligible.items() if r.t() >= t_min)

    return follow(at, open_, params, state, skilled)
