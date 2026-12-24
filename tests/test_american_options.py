"""Tests of ``open_familyoffice.data.markets.options.american`` (#4127)."""

from __future__ import annotations

import math
from statistics import NormalDist

import pytest

from open_familyoffice.data.markets.options import american
from open_familyoffice.data.markets.options.american import Option, implied_vol, price, vega


def black_scholes_call(spot, strike, years, rate, vol):
    """A European call, which an American call without dividends equals."""
    spread = vol * math.sqrt(years)
    d1 = (math.log(spot / strike) + rate * years) / spread + spread / 2
    normal = NormalDist().cdf
    return spot * normal(d1) - strike * math.exp(-rate * years) * normal(d1 - spread)


@pytest.mark.parametrize("strike", [80, 100, 125])
def test_a_call_without_dividends_is_worth_the_european_one(strike):
    got = price(Option(True, 100, strike, 0.5, 0.05), 0.3)
    assert got == pytest.approx(black_scholes_call(100, strike, 0.5, 0.05, 0.3), abs=3e-4)


@pytest.mark.parametrize(
    ("spot", "vol", "years", "published"),
    # Longstaff and Schwartz (2001), Table 1: the finite-difference values of a put struck at 40
    # with a rate of 6%.
    [(36, 0.2, 1, 4.478), (36, 0.4, 2, 8.508), (40, 0.2, 1, 2.314), (44, 0.4, 2, 5.647)],
)
def test_an_american_put_matches_published_values(spot, vol, years, published):
    assert price(Option(False, spot, 40, years, 0.06), vol) == pytest.approx(published, abs=6e-3)


def test_the_probability_of_an_up_step_is_the_peizer_pratt_inversion():
    # One step: 0.5 / (1 + 1/3 + 0.1/2) = 0.36145, and exp(-0.36145^2 * 7/6) = 0.85863.
    assert american._probability(0.5, 1) == pytest.approx(
        0.5 + math.sqrt(0.25 * 0.141371), abs=1e-5
    )
    assert american._probability(-0.5, 1) == pytest.approx(
        1 - american._probability(0.5, 1), abs=1e-12
    )
    # With many steps, it nears 0.5 + z / (2 * sqrt(steps)).
    assert american._probability(0.7, 101) == pytest.approx(0.5 + 0.35 / math.sqrt(101), abs=2e-4)


def test_a_deep_put_is_worth_its_exercise_value():
    assert price(Option(False, 50, 100, 1, 0.05), 0.1) == pytest.approx(50, abs=1e-9)


def test_a_dividend_lowers_a_call_and_raises_a_put():
    paid = ((0.1, 2.0),)
    # With a rate of zero, early exercise of the put doesn't pay, and its stock is worth 2 less.
    put = price(Option(False, 100, 100, 0.25, 0.0, paid), 0.3)
    assert put == pytest.approx(price(Option(False, 98, 100, 0.25, 0.0), 0.3), abs=1e-9)
    # The call is worth more than the European one, which can't be exercised before the ex-date.
    call = price(Option(True, 100, 100, 0.25, 0.0, paid), 0.3)
    european = price(Option(True, 98, 100, 0.25, 0.0), 0.3)
    assert european < call < price(Option(True, 100, 100, 0.25, 0.0), 0.3)


def test_a_dividend_is_discounted_and_counts_only_before_the_expiry():
    plain = Option(False, 100, 90, 0.25, 0.05)
    after = Option(False, 100, 90, 0.25, 0.05, ((0.2501, 5.0),))
    assert price(after, 0.3) == price(plain, 0.3)
    # On the ex-date itself, the stock's price has already fallen.
    gone = Option(False, 100, 90, 0.25, 0.05, ((0.0, 5.0),))
    assert price(gone, 0.3) == price(plain, 0.3)
    at_expiry = Option(False, 100, 90, 0.25, 0.05, ((0.25, 5.0),))
    assert price(at_expiry, 0.3) > price(plain, 0.3)
    # A deep call is exercised just before the ex-date: it pays the stock less the strike's
    # present value until then, so the dividend is not lost.
    deep = price(Option(True, 100, 20, 0.25, 0.05, ((0.2, 5.0),)), 0.2)
    assert deep == pytest.approx(100 - 20 * math.exp(-0.05 * 0.2), abs=0.02)


@pytest.mark.parametrize("call", [True, False])
@pytest.mark.parametrize("vol", [0.15, 0.4567, 2.5])
def test_the_implied_volatility_gives_the_price_back(call, vol):
    option = Option(call, 250, 255, 60 / 365, 0.045, ((0.1, 0.15),))
    assert implied_vol(option, price(option, vol)) == pytest.approx(vol, abs=1e-6)


def test_a_price_that_no_volatility_gives_has_no_implied_volatility():
    put = Option(False, 90, 100, 0.25, 0.05)
    assert implied_vol(put, 10.0) is None  # the exercise value
    assert implied_vol(put, price(put, american.LOW_VOL)) is None
    assert implied_vol(put, price(put, american.HIGH_VOL)) is None
    assert implied_vol(put, 101.0) is None


@pytest.mark.parametrize(
    ("call", "spot", "worth"),
    [
        (True, 2.0, 0.0),
        (False, 3.2, 0.0),
        (False, 2.0, 0.5),
        # A call in the money is worth the stock less the strike's present value.
        (True, 3.2, 3.2 - 2.5 * math.exp(-0.05 * 0.12)),
    ],
)
def test_a_tiny_volatility_gives_the_riskless_value(call, spot, worth):
    option = Option(call, spot, 2.5, 0.12, 0.05)
    assert price(option, american.LOW_VOL) == pytest.approx(worth, abs=1e-6)
    assert price(option, 1e-5) == pytest.approx(worth, abs=1e-6)
    assert implied_vol(option, price(option, 1.1)) == pytest.approx(1.1, abs=1e-6)


def test_vega_is_the_slope_of_the_price():
    option = Option(True, 100, 100, 0.25, 0.03)
    d1 = (0.03 * 0.25 + 0.3**2 / 2 * 0.25) / (0.3 * 0.5)
    exact = 100 * NormalDist().pdf(d1) * 0.5
    assert vega(option, 0.3) == pytest.approx(exact, rel=1e-3)
    width = price(option, 0.31) - price(option, 0.29)
    assert vega(option, 0.3) == pytest.approx(width / 0.02, rel=1e-9)
    # Near zero, the step narrows, so that no volatility is below zero.
    narrow = price(option, 0.015) - price(option, 0.005)
    assert vega(option, 0.01) == pytest.approx(narrow / 0.01, rel=1e-9)
