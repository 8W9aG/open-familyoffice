"""One backtest's results, as :func:`harness.simulate` gives them.

It was in :mod:`harness`, moved out so that the harness stays under its line limit (#1069).
:mod:`harness` imports it again, so ``harness.Run`` still names it. It imports
:func:`spells` again too.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date

from open_familyoffice.costs.dividend_tax import Dividend
from open_familyoffice.costs.matching import Trade


@dataclass(frozen=True)
class Run:
    """One backtest's results.

    Attributes:
        times: The end time of each period, as ISO 8601 times.
        returns: Each period's return, net of costs.
        turnover: The mean of each rebalance's summed absolute weight changes.
        costs: The total cost, in currency.
        trades: Every fill, in currency.
        short: Whether it ever held a short position, which puts the tax out of scope.
        held: The weights held over each period (#219).
        bills: The bill return of each period, which idle cash earned, or none when no
            rate was known (#461).
        financing: The total margin spread and borrow fees, in currency (#554).
        max_fill_share: The largest fill's share of its bar's volume (#383).
        capped: The fills cut to :data:`stress.PARTICIPATION` of their bar's volume.
        unvolumed: The fills at a bar with no volume, which no cap could limit.
        dividends: The dividends received on long positions, each at its pay day (#432).
        unfilled: The maker orders that didn't fill because the next bar didn't trade
            through (#439).
        touched: The unfilled maker orders that touched the limit without trading through.
        ruined: The end time of the period that lost all the capital, or None (#1069).
        bill_gaps: The periods with no known bill rate: those before the first known rate,
            then those after it (#1190).
        drags: Each period's trading costs in return units: its return before those costs
            minus its net return (#1873). Each is a share of that period's capital, so,
            unlike ``costs``, it doesn't grow with the wealth.
        marks: Each fund's close on the day before it became an HMRC reporting fund, by the
            fund and that day, for the UK's deemed-disposal election (#2915).
        unimpacted: The fills that paid no price impact because their ticker had no volume or
            too few closes before the fill's day (``impact.Impact.missing``, #699).
        resized: The trades that the tax needs beside the fills: the units given up for the
            costs, and each roll's sale and purchase (``fees.ledger``, #4000).
        cuts: Each ticker that the volume cap cut, with its count of ``capped`` fills, in
            the tickers' order (#4191).
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    turnover: float
    costs: float
    trades: tuple[Trade, ...]
    short: bool
    held: tuple[dict[str, float], ...] = ()
    bills: tuple[float, ...] = ()
    financing: float = 0.0
    max_fill_share: float = 0.0
    capped: int = 0
    unvolumed: int = 0
    dividends: tuple[Dividend, ...] = ()
    unfilled: int = 0
    touched: int = 0
    ruined: str | None = None
    bill_gaps: tuple[int, int] = (0, 0)
    drags: tuple[float, ...] = ()
    marks: Mapping[tuple[str, date], float] = field(default_factory=dict)
    unimpacted: int = 0
    resized: tuple[Trade, ...] = ()
    cuts: tuple[tuple[str, int], ...] = ()

    @property
    def taxed(self) -> tuple[Trade, ...]:
        """Every trade that the tax reads: the fills, then the resized units and the rolls."""
        return self.trades + self.resized


def spells(held: Sequence[Mapping[str, float]]) -> tuple[tuple[int, int], ...]:
    """Each spell in the market of a run: its first and last period that holds a position (#2757).

    A period holds a position when its gross exposure is above 0. The time in market counts
    the same periods (#1057).

    Args:
        held: The weights held over each period.

    Returns:
        Each spell's first and last period, as indexes into ``held``, in time order.

    Examples:
        >>> spells([{}, {"A": 0.5}, {"A": -1.0}, {}, {"B": 1.0}])
        ((1, 2), (4, 4))
    """
    found, first = [], None
    for i, h in enumerate(held):
        inside = sum(abs(w) for w in h.values()) > 0
        if inside and first is None:
            first = i
        elif not inside and first is not None:
            found.append((first, i - 1))
            first = None
    if first is not None:  # still held at the end
        found.append((first, len(held) - 1))
    return tuple(found)
