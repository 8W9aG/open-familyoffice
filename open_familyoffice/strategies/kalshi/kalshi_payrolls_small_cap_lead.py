"""Buy the side of Kalshi's payrolls markets that a month of small caps against large caps favours.

Each Kalshi payrolls market asks whether nonfarm payrolls rose by more than a threshold in one
month. At each decision, the rule reads two funds' closes as known then: Yahoo Finance's ``IWM``
(the Russell 2000) and ``SPY`` (the S&P 500). They come in ``params["signals"]``, from the spec's
``datasets``. It reads the log change of the ratio of the two closes over ``lookback`` days
(:func:`relative_move`). When small caps beat large caps by ``move`` or more, the side is yes: the
stock market's view of the domestic economy got stronger. When small caps lagged by ``move`` or
more, the side is no. Otherwise the rule buys nothing. It buys the side in each market that closes
within ``days_to_close`` days, when its last traded price is from ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and
holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of
from open_familyoffice.units import Source

SMALL = Source("yahoo-finance", "IWM")  # the small-company fund, as the spec's datasets names it
LARGE = Source("yahoo-finance", "SPY")  # the large-company fund, as the spec's datasets names it
FIELD = "Close"  # the value of each bar that the rule reads: the day's close
DAYS_TO_CLOSE = 14  # trade only markets that close within this many days
LOOKBACK = 28  # the days over which the ratio's change is read
MOVE = 0.03  # the least log change of the ratio, up or down


def ratios(small: Sequence[Bar] | None, large: Sequence[Bar] | None) -> list[tuple[str, float]]:
    """The log ratio of the two funds' closes on each day that both have.

    Args:
        small: The small-company fund's daily bars, in time order, or None.
        large: The large-company fund's daily bars, in time order, or None.

    Returns:
        ``(day, log(small close / large close))`` for each day in both, in time order, with
        the day as ``YYYY-MM-DD``. It is empty when either is missing.
    """
    closes = {b.time[:10]: b.values[FIELD] for b in large or ()}
    return [(b.time[:10], math.log(b.values[FIELD] / closes[b.time[:10]]))
            for b in small or () if b.time[:10] in closes]  # fmt: skip


def relative_move(
    small: Sequence[Bar] | None, large: Sequence[Bar] | None, days: float
) -> float | None:
    """The log change of small caps against large caps over ``days`` days.

    Args:
        small: The small-company fund's daily bars as known at the decision, or None.
        large: The large-company fund's daily bars as known at the decision, or None.
        days: The days back from the newest common day to the older day.

    Returns:
        The log ratio on the newest day that both funds have, less the log ratio on the last
        common day at or before ``days`` days before it. None when there is no such day.
    """
    series = ratios(small, large)
    if not series:
        return None
    day, last = series[-1]
    before = (datetime.fromisoformat(day) - timedelta(days=days)).date().isoformat()
    older = [value for d, value in series if d <= before]
    if not older:
        return None
    return last - older[-1]


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``lookback``, ``move``, ``low``, ``high`` and ``stake``,
            with the funds' bars in ``params["signals"]``, by :data:`SMALL` and :data:`LARGE`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the ratio's change is unknown or small.
    """
    signals = params.get(SIGNALS, {})
    moved = relative_move(signals.get(SMALL), signals.get(LARGE),
                          float(params.get("lookback", LOOKBACK)))  # fmt: skip
    chosen = side_of(moved, float(params.get("move", MOVE)))
    if chosen is None:
        return [], state
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = [
        Order(c.market, chosen, stake)
        for c in open_
        if c.trades and c.closes - at <= window and low <= c.trades[-1].side_price(chosen) <= high
    ]
    return orders, state
