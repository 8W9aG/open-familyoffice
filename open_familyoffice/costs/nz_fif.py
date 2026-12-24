"""New Zealand's foreign investment fund (FIF) rules for a portfolio of foreign shares (#253).

:func:`open_familyoffice.costs.tax.after_tax` taxes a New Zealand strategy on revenue account.
Foreign shares that cost an individual more than :data:`THRESHOLD` on any day of the year
are under the FIF rules instead. These tax the portfolio's market value, not its trades.
The rules are those of Inland Revenue's guide IR461, April 2026 (:data:`SOURCE`).

- **Fair dividend rate (FDR):** 5% of the opening market value. A quick-sale adjustment adds
  to it for shares bought and sold in the same year (:func:`quick_sale`).
- **Comparative value (CV):** (closing value + gains) − (opening value + costs).
- **The choice:** an individual may return the lower of the two each year. Then "a loss on
  the total portfolio is reduced to zero".
- **The threshold:** no FIF income while the total cost is "equal to or less than $50,000 at
  all times in the year". Above it, "the first $50,000 is not exempt".
- **ASX shares:** a company listed on the ASX, resident in Australia, with a franking account
  and not stapled, is exempt. Its dividends are taxed as usual, which this leaves out.

A bill would change the FIF rules. It is the Taxation (Annual Rates for 2026–27, FBT
Simplification, Foreign Investment Funds, and Remedial Measures) Bill of 10 September 2026.
It was in select committee on 12 October 2026, so the threshold stays.

Left out: the cost method, the deemed rate of return, the revenue account method (for
unlisted shares of new residents), and foreign tax credits.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from open_familyoffice.costs.tax import REGIMES, Profile, Result

FDR = 0.05  # the fair dividend rate, on the opening market value
THRESHOLD = 50_000.0  # NZD: the total cost at or below which no FIF income arises
SOURCE = (
    "https://www.ird.govt.nz/-/media/project/ir/home/documents/forms-and-guides/"
    "ir400---ir499/ir461/ir461.pdf"
)


@dataclass(frozen=True)
class Holding:
    """One foreign share's year, in NZD.

    Attributes:
        asset: The share's id.
        opening: Its market value at the start of the income year.
        closing: Its market value at the end of the income year.
        costs: What was paid to buy it in the year, with foreign income tax paid on it.
        gains: What it paid in the year: sale proceeds, dividends and foreign tax credits.
        quick_sale: Its quick-sale adjustment (:func:`quick_sale`), 0 when none.
        asx_exempt: Whether the ASX exemption applies, which leaves it out.
    """

    asset: str
    opening: float
    closing: float
    costs: float = 0.0
    gains: float = 0.0
    quick_sale: float = 0.0
    asx_exempt: bool = False


def quick_sale(opening: float, moves: Sequence[tuple[float, float]]) -> float:
    """The quick-sale adjustment of one share: the lesser of the peak amount and the gain.

    The peak amount is 5% × the peak holding differential × the average cost of the year's
    purchases. The differential is the lesser of the greatest holding less the opening one,
    and the greatest holding less the closing one. The actual gain counts each disposal "to
    the extent that it follows acquisitions made earlier in the income year".

    Args:
        opening: The units held at the start of the year.
        moves: The year's buys and sells in date order, each (units, amount): units positive
            for a buy, with its cost, and negative for a sell, with its proceeds.

    Returns:
        The adjustment, never below 0. It is 0 when the year has no buy followed by a sell.

    Raises:
        ValueError: A move has no units, a negative or non-finite amount, or sells more
            than is held.

    Examples:
        >>> quick_sale(10_000, [(5_000, 110_000), (-4_000, 100_000), (2_000, 44_000)])
        2200.0
    """
    held, peak, bought, paid, earlier, gain = opening, opening, 0.0, 0.0, 0.0, 0.0
    sells: list[tuple[float, float, float]] = []  # units, proceeds, units bought before it
    for units, amount in moves:
        if units == 0 or not math.isfinite(units) or not math.isfinite(amount) or amount < 0:
            raise ValueError(f"a move needs units and a finite amount not below 0: {units}")
        held += units
        if held < 0:
            raise ValueError(f"the sell of {-units} units is more than is held")
        peak = max(peak, held)
        if units > 0:
            bought, paid = bought + units, paid + amount
        else:
            sells.append((-units, amount, bought))
    if not bought:
        return 0.0
    average = paid / bought
    for units, proceeds, before in sells:
        # Only the units that this year's earlier buys cover are a quick sale.
        quick = min(units, max(before - earlier, 0.0))
        earlier += quick
        gain += proceeds * quick / units - quick * average
    differential = min(peak - opening, peak - held)
    return max(min(FDR * differential * average, gain), 0.0)


def fif_income(holdings: Sequence[Holding], peak_cost: float) -> tuple[float, str]:
    """The year's FIF income: the lower of FDR and CV, never below 0.

    Args:
        holdings: The year's foreign shares.
        peak_cost: The greatest total cost of the shares on any day of the year.

    Returns:
        The income and its method: "FDR", "CV", or "exempt" at or below :data:`THRESHOLD`.

    Raises:
        ValueError: The peak cost, or a holding's value, is negative or not finite.
    """
    values = [peak_cost] + [
        x for h in holdings for x in (h.opening, h.closing, h.costs, h.gains, h.quick_sale)
    ]
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("FIF values must be finite and not below 0")
    if peak_cost <= THRESHOLD:
        return 0.0, "exempt"
    held = [h for h in holdings if not h.asx_exempt]
    fdr = sum(FDR * h.opening + h.quick_sale for h in held)
    cv = max(sum(h.closing + h.gains - h.opening - h.costs for h in held), 0.0)
    return (cv, "CV") if cv < fdr else (fdr, "FDR")


def after_fif(holdings: Sequence[Holding], peak_cost: float, year: date, *,
              profile: Profile | None = None) -> Result:  # fmt: skip
    """One tax year's FIF tax, at the taxpayer's marginal rate.

    Args:
        holdings: The year's foreign shares.
        peak_cost: The greatest total cost of the shares on any day of the year.
        year: Any day in the tax year.
        profile: The taxpayer, by default New Zealand's.

    Returns:
        The result. Its pretax is the portfolio's CV return, before the floor at 0.
    """
    rules = REGIMES["nz"]
    income, method = fif_income(holdings, peak_cost)
    pretax = sum(h.closing + h.gains - h.opening - h.costs for h in holdings)
    notes = (
        f"FIF income by {method} (IR461, April 2026: {SOURCE}).",
        "ASX-exempt shares' dividends, and foreign tax credits, are left out.",
    )
    return Result("nz", rules.year_of(year), pretax, income * (profile or rules.profile).income,
                  0.0, notes)  # fmt: skip
