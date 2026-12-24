"""The trades that the tax needs beside a run's fills: units given up for costs, and rolls (#4000).

The harness holds weights, and takes each period's costs off the capital. So after a cost, a
weight stands for fewer units than its fills bought. A roll's cost is in no fill either. The tax
reads trades. With the fills alone, it counted gains that the run did not make. This module
gives the missing trades:

- **Resized units** (:func:`resize`). After each bar's costs, a position's units are its
  weight × the capital left / its price. A change that no fill explains is a trade at that
  price, with no fee. The costs of any ticker, a roll and the financing cause one.
- **Rolls** (:func:`rolled`). Each roll sells the units held in the old contract and buys the
  new one, each with its leg's cost. Both contracts are one asset for the tax.

With both, the trades' profit is the profit that prices made in the run, less every cost of a
fill or a roll. These trades are in ``Run.resized``, apart from the fills in ``Run.trades``. The
fill count, the price impact and the capacity read the fills only.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime

from open_familyoffice.fees.rolls import RollFill
from open_familyoffice.matching import Trade

# A smaller relative change of the units is rounding. It stays in the count, so it isn't lost.
ROUNDING = 1e-9


def resize(
    units: dict[str, float],
    weights: Mapping[str, float],
    capital: float,
    closes: Mapping[str, Mapping[datetime, float]],
    at: datetime,
) -> list[Trade]:
    """Set each position's units to its weight × capital / price, and give the trades that do it.

    Args:
        units: Each ticker's units held. This sets the units of each position that changes.
        weights: The weights held from ``at``.
        capital: The capital after the costs at ``at``, in currency.
        closes: Each ticker's closes, by time.
        at: The time.

    Returns:
        One trade with no fee for each position whose units change by more than
        :data:`ROUNDING` of them. A ticker whose price isn't above 0 keeps its units, because
        no quantity can be sized. With no capital left, nothing changes.
    """
    found: list[Trade] = []
    if capital <= 0:
        return found
    for ticker, weight in weights.items():
        price = closes[ticker][at]
        if price <= 0:
            continue
        held = weight * capital / price
        change = held - units.get(ticker, 0.0)
        if abs(change) > ROUNDING * abs(held):
            units[ticker] = held
            found.append(Trade(ticker, at.date(), change, price))
    return found


def rolled(units: dict[str, float], fills: Sequence[RollFill]) -> list[Trade]:
    """The sale and the purchase of each roll of a period, with their costs.

    Args:
        units: Each ticker's units held. A roll keeps the position's value, so this sets the
            units of the new contract from the two contracts' prices.
        fills: The period's rolls (``rolls.roll_fills``).

    Returns:
        Two trades for each roll. A roll at a price that isn't above 0, or of no units, gives
        none, so its cost isn't deducted.
    """
    found: list[Trade] = []
    for roll in fills:
        (old, new), held = roll.prices, units.get(roll.ticker, 0.0)
        if old <= 0 or new <= 0 or not held:
            continue
        units[roll.ticker] = entered = held * old / new
        day = roll.at.date()
        found += [Trade(roll.ticker, day, -held, old, roll.costs[0]),
                  Trade(roll.ticker, day, entered, new, roll.costs[1])]  # fmt: skip
    return found
