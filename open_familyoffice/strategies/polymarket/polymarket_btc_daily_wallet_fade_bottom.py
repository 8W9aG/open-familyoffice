"""Fade the 20 least skilled wallets in Polymarket's daily Bitcoin markets (draw-1218024825).

Each market asks if Bitcoin's price at noon New York time is above its price a day before.
Each hour, :mod:`open_familyoffice.strategies.polymarket.wallet_book` ranks each wallet by its
record in the markets that settled by then. The record is the t-statistic of its return per
dollar, over at least ``min_markets`` markets. The rule takes the ``bottom`` wallets with the
lowest t-statistic below 0. They may have bought one side of an open market on net in the last
``window`` hours. The rule then takes the other side. If that side last traded from ``low`` to
``high``, the rule buys it with ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker at the trades of the next hour, and
holds it to its payout. It buys each market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order
from open_familyoffice.strategies.polymarket.wallet_book import (
    HIGH,
    LOW,
    TOP,
    Book,
    Record,
    follow,
)

__all__ = ["step", "worst_rank"]


def worst_rank(eligible: dict[float, Record], bottom: int) -> frozenset[float]:
    """The ``bottom`` wallets by skill, of those whose skill is below 0.

    Args:
        eligible: The wallets with enough settled markets, and their records.
        bottom: How many to fade.

    Returns:
        The wallets with the lowest t-statistic. Ties go to the lower id, so the choice is the
        same on every run.
    """
    below = (w for w, r in eligible.items() if r.t() < 0)
    worst = sorted(below, key=lambda w: (eligible[w].t(), w))
    return frozenset(worst[:bottom])


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Book | None = None,
) -> tuple[list[Order], Book]:
    """The orders for one hour: the side opposite to the one that the worst wallets bought.

    Args:
        at: The time of the decision, on the hour, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_markets``, ``bottom``, ``window``, ``low``, ``high``, ``stake`` and the
            replay's ``settled``.
        state: The book, or None at the first hour.

    Returns:
        ``(orders, book)``. A market has no order when the worst wallets didn't trade it in the
        window, or when the other side's last price is outside the band.
    """
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    # follow() checks its band on the side that the worst wallets bought. The band here is on
    # the other side, so follow() takes every price and the band is checked below.
    given = {**params, "top": int(params.get("bottom", TOP)), "low": 0.0}
    given["high"] = 1.0  # pragma: no mutate, equivalent: no price is above 1, so 2 is the same
    found, book = follow(at, open_, given, state, worst_rank)
    last = {c.market: c.trades[-1] for c in open_ if c.trades}
    orders = []
    for o in found:
        side = NO if o.side == YES else YES
        if low <= last[o.market].side_price(side) <= high:
            orders.append(Order(o.market, side, o.stake))
    return orders, book
