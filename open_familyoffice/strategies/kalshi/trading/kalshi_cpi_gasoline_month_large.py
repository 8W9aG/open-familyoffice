"""Follow a week's move in Kalshi's CPI markets when gasoline moved enough to change the CPI.

A revision of :mod:`open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum`
(draw-1223034523), in its family. It chooses the markets and sides with that unit's ``step``
and the spec's parameters. That unit reads only the sign of the reference month's adjusted
gasoline change. This rule keeps an order only when the change is ``min_change`` or more in
size. A smaller change can't move the printed CPI by half of its 0.1-point step.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum import (
    YEARS,
    gasoline_change,
)
from open_familyoffice.strategies.kalshi.kalshi_cpi_gasoline_month_momentum import step as month
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import (
    GASOLINE,
    reference_month,
)

MIN_CHANGE = 0.015  # at a CPI weight of 3.5%, worth about 0.05 of a point of headline CPI


def large(bars: Sequence[Bar], market: str, years: int, least: float) -> bool:
    """Whether the gasoline change of a market's reference month is ``least`` or more in size.

    Args:
        bars: The gasoline price's bars known at the decision.
        market: The market's id, which names its reference month.
        years: The past years whose mean change for the calendar month is the seasonal part.
        least: The smallest size that passes.

    Returns:
        True when the change is known and large enough, up or down.
    """
    named = reference_month(market)
    change = None if named is None else gasoline_change(bars, named, years)
    return change is not None and abs(change) >= least


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: The parameters of the revised unit's ``step``, ``min_change``, and the gasoline
            bars known at ``at`` under ``SIGNALS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. Each order's reference month has a large gasoline change.
    """
    least, years = float(params.get("min_change", MIN_CHANGE)), int(params.get("years", YEARS))
    orders, state = month(at, open_, params, state)
    if not orders:
        return orders, state
    # An order needs a gasoline change, so the bars are there when the unit gives one.
    bars = params[SIGNALS][GASOLINE]
    return [o for o in orders if large(bars, o.market, years, least)], state
