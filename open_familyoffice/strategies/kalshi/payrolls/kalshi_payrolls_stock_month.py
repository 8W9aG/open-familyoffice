"""Buy the side of Kalshi's payrolls markets that a month's move in the S&P 500 favours.

Draw-1223030427. Each Kalshi payrolls market asks whether US nonfarm payrolls rose by more than
a threshold in one month. The signal is the SPDR S&P 500 ETF (Yahoo Finance's ``SPY``). The
rule reads its daily closes as known at each decision, in ``params["signals"]``, from the
spec's ``datasets``. It reads the log change of the close over ``lookback`` days. After a rise of
``move`` or more, the side is yes. After a fall of ``move`` or more, the side is no. Otherwise
the rule buys nothing. It buys the side in each market that closes within ``days_to_close``
days, when that side's last traded price is from ``low`` to ``high``. Each order spends
``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds
it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import SIGNAL, log_change
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_small_cap_lead import MOVE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import (
    DAYS_TO_CLOSE,
    LOOKBACK,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of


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
            with the fund's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the close's change is unknown or small.
    """
    moved = log_change(params.get(SIGNALS, {}).get(SIGNAL),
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
