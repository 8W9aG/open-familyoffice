"""The cost of a futures roll: two fills of each position held through it (#391, #898).

A holder of a continuous series sells the old contract and buys the new one at each roll.
Carver counts that as two trades (``docs/literature/advanced-futures-trading-strategies.md``).
Each leg pays the venue's fee, the spread and, from protocol version 14, the price impact of
the day's order (#3492).
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice import futures
from open_familyoffice.costs import CostModel
from open_familyoffice.futures import Roll

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.fees.impact import Impact
    from open_familyoffice.harness import Market


def roll_trade_cost(
    model: CostModel,
    quantity: float,
    roll: Roll,
    spread_rate: float,
    multiplier: float,
    impacts: tuple[float, float] = (0.0, 0.0),
) -> float:
    """The cost of one contract roll: exit the departing contract and enter the next (#898).

    Args:
        model: The venue's cost model.
        quantity: The units held of the future.
        roll: The realized roll with both contracts' actual closes.
        spread_rate: The proportional bid/ask spread.
        multiplier: The currency that one point is worth.
        impacts: The price impact of the exit and of the entry, each as a share of its
            price (``impact.Impact.share``, #3492).

    Returns:
        The cost of both fills, in currency.
    """
    legs = zip((roll.old_close, roll.new_close), impacts, strict=True)
    return sum(futures.fill(model, price, quantity, spread_rate * price, multiplier, impact=share)
               for price, share in legs)  # fmt: skip


def roll_cost(model: CostModel, units: Mapping[str, float], m: Market, start: datetime,
              end: datetime, impact: Impact | None = None) -> float:  # fmt: skip
    """The cost of the rolls in a period: two fills of each position held through a roll.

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
        The cost, in currency.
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

    total = 0.0
    for ticker, events in m.roll_events.items():
        held = abs(units.get(ticker, 0.0))
        roll = events.get(end)
        if held and roll is not None:
            rate = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0)
            legs = share(ticker, end, held), share(ticker, end, held)
            total += roll_trade_cost(model, held, roll, rate, m.multipliers[ticker], legs)
    for ticker in sorted({*m.rolls, *m.roll_bars}):
        held, bars = abs(units.get(ticker, 0.0)), m.roll_bars.get(ticker, [])
        k = bisect.bisect_right(bars, start)  # a stated rule's first roll bar after start
        days = (start.date() < d <= end.date() for d in m.rolls.get(ticker, ()))
        if held and start in m.closes[ticker] and (k < len(bars) and bars[k] <= end or any(days)):
            price = m.closes[ticker][start]
            spread = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0) * price
            size = m.multipliers[ticker]
            for _ in range(2):
                leg = share(ticker, start, held)
                total += futures.fill(model, price, held, spread, size, impact=leg)
    return total
