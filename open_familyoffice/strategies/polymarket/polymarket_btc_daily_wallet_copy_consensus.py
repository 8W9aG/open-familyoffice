"""Buy a side of Polymarket's daily Bitcoin market when several skilled wallets agree (#3041).

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Each hour, :mod:`open_familyoffice.strategies.polymarket.wallet_book` ranks each
wallet by its record in the markets that settled by then. A wallet is skilled when the
t-statistic of its return per dollar is at least ``t_min``, over at least ``min_markets``
markets. The rule reads each open market's trades of the last ``window`` hours. At least
``agree`` skilled wallets must have bought one side on net, and none the other side. That side
must have last traded from ``low`` to ``high``. Then the rule buys it with ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker at the trades of the next
hour, and holds it to its payout. It buys each market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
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
        """Every eligible wallet whose skill is at least ``t_min``.

        Args:
            eligible: The wallets with enough settled markets, and their records.
            _top: Not read: this member follows every skilled wallet.

        Returns:
            The wallets.
        """
        return frozenset(w for w, r in eligible.items() if r.t() >= t_min)

    return follow(at, open_, params, state, skilled)
