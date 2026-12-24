"""The price and the implied volatility of an American option (#4127).

The price comes from a binomial tree with the probabilities of Leisen and Reimer (1996). With an
odd number of steps, its error falls smoothly as the steps grow, so a small tree is enough. Cash
dividends are escrowed: the stock's price less their present value moves on the tree, and each
node adds back the dividends still to come before it tests early exercise.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

STEPS = 101  # odd, as the Leisen-Reimer probabilities need
# The least probability of a step. At a tiny volatility, a probability rounds to 0 or 1, and the
# tree would divide by zero. At this limit both steps grow at the riskless rate, as they should.
LEAST = 1e-9
LOW_VOL, HIGH_VOL = 0.01, 5.0  # the volatilities that the search covers


@dataclass(frozen=True)
class Option:
    """An American option on a stock, with what its price needs besides the volatility."""

    call: bool  # True for a call, False for a put
    spot: float  # the stock's price
    strike: float
    years: float  # the time to expiry
    rate: float  # the riskless rate, compounded continuously
    dividends: tuple[tuple[float, float], ...] = ()  # (years to the ex-date, cash a share)


def _probability(z: float, steps: int) -> float:
    """The Peizer-Pratt inversion: the binomial probability that matches a normal one.

    Args:
        z: The normal variable, ``d1`` or ``d2`` of Black and Scholes.
        steps: The tree's steps, an odd number.

    Returns:
        The probability of an up step, at least :data:`LEAST` from 0 and from 1.
    """
    ratio = z / (steps + 1 / 3 + 0.1 / (steps + 1))
    root = math.sqrt(0.25 - 0.25 * math.exp(-ratio * ratio * (steps + 1 / 6)))
    return 0.5 + math.copysign(min(root, 0.5 - LEAST), z)


def price(option: Option, vol: float) -> float:
    """The option's value at one volatility.

    Args:
        option: The option.
        vol: The volatility a year, as a fraction.

    Returns:
        The value, at least what exercise at once pays.
    """
    step = option.years / STEPS
    sign = 1.0 if option.call else -1.0
    # escrow[i]: the value at step i of the dividends from step i to the expiry
    escrow = [
        sum(
            cash * math.exp(-option.rate * (at - i * step))
            for at, cash in option.dividends
            if i * step < at <= option.years
        )
        for i in range(STEPS + 1)
    ]
    stock = option.spot - escrow[0]
    spread = vol * math.sqrt(option.years)
    d1 = (math.log(stock / option.strike) + option.rate * option.years) / spread + spread / 2
    up_stock, up = _probability(d1, STEPS), _probability(d1 - spread, STEPS)
    growth = math.exp(option.rate * step)
    rise = growth * up_stock / up
    fall = growth * (1.0 - up_stock) / (1.0 - up)
    ups = np.arange(STEPS + 1)
    rises, falls = rise**ups, stock * fall**ups
    values = np.maximum(sign * (rises * falls[::-1] - option.strike), 0.0)
    for i in range(STEPS - 1, -1, -1):
        held = (up * values[1:] + (1.0 - up) * values[:-1]) / growth
        nodes = rises[: i + 1] * falls[i::-1] + escrow[i]
        values = np.maximum(held, sign * (nodes - option.strike))
    return float(values[0])


def implied_vol(option: Option, value: float) -> float | None:
    """The volatility at which the option is worth ``value``, by Brent's method.

    Args:
        option: The option.
        value: Its price in the market.

    Returns:
        The volatility, or None when no volatility from :data:`LOW_VOL` to :data:`HIGH_VOL`
        gives the price. A price at or below the exercise value is one example.
    """
    if not price(option, LOW_VOL) < value < price(option, HIGH_VOL):
        return None
    return float(brentq(lambda vol: price(option, vol) - value, LOW_VOL, HIGH_VOL))


def vega(option: Option, vol: float) -> float:
    """How much the option's value rises for a volatility higher by 1.00.

    Args:
        option: The option.
        vol: The volatility at which to measure it.

    Returns:
        The slope between one volatility point below ``vol`` and one above.
    """
    width = min(0.01, vol / 2)
    return (price(option, vol + width) - price(option, vol - width)) / (2 * width)
