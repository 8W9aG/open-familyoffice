"""The cost of a futures roll: two fills of each position held through it (#391, #898).

A holder of a continuous series sells the old contract and buys the new one at each roll.
Carver counts that as two trades (``docs/literature/advanced-futures-trading-strategies.md``).
Each leg pays the venue's fee, the spread and, from protocol version 15, the price impact of
the day's order (#3492).

An index of a rule that trades options, such as Cboe's BXM, also rolls each month. Its cost is
a share of the position (:func:`replicated`, #3925).
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.costs import futures
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.costs.futures import Roll
from open_familyoffice.data.macro.market_calendar import third_friday
from open_familyoffice.data.markets.align import trading_date

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Market
    from open_familyoffice.fees.impact import Impact


@dataclass(frozen=True)
class RollFill:
    """One roll of a position: the exit of the old contract and the entry into the new one.

    Attributes:
        ticker: The future.
        at: The time of both fills.
        prices: The exit's price and the entry's price.
        costs: The exit's cost and the entry's cost, in currency.
    """

    ticker: str
    at: datetime
    prices: tuple[float, float]
    costs: tuple[float, float]


def leg_costs(
    model: CostModel,
    quantity: float,
    roll: Roll,
    spread_rate: float,
    multiplier: float,
    impacts: tuple[float, float] = (0.0, 0.0),
) -> tuple[float, float]:
    """The costs of a realized roll: exit the departing contract and enter the next (#898).

    Args:
        model: The venue's cost model.
        quantity: The units held of the future.
        roll: The realized roll with both contracts' actual closes.
        spread_rate: The proportional bid/ask spread.
        multiplier: The currency that one point is worth.
        impacts: The price impact of the exit and of the entry, each as a share of its
            price (``impact.Impact.share``, #3492).

    Returns:
        The exit's cost and the entry's cost, in currency.
    """
    legs = zip((roll.old_close, roll.new_close), impacts, strict=True)
    leave, enter = (futures.fill(model, price, quantity, spread_rate * price, multiplier,
                                 impact=share) for price, share in legs)  # fmt: skip
    return leave, enter


def total(fills: Sequence[RollFill]) -> float:
    """The cost of some rolls.

    Args:
        fills: The rolls.

    Returns:
        The sum of both fills' costs over the rolls, in currency.
    """
    return math.fsum(cost for f in fills for cost in f.costs)


def roll_fills(model: CostModel, units: Mapping[str, float], m: Market, start: datetime,
               end: datetime, impact: Impact | None = None) -> list[RollFill]:  # fmt: skip
    """The rolls in a period: two fills of each position held through a roll.

    Each of the two fills adds the units held to the ticker's order on the roll's day. It pays
    the price impact of that order (#3492). A realized roll fills at ``end``, and an estimated
    roll at ``start``. The series' volume is the continuous contract's, so both legs are
    charged against it.

    Args:
        model: The venue's cost model.
        units: The units held of each ticker.
        m: The market, with each futures ticker's multiplier and roll schedule: its roll
            bars by a stated rule (#2836), or its estimated roll days.
        start: The period's start, whose price and spread such a roll takes.
        end: The period's end.
        impact: The run's price impact, with each day's order so far, or None for no impact.

    Returns:
        One :class:`RollFill` for each position that rolls. A ticker's realized rolls come first.
    """

    def share(ticker: str, at: datetime, held: float) -> float:
        """One leg's impact, as a share of its price, added to the day's order.

        Args:
            ticker: The future.
            at: The leg's time.
            held: The units that the leg fills.

        Returns:
            The share, or 0 with no impact.
        """
        return impact.share(ticker, at, held) if impact is not None else 0.0

    found: list[RollFill] = []
    for ticker, events in m.roll_events.items():
        held = abs(units.get(ticker, 0.0))
        roll = events.get(end)
        if held and roll is not None:
            rate = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0)
            legs = share(ticker, end, held), share(ticker, end, held)
            costs = leg_costs(model, held, roll, rate, m.multipliers[ticker], legs)
            found.append(RollFill(ticker, end, (roll.old_close, roll.new_close), costs))
    for ticker in sorted({*m.rolls, *m.roll_bars}):
        held, bars = abs(units.get(ticker, 0.0)), m.roll_bars.get(ticker, [])
        k = bisect.bisect_right(bars, start)  # a stated rule's first roll bar after start
        days = (start.date() < d <= end.date() for d in m.rolls.get(ticker, ()))
        if held and start in m.closes[ticker] and (k < len(bars) and bars[k] <= end or any(days)):
            price = m.closes[ticker][start]
            spread = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0) * price
            size = m.multipliers[ticker]
            leave, enter = (futures.fill(model, price, held, spread, size,
                                         impact=share(ticker, start, held))
                            for _ in range(2))  # fmt: skip
            found.append(RollFill(ticker, start, (price, price), (leave, enter)))
    return found


def replicated(weights: Mapping[str, float], m: Market, start: datetime, end: datetime) -> float:
    """The cost of the rolls of the options indices held over a period (#3925).

    A trader who copies such an index opens its new options on each third Friday, when the old
    ones expire into cash. So a roll is one fill for each option, and not two. A position held
    from ``start`` pays for each third Friday after ``start``, up to ``end``. The cost is a share
    of the position's value, short or long.

    Args:
        weights: The weight held of each ticker over the period.
        m: The market, with each index's cost of a roll (``replications``).
        start: The period's start.
        end: The period's end.

    Returns:
        The cost, as a share of the capital.
    """
    held = sum(abs(weights.get(t, 0.0)) * share for t, share in m.replications.items())
    if not held:
        return 0.0
    first, last = trading_date(start), trading_date(end)
    # Only a third Friday inside the period counts, so a wider range of months counts no more.
    begin = first.year * 12 + first.month - 1  # pragma: no mutate, equivalent
    stop = last.year * 12 + last.month  # pragma: no mutate, equivalent
    return held * sum(first < third_friday(k // 12, k % 12 + 1) <= last for k in range(begin, stop))
