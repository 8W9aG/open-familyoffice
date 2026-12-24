"""Buy the side of the Fed threshold in doubt that the bill-to-fed-funds spread favours.

This unit revises :mod:`open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead`
(draw-1222032625). At each decision, it reads FRED's 3-month Treasury yield minus the federal
funds rate (``T3MFF``) as known then. When the spread is ``spread`` points or more, the side
is yes. When it is ``-spread`` points or less, the side is no. Otherwise the rule buys
nothing. A meeting is the open markets with a threshold in their id that close on one UTC
day, from now to ``days_to_close`` days later. For each meeting, it takes only the market
whose last trade is nearest 50c in whole cents. It buys the side when its last traded price
is from ``low`` to ``high``, with ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_doubt_bill_lead import (
    HIGH,
    LOW,
    STAKE,
    in_doubt,
)
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import SPREAD as SIGNAL
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of

DAYS_TO_CLOSE = 30  # buy in the inter-meeting month before the close
SPREAD = 0.125  # half of one 25-basis-point FOMC step, in percentage points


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
        params: ``days_to_close``, ``spread``, ``low``, ``high`` and ``stake``, with the
            ``T3MFF`` bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: at most one order for each meeting. There are none when the
        spread is unknown or inside the cutoff.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    value = bars[-1].values["value"] if bars else None
    chosen = side_of(value, float(params.get("spread", SPREAD)))
    if chosen is None:
        return [], state
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    doubt = in_doubt(open_, at, float(params.get("days_to_close", DAYS_TO_CLOSE)))
    return [Order(c.market, chosen, stake) for c in doubt
            if low <= round(c.trades[-1].side_price(chosen), 2) <= high], state  # fmt: skip
