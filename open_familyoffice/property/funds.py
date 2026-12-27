"""What the same money has become in a fund, or in cash, after its own costs and tax (#1714).

The payouts of each month are taxed and bought back in. The gain is taxed at the end. The
taxpayer is the one of :mod:`open_familyoffice.property.taxes`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from open_familyoffice.property import taxes
from open_familyoffice.property.taxes import Floats, Months


@dataclass(frozen=True)
class Fund:
    """One thing to hold.

    Attributes:
        growth: The change of its price in each month, as a fraction.
        payout: What it pays in each month, as a fraction of its price before the month.
        interest: Whether the payout is taxed as interest, and not as a dividend.
        exempt: Whether its gain is free of tax, as a UK government bond's is.
        cost: What one purchase or sale costs, as a fraction.
        fee: The fund's yearly fee that the prices don't have yet.
    """

    growth: Floats
    payout: Floats
    interest: bool = False
    exempt: bool = False
    cost: float = 0.001
    fee: float = 0.0


def hold(fund: Fund, bought: Months, months: int, prices: Floats) -> Floats:
    """What one pound becomes for each purchase.

    Args:
        fund: The fund. Month ``m`` of its paths is the change from month ``m - 1``.
        bought: The month of each purchase.
        months: How long each one is held.
        prices: The retail prices index, for the relief of gains.

    Returns:
        The multiple of the money, after the costs and the tax. It is not a number where the
        fund has no data for the whole time.
    """
    span = len(fund.growth)
    rate = (np.full(span, taxes.INCOME) if fund.interest
            else taxes.monthly(taxes.DIVIDEND, span))  # fmt: skip
    value = np.full(len(bought), 1 - fund.cost)
    cost = np.ones(len(bought))
    for n in range(1, months + 1):
        month = bought + n
        paid = value * fund.payout[month] * (1 - rate[month])
        value = value * (1 + fund.growth[month] - fund.fee / 12) + paid
        cost = cost + paid
    value = value * (1 - fund.cost)
    if fund.exempt:
        return value
    gains = taxes.monthly(taxes.FUND, span)
    return value - taxes.gains_tax(cost, value, bought, bought + months, gains, prices)
