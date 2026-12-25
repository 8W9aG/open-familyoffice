"""Buy the side of Kalshi's CPI markets that the last year of CPI favours.

Each Kalshi CPI market asks whether one month's published CPI change is above a threshold. At
each decision, the rule reads the CPI (FRED's ``CPIAUCSL``), as known then
(``params["signals"]``, from the spec's ``datasets``). It fits a normal distribution to the
last ``months`` monthly changes, in percent. A change is read only between the values of two
months in a row, so a missing month gives no change. That gives a base rate for each threshold
(:func:`open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_gap.chance`). The rule reads each
market that closes within ``days_to_close`` days and last traded within ``fresh`` days. It buys
the side whose base rate is above its price by ``gap`` or more, when that price is from ``low``
to ``high``. Each order spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay`
fills it as a taker and holds it to its payout. The replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from statistics import NormalDist
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_gap import chance
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_value import (
    DAYS_TO_CLOSE,
    FRESH,
    GAP,
    HIGH,
    LOW,
    STAKE,
)
from open_familyoffice.strategies.kalshi.kalshi_payrolls_base_rate import MONTHS
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "CPIAUCSL")  # as the spec's datasets names it


def _month(bar: Bar) -> int:
    """The month of a bar, counted from year 0, so that months in a row differ by 1.

    Args:
        bar: A monthly bar, at the start of its month.

    Returns:
        12 times the year, plus the month.
    """
    when = datetime.fromisoformat(bar.time)
    return 12 * when.year + when.month


def base_rate(bars: Sequence[Bar], months: int) -> NormalDist | None:
    """The distribution of the monthly change of the CPI, from the newest changes.

    Args:
        bars: The CPI's bars as known at the decision, in time order, one for each month.
        months: The number of changes to read, at least 2.

    Returns:
        A normal distribution with the changes' mean and sample standard deviation, in
        percent. None when fewer than ``months`` changes are known.
    """
    changes = [
        100.0 * (new.values["value"] / old.values["value"] - 1.0)
        for old, new in pairwise(bars)
        if _month(new) - _month(old) == 1
    ]
    if len(changes) < months:
        return None
    return NormalDist.from_samples(changes[-months:])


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
            ``stake``, with the CPI's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when too few months of the CPI are known.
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
        yes = chance(changes.mean, level, changes.stdev)
        for side, fair in ((YES, yes), (NO, 1.0 - yes)):
            price = last.side_price(side)
            if round(fair - price, DIGITS) >= gap and low <= price <= high:
                orders.append(Order(c.market, side, stake))
    return orders, state
