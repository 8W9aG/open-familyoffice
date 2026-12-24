"""Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets at a fall not Bitcoin's.

This revises :mod:`.polymarket_btc_daily_wallet_copy_top_discount`. The wallets, the side and the
discount are the same: that module's :func:`step` gives the orders. A side can cost less than the
wallets paid because Bitcoin moved against it, and then the lower price is fair. This rule keeps
an order only when Bitcoin's move over the same ``window`` hours is not against the side. The
move is between Coinbase's hourly closes (``params["signals"]``, from the spec's ``datasets``).
:mod:`open_familyoffice.betting.event_replay` fills each order as a taker at the trades of the next hour,
and holds it to its payout. It buys each market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import HOUR, SIGNAL
from open_familyoffice.strategies.polymarket.wallet_book import Book
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_wallet_copy_top_discount as discount,
)

__all__ = ["move", "step"]


def move(bars: Sequence[Bar], at: datetime, window: timedelta) -> float | None:
    """Bitcoin's change in price over the ``window`` that ends at a decision.

    Args:
        bars: Bitcoin's hourly bars as known at ``at``, in time order, each at its start.
        at: The time of the decision, on the hour.
        window: How far back the change starts, in whole hours.

    Returns:
        The close of the hour that ends at ``at``, less the close ``window`` before it, in
        dollars. None when either bar is missing.
    """
    # With no bar missing, these are the bars to read. An earlier bar is never looked up.
    kept = bars[-(window // HOUR) - 1 :]  # pragma: no mutate, equivalent with more bars
    closes = {datetime.fromisoformat(b.time): b.values["Close"] for b in kept}
    now, before = closes.get(at - HOUR), closes.get(at - HOUR - window)
    return None if now is None or before is None else now - before


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour: the discount orders that Bitcoin's move doesn't explain.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``top``, ``window``, ``discount``, ``low``, ``high``,
            ``stake``, the replay's ``settled``, and Bitcoin's hourly bars in
            ``params["signals"]``, by ``SIGNAL``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``. There are no orders when Bitcoin's move is unknown.
    """
    orders, book = discount.step(at, open_, params, state)
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    change = move(bars, at, timedelta(hours=float(params["window"])))
    if change is None:
        return [], book
    return [o for o in orders if (change if o.side == YES else -change) >= 0], book
