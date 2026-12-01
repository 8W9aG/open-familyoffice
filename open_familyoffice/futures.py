"""Futures in the harness: each fill charged in contracts, and each roll charged (#391).

A futures ticker's price is a point, and one contract is worth its multiplier of points
(``contracts.Contract``). A fill of ``q`` units at price ``p`` is ``q / multiplier``
contracts at ``p × multiplier``. The venue's fee per contract applies to those contracts.

A continuous series moves from one contract to the next at a roll. A holder sells the old
contract and buys the new one. Carver counts that as two trades
(``docs/literature/advanced-futures-trading-strategies.md``). Yahoo's series roll near expiry
and don't state the day (``trigger: provider``). So the roll day is estimated:
:data:`LEAD` before the end of the month before each listed contract month.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice.contracts import MONTH_CODES
from open_familyoffice.costs import CostModel

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market

LEAD = timedelta(days=5)  # how long before the end of the month before expiry a roll is taken


def fill(model: CostModel, price: float, quantity: float, spread: float,
         multiplier: float, *, maker: bool = False) -> float:  # fmt: skip
    """The cost of one fill, counted in contracts for a future.

    Args:
        model: The venue's cost model.
        price: The price of one unit, a point for a future.
        quantity: The units filled.
        spread: The quoted spread at the fill, in price.
        multiplier: The currency that one point is worth, or 1 for anything else.
        maker: Whether the fill rested on the book at its limit (#439).

    Returns:
        The cost, as ``model.charge`` gives it, on contracts.
    """
    return model.charge(
        price * multiplier, quantity / multiplier, maker=maker, spread=spread * multiplier
    )


def roll_days(months: Iterable[str], first: date, last: date) -> set[date]:
    """The estimated roll days between two dates, one before each listed contract month.

    Args:
        months: The contract months, as month codes (``contracts.MONTH_CODES``).
        first: The first day.
        last: The last day.

    Returns:
        Each day :data:`LEAD` before the end of the month before a contract month.
    """
    found = set()
    for year in range(first.year, last.year + 2):
        for code in months:
            month = MONTH_CODES.index(code) + 1
            day = date(year, month, 1) - timedelta(days=1) - LEAD
            if first <= day <= last:
                found.add(day)
    return found


def setup(contracts: Mapping[str, Any], first: date,
          last: date) -> tuple[dict[str, float], dict[str, set[date]]]:  # fmt: skip
    """Each futures ticker's multiplier, and its estimated roll days in a run.

    Args:
        contracts: Each futures ticker's ``contracts.Contract``.
        first: The run's first day.
        last: The run's last day.

    Returns:
        The multipliers and the roll days, by ticker.
    """
    multipliers = {t: float(c.multiplier) for t, c in contracts.items()}
    return multipliers, {t: roll_days(c.months, first, last) for t, c in contracts.items()}


def roll_cost(model: CostModel, units: Mapping[str, float], m: Market, start: datetime,
              end: datetime) -> float:  # fmt: skip
    """The cost of the rolls in a period: two fills of each position held through a roll day.

    Args:
        model: The venue's cost model.
        units: The units held of each ticker.
        m: The market, with each futures ticker's multiplier and roll days.
        start: The period's start, whose price and spread a roll takes.
        end: The period's end.

    Returns:
        The cost, in currency.
    """
    total = 0.0
    for ticker, days in m.rolls.items():
        held = abs(units.get(ticker, 0.0))
        if held and start in m.closes[ticker] and any(start.date() < d <= end.date() for d in days):
            price = m.closes[ticker][start]
            spread = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0) * price
            total += 2 * fill(model, price, held, spread, m.multipliers[ticker])
    return total


def priced(m: Market, contracts: Mapping[str, Any]) -> Market:
    """The market with each futures ticker's multiplier and roll days in the run.

    Args:
        m: The market.
        contracts: Each ticker's ``contracts.Contract``, or None for a ticker that isn't one.

    Returns:
        The market, with ``multipliers`` and ``rolls`` set.
    """
    found = {t: c for t, c in contracts.items() if c is not None}
    multipliers, rolls = setup(found, m.times[0].date(), m.times[-1].date())
    return replace(m, multipliers=multipliers, rolls=rolls)
