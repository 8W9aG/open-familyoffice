"""Buy the side of Kalshi's payrolls markets that weekly jobless claims favour.

Each Kalshi payrolls market asks whether nonfarm payrolls rose by more than a threshold in one
month. The Bureau of Labor Statistics counts payrolls for the pay period that includes the
12th. At each decision, the rule reads initial claims for unemployment insurance (FRED's
``ICSA``), as known then (``params["signals"]``, from the spec's ``datasets``). It reads only
the weeks up to the market's survey week, and it waits until that week's own value is known.
It compares the mean of the last ``weeks`` values with the mean of the ``weeks`` before them.
When claims fell by ``move`` or more, the side is yes. When they rose by ``move`` or more, the
side is no. It buys the side in each market that closes within ``days_to_close`` days, when
its last traded price is from ``low`` to ``high``. Each order spends ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its
payout. The replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of
from open_familyoffice.units import Source

SIGNAL = Source("fred", "ICSA")  # weekly initial claims, as the spec's datasets names it
DAYS_TO_CLOSE = 30  # trade only markets that close within this many days
WEEKS = 4  # the weeks in each of the two means
MOVE = 0.02  # the least change of the mean, as a share
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.05  # the share of the bankroll for each market
SURVEY_DAY = 12  # the day of the month that the payroll survey's pay period includes
SATURDAY = 5  # the weekday, from Monday as 0, on which a week of claims ends


def survey_week(month: tuple[int, int]) -> str:
    """The last day of the week of claims that includes the 12th of a month.

    Args:
        month: The survey month, as ``(year, month)``.

    Returns:
        The week's Saturday, as "YYYY-MM-DD", which is how ``ICSA`` dates a week.
    """
    day = date(*month, SURVEY_DAY)
    return (day + timedelta(days=(SATURDAY - day.weekday()) % 7)).isoformat()


def claims_change(bars: Sequence[Bar], week: str, weeks: int) -> float | None:
    """The change of the mean of claims, up to a survey week.

    Args:
        bars: The claims' bars as known at the decision, in time order.
        week: The survey week's last day, from :func:`survey_week`.
        weeks: The weeks in each mean.

    Returns:
        The mean of the last ``weeks`` values over the mean of the ``weeks`` before them,
        less 1. None when the survey week's value isn't known, or there are too few values.
    """
    kept = [b for b in bars if b.time[:10] <= week]
    if len(kept) < 2 * weeks or kept[-1].time[:10] != week:
        return None
    values = [b.values["value"] for b in kept[-2 * weeks :]]
    return sum(values[weeks:]) / sum(values[:weeks]) - 1.0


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
        params: ``days_to_close``, ``weeks``, ``move``, ``low``, ``high`` and ``stake``, with
            the claims' bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has none when its claims' change is unknown or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL, [])
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    weeks, move = int(params.get("weeks", WEEKS)), float(params.get("move", MOVE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        month = reference_month(c.market)
        if not c.trades or month is None or c.closes - at > window:
            continue
        change = claims_change(bars, survey_week(month), weeks)
        # More claims mean fewer jobs, so the sign is turned: a fall of claims favours yes.
        chosen = side_of(None if change is None else -change, move)
        if chosen is not None and low <= c.trades[-1].side_price(chosen) <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
