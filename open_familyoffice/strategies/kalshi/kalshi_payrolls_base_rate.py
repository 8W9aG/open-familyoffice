"""Buy the side of Kalshi's payrolls markets that the last year of payrolls favours.

Each Kalshi payrolls market asks whether nonfarm payrolls rose by more than a threshold in one
month. At each decision, the rule reads payrolls (FRED's ``PAYEMS``), as known then
(``params["signals"]``, from the spec's ``datasets``). It fits a normal distribution to the
last ``months`` monthly changes. That gives a base rate for each threshold: the chance that a
change like those of the last year is above it. The rule reads each market that closes within
``days_to_close`` days and last traded within ``fresh`` days. It buys the side whose base rate
is above its price by ``gap`` or more, when that price is from ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker
and holds it to its payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from statistics import NormalDist
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_fed_employment_premium import SIGNAL
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    STAKE,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import threshold
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, FRESH

MONTHS = 12  # the monthly changes that give the base rate
GAP = 0.10  # the least distance from the side's price up to its base rate
JOBS = 1000.0  # PAYEMS counts thousands of jobs, and a market's threshold counts jobs


def base_rate(bars: Sequence[Bar], months: int) -> NormalDist | None:
    """The distribution of the monthly change of payrolls, from the newest changes.

    Args:
        bars: The payrolls' bars as known at the decision, in time order, one for each month.
        months: The number of changes to read, at least 2.

    Returns:
        A normal distribution with the changes' mean and sample standard deviation, in jobs.
        None when there are too few bars.
    """
    if len(bars) <= months:
        return None
    levels = [JOBS * b.values["value"] for b in bars[-months - 1 :]]
    return NormalDist.from_samples([new - old for old, new in pairwise(levels)])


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
        params: ``days_to_close``, ``fresh``, ``months``, ``gap``, ``low``, ``high`` and
            ``stake``, with the payrolls' bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when too few months of payrolls are known.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, ())
    changes = base_rate(bars, int(params.get("months", MONTHS)))
    if changes is None:
        return [], state
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    gap, stake = float(params.get("gap", GAP)), float(params.get("stake", STAKE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    orders = []
    for c in open_:
        level = threshold(c.market)
        if not c.trades or level is None or c.closes - at > window:
            continue
        # An old price can trail news that the base rate already holds, so its gap isn't real.
        last = c.trades[-1]
        if at - last.time > fresh:
            continue
        # The two gaps have opposite signs, so at most one side is bought.
        yes = 1.0 - changes.cdf(level)
        for side, chance in ((YES, yes), (NO, 1.0 - yes)):
            price = last.side_price(side)
            if round(chance - price, DIGITS) >= gap and low <= price <= high:
                orders.append(Order(c.market, side, stake))
    return orders, state
