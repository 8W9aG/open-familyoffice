"""Buy the side of Kalshi's payrolls markets that a month's move in the 2-year yield favours.

Each Kalshi payrolls market asks whether nonfarm payrolls rose by more than a threshold in one
month. At each decision, the rule reads the 2-year Treasury yield (FRED's ``DGS2``), as known
then (``params["signals"]``, from the spec's ``datasets``). It reads the yield's change over
``lookback`` days. When the yield rose by ``move`` points or more, the side is yes: the bond
market expects a stronger labour market. When it fell by ``move`` points or more, the side is
no. Otherwise the rule buys nothing. It buys the side in each market that closes within
``days_to_close`` days, when its last traded price is from ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and
holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change, side_of
from open_familyoffice.units import Source

SIGNAL = Source("fred", "DGS2")  # the 2-year Treasury yield, as the spec's datasets names it
DAYS_TO_CLOSE = 7  # trade only markets that close within this many days
LOOKBACK = 28  # the days over which the yield's change is read
MOVE = 0.10  # the least change of the yield, in percentage points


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
            with the yield's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the yield's change is unknown or small.
    """
    moved = change(params.get(SIGNALS, {}).get(SIGNAL), float(params.get("lookback", LOOKBACK)))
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
