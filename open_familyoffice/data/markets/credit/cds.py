"""The price of a credit default swap index, turned into its spread (#1716).

A CDS index pays a fixed coupon, so two parties that agree on another spread settle the difference
with one payment at the start. Investment grade trades are quoted as the spread. High yield trades
are quoted as a price: 100 less the payment, in percent of the notional. :func:`spread_of` gives
the spread that such a price stands for.

The formula is the standard flat one: one default rate for the whole term, one discount rate, and
a fixed recovery. The term's quarterly payments are taken as continuous.

DTCC's investment grade prints give both the spread and the payment, so they test the formula.
For each of 146,000 prints from September 2024 to December 2026, one discount rate makes the two
agree. Its median for a month is between 3.4% and 4.9%, near the five-year swap rate.
:data:`RATE` is one rate in that range. A rate one point away moves a high yield spread by about
4 basis points at a price of 107. The move is smaller when the price is nearer 100.
"""

from __future__ import annotations

import math

RATE = 0.04  # the discount rate, continuously compounded
HIGH_YIELD_COUPON = 0.05  # CDX high yield's coupon, a year
HIGH_YIELD_RECOVERY = 0.30  # the standard recovery for CDX high yield
YEAR = 365.25  # days in a year of the term
ACCRUAL = 365 / 360  # a coupon counts actual days over 360
WIDEST = 1.0  # the widest spread that the search tries: 10,000 basis points
STEPS = 50  # halvings of the search, which leave an error below 1e-14


def annuity(spread: float, years: float, recovery: float, rate: float = RATE) -> float:
    """The value of one unit of spread a year, paid until a default or the end of the term.

    Args:
        spread: The index's spread, as a fraction a year.
        years: The time to the maturity.
        recovery: The share of a defaulted name's notional that is recovered.
        rate: The discount rate.

    Returns:
        The value today, for a notional of 1.

    Examples:
        >>> round(annuity(0.0058, 5.0, 0.40), 2)
        4.49
    """
    decay = rate + spread * ACCRUAL / (1 - recovery)
    return -math.expm1(-decay * years) / decay * ACCRUAL


def spread_of(price: float, years: float, coupon: float = HIGH_YIELD_COUPON,
              recovery: float = HIGH_YIELD_RECOVERY, rate: float = RATE) -> float:  # fmt: skip
    """The spread that a price stands for.

    Args:
        price: The price, in percent of the notional, with no accrued coupon.
        years: The time to the maturity.
        coupon: The index's coupon, as a fraction a year.
        recovery: The share of a defaulted name's notional that is recovered.
        rate: The discount rate.

    Returns:
        The spread, as a fraction a year, from 0 to :data:`WIDEST`.

    Examples:
        >>> round(spread_of(100.0, 5.0), 4)  # at par, the spread is the coupon
        0.05
        >>> round(spread_of(105.55, 5.0), 4)
        0.0363
    """
    payment = 1 - price / 100
    low, high = 0.0, WIDEST
    for _ in range(STEPS):
        middle = (low + high) / 2
        worth = (middle - coupon) * annuity(middle, years, recovery, rate)
        if worth < payment:  # pragma: no mutate, equivalent: a tie moves the result by under 1e-14
            low = middle
        else:
            high = middle
    return high
