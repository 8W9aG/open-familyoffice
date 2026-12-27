"""Buy the side of Kalshi's GDP markets that ten years of GDP growth favour, early.

Draw-1227191255. Each Kalshi GDP market asks one question. Is the BEA's advance estimate of
one quarter's real GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). At each decision, the rule reads real GDP (FRED's
``GDPC1``), as known then (``params["signals"]``, from the spec's ``datasets``). It fits a
normal distribution to the growth of the last ``quarters`` quarters (:func:`base_rate`). That
gives a base rate for each threshold: the chance that such a quarter's growth is above it. The
rule reads each market that closes in more than ``min_days`` days and at most
``days_to_close`` days, and that last traded within ``fresh`` days. It buys the side whose base
rate is above its price by ``gap`` or more, when that price is from ``low`` to ``high``. Each
order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it
as a taker and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from statistics import NormalDist, median
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp.kalshi_gdp_consumer_spending import (
    FIELD,
    HIGH,
    LOW,
    STAKE,
)
from open_familyoffice.strategies.kalshi.gdp.kalshi_gdp_consumer_spending import (
    QUARTERS as YEAR,
)
from open_familyoffice.strategies.kalshi.kalshi_payrolls_base_rate import GAP
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import threshold
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, FRESH
from open_familyoffice.units import Source

SIGNAL = Source("fred", "GDPC1")  # real GDP, as the spec's datasets names it
QUARTERS = 40  # the quarters of growth that give the base rate: ten years
MIN_DAYS = 30  # a market this near its close is too late: its quarter has about ended
DAYS_TO_CLOSE = 120  # the markets that the rule reads close within this many days
# A normal distribution's standard deviation over its median absolute deviation, about 1.4826.
NORMAL = 1 / NormalDist().inv_cdf(0.75)


def base_rate(bars: Sequence[Bar], quarters: int) -> NormalDist | None:
    """The distribution of a quarter's real GDP growth, from the newest quarters.

    The median and the median absolute deviation set it, so that the two extreme quarters of
    2020 don't set its width.

    Args:
        bars: Real GDP as known at the decision, in time order, one bar for each quarter.
        quarters: The number of quarters of growth to read, at least 1.

    Returns:
        A normal distribution of the growth over the quarter before, at a yearly rate in
        percent. None when there are too few bars, or when the growth has no spread.
    """
    if len(bars) <= quarters:
        return None
    levels = [b.values[FIELD] for b in bars[-quarters - 1 :]]
    growth = [100 * ((new / old) ** YEAR - 1) for old, new in pairwise(levels)]
    middle = median(growth)
    spread = NORMAL * median(abs(g - middle) for g in growth)
    return NormalDist(middle, spread) if spread > 0 else None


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
        params: ``min_days``, ``days_to_close``, ``fresh``, ``quarters``, ``gap``, ``low``,
            ``high`` and ``stake``, with real GDP's bars in ``params["signals"]``, by
            :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when too few quarters of GDP are known.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, ())
    growth = base_rate(bars, int(params.get("quarters", QUARTERS)))
    if growth is None:
        return [], state
    nearest = timedelta(days=float(params.get("min_days", MIN_DAYS)))
    farthest = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    gap, stake = float(params.get("gap", GAP)), float(params.get("stake", STAKE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    orders = []
    for c in open_:
        level = threshold(c.market)
        if not c.trades or level is None or not nearest < c.closes - at <= farthest:
            continue
        # An old price can trail news that the market would hold now, so its gap isn't real.
        last = c.trades[-1]
        if at - last.time > fresh:
            continue
        # The two gaps have opposite signs, so at most one side is bought.
        yes = 1.0 - growth.cdf(level)
        for side, chance in ((YES, yes), (NO, 1.0 - yes)):
            price = last.side_price(side)
            if round(chance - price, DIGITS) >= gap and low <= price <= high:
                orders.append(Order(c.market, side, stake))
    return orders, state
