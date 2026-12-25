"""Buy the side of Kalshi's far Fed markets that a month's move in Treasury bill yields favours.

Each Kalshi Fed decision market asks one question. Will the upper bound of the federal funds
target be above a threshold after one FOMC meeting? The threshold is in the id: 4.50 in
``KXFED-27JUN-T4.50``. At each decision, the rule reads the 3-month Treasury bill yield
(FRED's DTB3), as known then (``params["signals"]``, from the spec's ``datasets``). It reads
the yield's change over ``lookback`` days. When the yield rose by ``move`` points or more, the
side is yes. When it fell by ``move`` points or more, the side is no. Otherwise the rule buys
nothing. It reads each open market that closes from ``min_days_to_close`` to ``days_to_close``
days later. It buys the side when its last traded price is from ``low`` to ``high``. Each
order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a
taker and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "DTB3")  # the bill yield, as the spec's datasets names it
MIN_DAYS_TO_CLOSE, DAYS_TO_CLOSE = 30, 100  # buy from 100 to 30 days before the close
LOOKBACK = 28  # the days over which the yield's change is read
MOVE = 0.15  # the least change of the yield, in percentage points
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.02  # the share of the bankroll for each market


def change(bars: Sequence[Bar] | None, days: float) -> float | None:
    """The change of a daily series from its value ``days`` days before its last bar.

    Args:
        bars: The series' bars as known at the decision, in time order, or None.
        days: The days back to the older value.

    Returns:
        The last value less the last value at or before the older time. None when there is no
        bar, or no bar that old.
    """
    if not bars:
        return None
    last = bars[-1]
    before = datetime.fromisoformat(last.time) - timedelta(days=days)
    older = [b for b in bars if datetime.fromisoformat(b.time) <= before]
    if not older:
        return None
    return last.values["value"] - older[-1].values["value"]


def side_of(moved: float | None, move: float) -> str | None:
    """The side that a change of the bill yield favours.

    Args:
        moved: The yield's change in percentage points, or None when it is unknown.
        move: The least change that counts.

    Returns:
        :data:`YES` after a rise of ``move`` or more, :data:`NO` after a fall of ``move`` or
        more, else None.
    """
    if moved is None:
        return None
    if moved >= move:
        return YES
    if moved <= -move:
        return NO
    return None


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
        params: ``min_days_to_close``, ``days_to_close``, ``lookback``, ``move``, ``low``,
            ``high`` and ``stake``, with the bill yield's bars in ``params["signals"]``, by
            :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the yield's change is unknown or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    chosen = side_of(change(bars, float(params.get("lookback", LOOKBACK))),
                     float(params.get("move", MOVE)))  # fmt: skip
    if chosen is None:
        return [], state
    nearest = timedelta(days=float(params.get("min_days_to_close", MIN_DAYS_TO_CLOSE)))
    farthest = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None:
            continue
        if nearest <= c.closes - at <= farthest and low <= c.trades[-1].side_price(chosen) <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
