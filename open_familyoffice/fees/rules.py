"""The fee rules of the venues in :data:`~open_familyoffice.costs.costs.VENUES` (#9).

A fee rule gives the fee of one fill from its price, its quantity and whether it was a maker
fill. :mod:`open_familyoffice.costs.costs` names each venue's rule, its source and its schedule.
"""

from __future__ import annotations

import math
from collections.abc import Callable

Fee = Callable[[float, float, bool], float]  # (price, quantity, maker) -> the fee in currency


def up_to(amount: float, step: float) -> float:
    """``amount`` rounded up to a whole number of ``step``, such as to the next cent.

    Floating point can put a product a hair above a whole step, such as
    0.07 × 100 × 0.5 × 0.5 = 1.7500000000000002. A tiny tolerance keeps it on that step.

    Args:
        amount: The amount to round.
        step: The step, such as 0.01 for a cent.

    Returns:
        The rounded amount.
    """
    return math.ceil(round(amount / step, 9)) * step


def ibkr_fixed(price: float, quantity: float, _maker: bool) -> float:
    """IBKR Pro Fixed: USD 0.005 a share, at least USD 1.00 an order, at most 1% of its value.

    The Fixed plan includes the exchange and regulatory fees, and maker fills pay the same.

    Args:
        price: The price of one unit.
        quantity: The units filled.
        _maker: Whether the fill rested on the book.

    Returns:
        The fee in USD.
    """
    return min(max(0.005 * quantity, 1.00), 0.01 * price * quantity)


def kalshi(price: float, quantity: float, maker: bool) -> float:
    """Kalshi: 0.07 × C × P × (1 − P) for a taker, 0.0175 for a maker, rounded up to a cent.

    P is the price in dollars and C the number of contracts. Non-direct members' balances
    align to $0.01, so the fee rounds up to the cent.

    Args:
        price: The price of one unit.
        quantity: The units filled.
        maker: Whether the fill rested on the book.

    Returns:
        The fee in USD, rounded up to the cent.
    """
    rate = 0.0175 if maker else 0.07
    return up_to(rate * quantity * price * (1 - price), 0.01)


def polymarket(rate: float, exponent: float = 1) -> Fee:
    """Polymarket's fee at a market's taker ``rate``: C × rate × (p × (1 − p))^exponent.

    Makers pay no fee. The fee rounds to 5 decimal places, and the smallest charged is
    0.00001 USDC. A market's ``feeSchedule`` on Gamma holds its rate and its exponent, the
    "exponent applied to the price component of the fee curve" (Market Details).

    Args:
        rate: The market's taker rate, such as 0.05 for sports.
        exponent: The exponent of the price component, 1 today and 2 for the crypto
            markets of early 2026.

    Returns:
        The fee rule for a market at that rate.
    """

    def fee(price: float, quantity: float, maker: bool) -> float:
        """The fee of one fill at the market's rate.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            maker: Whether the fill rested on the book.
        """
        if maker:
            return 0.0
        return round(float(quantity * rate * (price * (1 - price)) ** exponent), 5)

    return fee


def polymarket_us(price: float, quantity: float, maker: bool) -> float:
    """Polymarket US at tier 1: Θ = 0.11 for a taker, no maker rebate, banker's rounding.

    Fee = Θ × C × p × (1 − p), rounded to the nearest $0.01, half to even.

    Args:
        price: The price of one unit.
        quantity: The units filled.
        maker: Whether the fill rested on the book.

    Returns:
        The fee in USD, rounded to the cent.
    """
    if maker:
        return 0.0
    return round(0.11 * quantity * price * (1 - price), 2)


def percent(maker: float, taker: float) -> Fee:
    """A fee that is a share of the fill's value: ``maker`` or ``taker``, as fractions.

    Args:
        maker: The maker's share of the fill's value.
        taker: The taker's share.

    Returns:
        The fee rule.
    """

    def fee(price: float, quantity: float, is_maker: bool) -> float:
        """The fee of one fill: the maker's or the taker's share of its value.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            is_maker: Whether the fill rested on the book.
        """
        return (maker if is_maker else taker) * price * quantity

    return fee


def ibkr_futures(_price: float, quantity: float, _maker: bool) -> float:
    """IBKR Pro Fixed for US futures: USD 0.85 a contract (#391).

    Args:
        _price: The price of one contract.
        quantity: The contracts filled.
        _maker: Whether the fill rested on the book.

    Returns:
        The fee.
    """
    return 0.85 * quantity


def at_least(rate: float, minimum: float) -> Fee:
    """A fee that is a share of the fill's value, with a minimum for each order.

    Makers and takers pay the same.

    Args:
        rate: The share of the fill's value, as a fraction.
        minimum: The smallest fee for one order, in currency.

    Returns:
        The fee rule.
    """

    def fee(price: float, quantity: float, _maker: bool) -> float:
        """The fee of one fill: ``rate`` of its value, and not less than ``minimum``.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            _maker: Whether the fill rested on the book.
        """
        return max(rate * price * quantity, minimum)

    return fee


def with_levies(fee: Fee, levies: float) -> Fee:
    """A broker's fee, and the exchange's levies that it passes on.

    Args:
        fee: The broker's fee rule.
        levies: The levies' total share of the fill's value, as a fraction. They have no minimum.

    Returns:
        The fee rule.
    """

    def total(price: float, quantity: float, maker: bool) -> float:
        """The fee of one fill: the broker's, then the levies.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            maker: Whether the fill rested on the book.
        """
        return fee(price, quantity, maker) + levies * price * quantity

    return total


def no_fee(_price: float, _quantity: float, _maker: bool) -> float:
    """No fee for the fill.

    A bookmaker's margin is in its odds, and a bet exchange charges on the winnings
    (:meth:`CostModel.settle`).

    Args:
        _price: The price of one unit.
        _quantity: The units filled.
        _maker: Whether the fill rested on the book.

    Returns:
        Zero.
    """
    return 0.0
