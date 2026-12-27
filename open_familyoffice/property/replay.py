"""What a buyer has after buying a home, letting it and selling it (#1714).

:func:`replay` takes many homes at once and goes month by month. Each home belongs to a cell,
a region and a type, with one path of prices and one of rents.

- **Buy.** The buyer pays the price less the loan, the stamp duty, the legal and survey costs
  and the loan's fee.
- **Let.** The rent starts at the cell's rent as a share of its average price, times the
  home's price. It then follows the cell's rents. Empty months, the agent, repairs, insurance
  and a flat's service charge come off it. The loan is interest only, and its rate is fixed
  again every two years.
- **Value.** The home moves with the cell's index. What its own sale price adds to the index
  comes in evenly over the months.
- **Tax.** The tax on a tax year's rent is paid in the April after it. A loss carries forward.
- **Sell.** The tenant leaves :attr:`Terms.delay` months before the money arrives, so those
  months pay no rent. The sale pays the estate agent, the lawyer, the loan and the gains tax.

The rent that is left each month goes into an account that earns the bill rate after tax. The
account can go below zero. The buyer then adds the money, which costs the same rate. So the
result is one sum at the end for one sum at the start, and a fund can be compared with it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from open_familyoffice.property import taxes
from open_familyoffice.property.taxes import Floats, Months

REFIX = 24  # the months for which a mortgage rate is fixed


@dataclass(frozen=True)
class Market:
    """The paths that the homes follow. Each cell has one row, and each month one column.

    Attributes:
        index: The price index.
        average: The average price in pounds, which turns a rent into a yield.
        rent: The rent of the average let home, in pounds a month.
        wales: Whether each cell is in Wales.
        flat: Whether each cell has flats.
        mortgage: The quoted mortgage rate of each month, as a yearly fraction.
        bills: The rate on cash of each month, as a yearly fraction.
        prices: The retail prices index of each month, for the relief of gains.
    """

    index: Floats
    average: Floats
    rent: Floats
    wales: npt.NDArray[np.bool_]
    flat: npt.NDArray[np.bool_]
    mortgage: Floats
    bills: Floats
    prices: Floats


@dataclass(frozen=True)
class Homes:
    """The homes that are bought.

    Attributes:
        cell: The row of each home in the market's paths.
        bought: The month of each purchase.
        sold: The month in which each sale's money arrives.
        price: What each home cost.
        sale: What each home was sold for.
    """

    cell: Months
    bought: Months
    sold: Months
    price: Floats
    sale: Floats


@dataclass(frozen=True)
class Terms:
    """What the owner pays, fixed before the study. Each cost is a share of the price or rent.

    Attributes:
        loan: The part of the price that is borrowed.
        company: Whether a company owns the home. The money stays in it.
        empty: The part of the time with no tenant.
        agent: The letting agent's part of the rent: 12% and VAT.
        upkeep: The repairs of a house in a year, as a part of its value.
        flat_upkeep: The repairs inside a flat in a year.
        service: A flat's service charge and ground rent in a year, as a part of its value.
        insurance: A house's insurance in a year. A flat's is in the service charge.
        buying: The lawyer and the survey, as a part of the price.
        selling: The estate agent (1.5% and VAT) and the lawyer, as a part of the sale price.
        fee: The loan's fee each time that its rate is fixed, as a part of the loan.
        margin: What a loan to a landlord costs above the quoted rate, in a year.
        delay: The months without a tenant before the sale's money arrives.
    """

    loan: float = 0.0
    company: bool = False
    empty: float = 1 / 12
    agent: float = 0.144
    upkeep: float = 0.01
    flat_upkeep: float = 0.005
    service: float = 0.01
    insurance: float = 0.0015
    buying: float = 0.01
    selling: float = 0.023
    fee: float = 0.005
    margin: float = 0.006
    delay: int = 4


@dataclass(frozen=True)
class Outcome:
    """What became of each purchase, in pounds.

    Attributes:
        paid: What the buyer paid at the start.
        final: What the buyer has at the end, after every cost and tax. It can be below zero.
        years: How long each home was held.
        duty: The stamp duty.
        rent: The rent received, before the costs.
        costs: The costs of letting.
        interest: The interest and the later fees of the loan.
        income_tax: The tax on the rent.
        gains_tax: The tax on the sale.
    """

    paid: Floats
    final: Floats
    years: Floats
    duty: Floats
    rent: Floats
    costs: Floats
    interest: Floats
    income_tax: Floats
    gains_tax: Floats

    @property
    def yearly(self) -> Floats:
        """The yearly return: -1 when nothing is left."""
        return np.maximum(self.final / self.paid, 0) ** (1 / self.years) - 1


class _Tax:
    """The tax on the rent, with the losses and the credits that carry forward."""

    def __init__(self, count: int, months: int, company: bool) -> None:
        """Start with no profit.

        Args:
            count: How many homes.
            months: How many months the market has.
            company: Whether a company owns them.
        """
        self.company = company
        self.deductible = taxes.monthly(taxes.INTEREST, months)
        self.rate = (taxes.monthly(taxes.COMPANY, months) if company
                     else np.full(months, taxes.INCOME))  # fmt: skip
        self.profit, self.interest = np.zeros(count), np.zeros(count)
        self.lost, self.credit = np.zeros(count), np.zeros(count)

    def settle(self, due: Months, month: Months) -> Floats:
        """Close the tax year of some homes.

        Args:
            due: The homes.
            month: A month of each home's tax year.

        Returns:
            Each one's tax.
        """
        share = np.ones(len(due)) if self.company else self.deductible[month]
        net = self.profit[due] - share * self.interest[due] - self.lost[due]
        taxed = np.maximum(net, 0)
        waiting = self.credit[due] + (1 - share) * self.interest[due]
        used = np.minimum(waiting, taxed)
        self.lost[due], self.credit[due] = np.maximum(-net, 0), waiting - used
        self.profit[due] = self.interest[due] = 0
        due_now: Floats = taxed * self.rate[month] - used * taxes.BASIC
        return due_now


def _duty(price: Floats, bought: Months, wales: npt.NDArray[np.bool_]) -> Floats:
    """The stamp duty of each home.

    Args:
        price: What each home cost.
        bought: The month of each purchase.
        wales: Whether each home is in Wales.

    Returns:
        The duty.
    """
    out = np.zeros(len(price))
    for month in np.unique(bought):
        for welsh in (False, True):
            own = (bought == month) & (wales == welsh)
            out[own] = taxes.stamp_duty(price[own], taxes.day(int(month)), welsh)
    return out


def replay(  # long-function: one loop over the months, with the accounts that it keeps
    market: Market, homes: Homes, terms: Terms
) -> Outcome:
    """Buy, let and sell each home.

    Args:
        market: The paths of prices, rents and rates.
        homes: The homes, each sold at least a month after its purchase.
        terms: What the owner pays.

    Returns:
        What became of each one.
    """
    order = np.argsort(homes.bought - homes.sold)  # the longest first
    cell, bought, sold = homes.cell[order], homes.bought[order], homes.sold[order]
    price, sale = homes.price[order], homes.sale[order]
    held, months = sold - bought, len(market.bills)
    # How much each home beat its index by, as a log, for each month that it was held.
    own = np.log(sale / price * market.index[cell, bought] / market.index[cell, sold]) / held
    base = price / market.index[cell, bought]
    let = price / market.average[cell, bought]
    flat = market.flat[cell]
    keep = np.where(flat, terms.flat_upkeep + terms.service, terms.upkeep + terms.insurance) / 12
    lent = price * terms.loan
    duty = _duty(price, bought, market.wales[cell])
    cost = price * (1 + terms.buying) + duty
    paid = cost - lent + lent * terms.fee
    tax = _Tax(len(price), months, terms.company)
    tax.interest += lent * terms.fee
    kept = 1 + market.bills / 12 * (1 - tax.rate)
    account, fixed = np.zeros(len(price)), np.zeros(len(price))
    rents, costs, interests, income_tax = (np.zeros(len(price)) for _ in range(4))
    for n in np.arange(held.max()) + 1:
        i = np.arange(int(np.searchsorted(-held, -n, side="right")))  # the homes still held
        month = bought[i] + n
        account[i] *= kept[month]
        if n % REFIX == 1:
            fixed[i] = (market.mortgage[month - 1] + terms.margin) / 12
        april = np.flatnonzero(month % 12 == taxes.APRIL)
        # pragma: no mutate, equivalent: each month of a tax year has the same rates
        due = tax.settle(april, month[april] - 1)  # pragma: no mutate
        account[april] -= due
        income_tax[april] += due
        rent = let[i] * market.rent[cell[i], month] * (n <= held[i] - terms.delay)
        value = base[i] * market.index[cell[i], month] * np.exp(own[i] * n)
        spent = rent * (terms.empty + (1 - terms.empty) * terms.agent) + value * keep[i]
        interest = lent[i] * fixed[i]
        if n % REFIX == 1 and n > 1:
            interest = interest + lent[i] * terms.fee
        account[i] += rent - spent - interest
        tax.profit[i] += rent - spent
        tax.interest[i] += interest
        rents[i] += rent
        costs[i] += spent
        interests[i] += interest
    last = tax.settle(np.arange(len(price)), sold)
    proceeds = sale * (1 - terms.selling)
    rate = taxes.monthly(taxes.COMPANY if terms.company else taxes.HOME, months)
    gains = taxes.gains_tax(cost, proceeds, bought, sold, rate, market.prices, terms.company)
    final = account - last + proceeds - lent - gains
    back = np.argsort(order)
    return Outcome(*(x[back] for x in (paid, final, held / 12, duty, rents, costs, interests,
                                       income_tax + last, gains)))  # fmt: skip
