"""The trades that the tax needs beside a run's fills: units given up for costs, and rolls (#4000).

The harness holds weights, and takes each period's costs off the capital. So after a cost, a
weight stands for fewer units than its fills bought. A roll's cost is in no fill either. The tax
reads trades. With the fills alone, it counted gains that the run did not make. This module
gives the missing trades:

- **Resized units** (:func:`resize`). After each bar's costs, a position's units are its
  weight × the capital left / its price. A change that no fill explains is a trade at that
  price, with no fee. The costs of any ticker, a roll and the financing cause one.
- **Rolls** (:func:`rolled`). Each roll sells the units held in the old contract and buys the
  new one, each with its leg's cost.

**Two delivery contracts are two assets** (:class:`Contracts`, #4033). Under TCGA 1992 s143(5),
closing out a futures contract is "the disposal of an asset". The asset is the holder's
"outstanding obligations under the first-mentioned contract", as HMRC's CG56079 shows. The
contract for a later month isn't reciprocal to the one sold. So its purchase isn't matched with
that sale, and a roll realises the gain made since the last one. No page of HMRC's names a roll:
this is a reading.

With both, the trades' profit is the profit that prices made in the run, less every cost of a
fill or a roll. These trades are in ``Run.resized``, apart from the fills in ``Run.trades``. The
fill count, the price impact and the capacity read the fills only.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.costs.matching import Trade
from open_familyoffice.fees.rolls import RollFill

if TYPE_CHECKING:  # the harness imports this module, so its type comes in only for checks
    from open_familyoffice.evaluation.harness import Market

# A smaller relative change of the units is rounding. It stays in the count, so it isn't lost.
ROUNDING = 1e-9


@dataclass
class Contracts:
    """Which delivery contract each position is in, by the day its series rolled into it (#4033).

    A day names the same contract in every run. So a pool can match the trades of two sleeves
    whose markets start on different days (``pooling.sleeve_tax``).

    Attributes:
        market: The market, with each future's roll schedule.
        held: The contract that each ticker's position is in.
    """

    market: Market
    held: dict[str, int] = field(default_factory=dict)

    def current(self, ticker: str, at: datetime) -> int:
        """The contract that a purchase at a time is in: that of the series' last roll up to then.

        Args:
            ticker: The ticker.
            at: The time.

        Returns:
            The ordinal of the roll's day, or 0 for a ticker with no roll up to then.
        """
        m = self.market
        times = (*m.roll_events.get(ticker, ()), *m.roll_bars.get(ticker, ()))
        days = [t.date() for t in times if t <= at]
        days += [d for d in m.rolls.get(ticker, ()) if d <= at.date()]
        return max(days).toordinal() if days else 0

    def of(self, ticker: str, units: float, at: datetime) -> int:
        """The contract that a trade at a time is in.

        Args:
            ticker: The ticker.
            units: The units held before the trade. With any, the trade is in their contract.
            at: The time.

        Returns:
            The contract (``matching.Trade.contract``).
        """
        if not units or ticker not in self.held:
            self.held[ticker] = self.current(ticker, at)
        return self.held[ticker]


def resize(
    units: dict[str, float],
    weights: Mapping[str, float],
    capital: float,
    closes: Mapping[str, Mapping[datetime, float]],
    at: datetime,
    contracts: Contracts,
) -> list[Trade]:
    """Set each position's units to its weight × capital / price, and give the trades that do it.

    Args:
        units: Each ticker's units held. This sets the units of each position that changes.
        weights: The weights held from ``at``.
        capital: The capital after the costs at ``at``, in currency.
        closes: Each ticker's closes, by time.
        at: The time.
        contracts: The contract that each position is in.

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
        owned = units.get(ticker, 0.0)
        change = held - owned
        if abs(change) > ROUNDING * abs(held):
            units[ticker] = held
            found.append(Trade(ticker, at.date(), change, price,
                               contract=contracts.of(ticker, owned, at)))  # fmt: skip
    return found


def rolled(units: dict[str, float], fills: Sequence[RollFill], end: datetime,
           contracts: Contracts) -> list[Trade]:  # fmt: skip
    """The sale and the purchase of each roll of a period, with their costs.

    Args:
        units: Each ticker's units held. A roll keeps the position's value, so this sets the
            units of the new contract from the two contracts' prices.
        fills: The period's rolls (``rolls.roll_fills``).
        end: The period's end. The new contract is the one after every roll up to it.
        contracts: The contract that each position is in. This moves each rolled position on.

    Returns:
        Two trades for each roll. A roll at a price that isn't above 0, or of no units, gives
        none, so its cost isn't deducted. Its units stay in the old contract, whose gain the
        next roll or sale realises.
    """
    found: list[Trade] = []
    for roll in fills:
        (old, new), held = roll.prices, units.get(roll.ticker)
        if old <= 0 or new <= 0 or not held:
            continue
        units[roll.ticker] = entered = held * old / new
        day, leaving = roll.at.date(), contracts.of(roll.ticker, held, roll.at)
        contracts.held[roll.ticker] = entering = contracts.current(roll.ticker, end)
        leave, enter = roll.costs
        found += [Trade(roll.ticker, day, -held, old, leave, contract=leaving),
                  Trade(roll.ticker, day, entered, new, enter, contract=entering)]  # fmt: skip
    return found
