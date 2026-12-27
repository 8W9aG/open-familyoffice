"""The UK's taxes on a let home and on a fund, at the rates of each date since 1995 (#1714).

:mod:`open_familyoffice.costs.tax` has the rules of one year. This module has the history,
because the question is what a home did return after the tax of its time. The taxpayer is the
same: an individual who pays the higher rate of income tax, 40% at each date. The yearly
allowance for gains is used elsewhere. A company pays the main rate of corporation tax.

A month is a number, with January 1995 as 0, and its rates are those of its 15th.

**Buying.** Stamp duty, or stamp duty land tax from December 2003. Until 3 December 2014 one
rate applied to the whole price. Since then each part of the price has its own rate. A buyer
who owns another home pays a surcharge from April 2016. In Wales, land transaction tax took its
place in April 2018, and its higher rates include the surcharge.

**Letting.** Income tax on the rent less the costs. From April 2017 to April 2020, mortgage
interest stopped being a cost (Section 24). It gives a credit at the basic rate instead.

**Selling.** Capital gains tax. For a sale before April 2008, inflation to April 1998 and then
taper relief made the gain smaller, and the rest was taxed as income.

Sources, read on 2026-12-28:

- HMRC's table TA.9 of stamp duty,
  https://assets.publishing.service.gov.uk/media/5a75ae0540f0b67f59fcec4b/Stamp1.pdf
- Each later period of stamp duty land tax,
  https://www.gov.uk/government/publications/rates-and-allowances-stamp-duty-land-tax
- https://www.gov.wales/land-transaction-tax-rates-and-bands
- https://www.gov.uk/guidance/changes-to-tax-relief-for-residential-landlords-how-its-worked-out-including-case-studies
- https://www.gov.uk/government/publications/rates-and-allowances-capital-gains-tax/capital-gains-tax-rates-and-annual-tax-free-allowances
- Taper relief: https://www.legislation.gov.uk/ukpga/1992/12/section/2A/2007-04-06
- Corporation tax: https://www.gov.uk/hmrc-internal-manuals/company-taxation-manual/ctm01750
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from typing import Any

import numpy as np
import numpy.typing as npt

Floats = npt.NDArray[np.float64]
Months = npt.NDArray[np.int64]
Bands = tuple[tuple[float, float], ...]  # the price above which each rate applies, and the rate

FIRST = 1995  # month 0 is January of this year
APRIL = 3  # the place of April in a year, when the tax year starts
INCOME, BASIC = 0.40, 0.20  # the higher rate, and the rate of the credit for interest
SMALLEST = 40_000  # a cheaper home pays no surcharge
WALES = date(2018, 4, 1)  # when land transaction tax began

# Until 2014: the rate of the band that the price is in applies to all of the price.
WHOLE: tuple[tuple[date, Bands], ...] = (
    (date(1993, 3, 16), ((60_000, 0.01),)),
    (date(1997, 7, 8), ((60_000, 0.01), (250_000, 0.015), (500_000, 0.02))),
    (date(1998, 3, 24), ((60_000, 0.01), (250_000, 0.02), (500_000, 0.03))),
    (date(1999, 3, 16), ((60_000, 0.01), (250_000, 0.025), (500_000, 0.035))),
    (date(2000, 3, 28), ((60_000, 0.01), (250_000, 0.03), (500_000, 0.04))),
    (date(2005, 3, 17), ((120_000, 0.01), (250_000, 0.03), (500_000, 0.04))),
    (date(2006, 3, 23), ((125_000, 0.01), (250_000, 0.03), (500_000, 0.04))),
    (date(2008, 9, 3), ((175_000, 0.01), (250_000, 0.03), (500_000, 0.04))),
    (date(2010, 1, 1), ((125_000, 0.01), (250_000, 0.03), (500_000, 0.04))),
    (date(2011, 4, 6), ((125_000, 0.01), (250_000, 0.03), (500_000, 0.04), (1e6, 0.05))),
    (date(2012, 3, 22),
     ((125_000, 0.01), (250_000, 0.03), (500_000, 0.04), (1e6, 0.05), (2e6, 0.07))),
)  # fmt: skip
# Since 2014: each rate applies to the part of the price above its threshold.
_TOP: Bands = ((925_000, 0.10), (1.5e6, 0.12))
_USUAL: Bands = ((125_000, 0.02), (250_000, 0.05), *_TOP)
PARTS: tuple[tuple[date, Bands], ...] = (
    (date(2014, 12, 4), _USUAL),
    (date(2020, 7, 8), ((500_000, 0.05), *_TOP)),
    (date(2021, 7, 1), ((250_000, 0.05), *_TOP)),
    (date(2021, 10, 1), _USUAL),
    (date(2022, 9, 23), ((250_000, 0.05), *_TOP)),
    (date(2025, 4, 1), _USUAL),
)
SURCHARGE = ((date(1993, 3, 16), 0.0), (date(2016, 4, 1), 0.03), (date(2024, 10, 31), 0.05))
_WELSH = (0, 180_000, 250_000, 400_000, 750_000, 1.5e6)
WELSH: tuple[tuple[date, Bands], ...] = (
    (WALES, tuple(zip(_WELSH, (0.03, 0.065, 0.08, 0.105, 0.13, 0.15), strict=True))),
    (date(2020, 12, 22), tuple(zip(_WELSH, (0.04, 0.075, 0.09, 0.115, 0.14, 0.16), strict=True))),
    (date(2024, 12, 11), tuple(zip(_WELSH, (0.05, 0.085, 0.10, 0.125, 0.15, 0.17), strict=True))),
)

Rates = tuple[tuple[date, float], ...]
START = date(1993, 1, 1)
# The part of the mortgage interest that is still a cost, not a credit.
INTEREST: Rates = ((START, 1.0), (date(2017, 4, 6), 0.75), (date(2018, 4, 6), 0.5),
                   (date(2019, 4, 6), 0.25), (date(2020, 4, 6), 0.0))  # fmt: skip
HOME: Rates = ((START, INCOME), (date(2008, 4, 6), 0.18), (date(2010, 6, 23), 0.28),
               (date(2024, 4, 6), 0.24))  # fmt: skip
FUND: Rates = ((START, INCOME), (date(2008, 4, 6), 0.18), (date(2010, 6, 23), 0.28),
               (date(2016, 4, 6), 0.20), (date(2024, 10, 30), 0.24))  # fmt: skip
# On the dividend that is paid out. Until 2016 a tax credit came with it.
DIVIDEND: Rates = ((START, 0.25), (date(2016, 4, 6), 0.325), (date(2022, 4, 6), 0.3375),
                   (date(2026, 4, 6), 0.3575))  # fmt: skip
COMPANY: Rates = (
    (START, 0.33), (date(1997, 4, 1), 0.31), (date(1999, 4, 1), 0.30), (date(2008, 4, 1), 0.28),
    (date(2011, 4, 1), 0.26), (date(2012, 4, 1), 0.24), (date(2013, 4, 1), 0.23),
    (date(2014, 4, 1), 0.21), (date(2015, 4, 1), 0.20), (date(2017, 4, 1), 0.19),
    (date(2023, 4, 1), 0.25))  # fmt: skip


def day(month: int) -> date:
    """The 15th of a month.

    Args:
        month: The months since January 1995.

    Returns:
        The date.

    Examples:
        >>> day(39)
        datetime.date(1998, 4, 15)
    """
    return date(FIRST + month // 12, month % 12 + 1, 15)


def number(when: date) -> int:
    """The number of a date's month.

    Args:
        when: The date.

    Returns:
        The months since January 1995.

    Examples:
        >>> number(date(1998, 4, 6))
        39
    """
    return (when.year - FIRST) * 12 + when.month - 1


FROZEN = number(date(1998, 4, 6))  # inflation after this gives an individual no relief
TAPERED = number(date(2008, 4, 6))  # sales from this month have no taper relief
COMPANY_FROZEN = number(date(2017, 12, 31))  # inflation after this gives a company no relief


def in_force(table: Sequence[tuple[date, Any]], when: date) -> Any:
    """The entry of a dated table that holds on a date.

    Args:
        table: Each entry with its first date, oldest first.
        when: The date, on or after the first one.

    Returns:
        The entry.

    Examples:
        >>> in_force(HOME, date(2024, 4, 5)), in_force(HOME, date(2024, 4, 6))
        (0.28, 0.24)
    """
    return [entry for first, entry in table if first <= when][-1]


def monthly(table: Rates, months: int) -> Floats:
    """A rate for each month.

    Args:
        table: The rates, with their first dates.
        months: How many months.

    Returns:
        The rate on the 15th of each month, from January 1995.

    Examples:
        >>> monthly(HOME, 200)[[158, 159, 185, 186]].tolist()
        [0.4, 0.18, 0.18, 0.28]
    """
    return np.array([in_force(table, day(m)) for m in range(months)])


def _parts(price: Floats, bands: Bands) -> Floats:
    """A duty with a rate for each part of the price.

    Args:
        price: The prices.
        bands: Each threshold, and the rate from there to the next one.

    Returns:
        The duty.
    """
    total, before = np.zeros_like(price), 0.0
    for above, rate in bands:
        total += np.maximum(price - above, 0) * (rate - before)
        before = rate
    return total


def stamp_duty(price: Floats, when: date, wales: bool = False) -> Floats:
    """The duty on a home that is bought to let.

    Args:
        price: The prices.
        when: The date of the purchase.
        wales: Whether the homes are in Wales.

    Returns:
        The duty, with the surcharge for a buyer who owns another home.

    Examples:
        >>> stamp_duty(np.array([250_000.0, 250_001.0]), date(2014, 12, 3)).round().tolist()
        [2500.0, 7500.0]
        >>> stamp_duty(np.array([295_000.0]), date(2016, 3, 31)).round().tolist()
        [4750.0]
        >>> stamp_duty(np.array([295_000.0]), date(2016, 4, 1)).round().tolist()
        [13600.0]
        >>> stamp_duty(np.array([260_000.0]), date(2024, 12, 11), wales=True).round().tolist()
        [15950.0]
    """
    if when < PARTS[0][0]:
        bands = in_force(WHOLE, when)
        rate = np.zeros_like(price)
        for above, one in bands:
            rate = np.where(price > above, one, rate)
        return price * rate
    extra = price >= SMALLEST
    if wales and when >= WALES:
        return np.where(extra, _parts(price, in_force(WELSH, when)), 0.0)
    duty: Floats = _parts(price, in_force(PARTS, when)) + price * extra * in_force(SURCHARGE, when)
    return duty


def gains_tax(cost: Floats, proceeds: Floats, bought: Months, sold: Months, rate: Floats,
              prices: Floats, company: bool = False) -> Floats:  # fmt: skip
    """The tax on the gain of a sale. A loss gives no relief.

    Args:
        cost: What was paid, with the costs of buying.
        proceeds: What the sale gave, after the costs of selling.
        bought: The month of each purchase.
        sold: The month of each sale.
        rate: The rate of each month (:func:`monthly`).
        prices: The retail prices index of each month, at least to the freeze.
        company: Whether a company sells. It has no taper relief, and its relief for inflation
            ran until December 2017.

    Returns:
        The tax.
    """
    frozen = COMPANY_FROZEN if company else FROZEN
    grown = prices[np.minimum(sold, frozen)] / prices[np.minimum(bought, frozen)]
    inflation = np.maximum(grown - 1, 0)
    gain = np.maximum(proceeds - cost, 0)
    eased = np.maximum(gain - cost * inflation, 0)
    if company:
        return eased * rate[sold]
    # Each whole year from April 1998 counts, and one more for a home held before then. So
    # there are at most 10 until the relief ends, and the relief is at most 40%.
    years = (sold - np.maximum(bought, FROZEN)) // 12 + (bought < FROZEN)
    eased = eased * (1 - 0.05 * np.maximum(years - 2, 0))
    return np.where(sold < TAPERED, eased, gain) * rate[sold]
