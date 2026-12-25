"""The effective-spread estimate from daily high, low and close (#255)."""

import math
import random
import re
import statistics

import pytest

from open_familyoffice.costs.spreads import _next, _ranks, fill, lagged, monthly, two_day
from open_familyoffice.store.store import Bar


def _bar(day, high, low, close):
    return Bar(f"{day}T00:00:00+00:00", {"High": high, "Low": low, "Close": close})


def _simulate(spread, days=252, trades=100, vol=0.005, seed=0):
    """A random-walk log price, traded at the bid or the ask with equal odds."""
    r = random.Random(seed)
    p, bars = math.log(50.0), []
    for d in range(days):
        prices = []
        for _ in range(trades):
            p += r.gauss(0, vol / math.sqrt(trades))
            prices.append(p + r.choice((-1, 1)) * spread / 2)
        day = f"2024-{1 + d // 21:02d}-{d % 21 + 1:02d}"
        bars.append(_bar(day, *(math.exp(x) for x in (max(prices), min(prices), prices[-1]))))
    return bars


def test_two_day_by_hand():
    # c = 0.01, η = 0 and η' = 0: 4 · 0.01 · 0.01 = 0.0004, whose root is 0.02.
    assert two_day(0.01, 0.0, 0.0) == pytest.approx(0.02)
    assert two_day(0.01, 0.0, 0.02) == 0.0  # a negative product gives 0
    assert two_day(0.01, 0.0, 0.01) == 0.0  # a zero product gives 0


@pytest.mark.parametrize("correction", ["two-day", "monthly"])
def test_the_estimate_recovers_a_planted_spread(correction):
    estimates = [v for seed in range(3) for v in
                 monthly(_simulate(0.02, seed=seed), correction=correction).values()]  # fmt: skip
    assert len(estimates) == 36
    assert statistics.fmean(estimates) == pytest.approx(0.02, rel=0.05)


def test_monthly_by_hand():
    """Three days in January and two in February: two pairs, then one."""
    e = math.exp
    bars = [
        _bar("2024-01-29", e(0.01), e(-0.01), e(0.0)),  # c = 0, η = 0
        _bar("2024-01-30", e(0.02), e(-0.02), e(0.01)),  # c = 0.01, η = 0
        _bar("2024-01-31", e(0.03), e(-0.03), e(0.0)),  # c = 0, η = 0
        _bar("2024-02-01", e(0.04), e(0.0), e(0.03)),  # c = 0.03, η = 0.02; not paired with Jan
        _bar("2024-02-02", e(0.02), e(0.0), e(0.0)),  # η = 0.01
    ]
    # January: 4·0·0 = 0, then 4·0.01·0.01 = 0.0004. February: 4·0.01·0.02 = 0.0008.
    two = monthly(bars, min_pairs=1)
    assert two == pytest.approx({"2024-01": (0.02 + 0.0) / 2, "2024-02": math.sqrt(0.0008)})
    month = monthly(bars, correction="monthly", min_pairs=1)
    assert month == pytest.approx({"2024-01": math.sqrt(0.0002), "2024-02": math.sqrt(0.0008)})
    assert monthly(bars, min_pairs=2) == pytest.approx({"2024-01": 0.01})


def test_the_monthly_correction_floors_a_negative_mean_at_zero():
    e = math.exp
    bars = [
        _bar("2024-03-01", e(0.02), e(-0.02), e(0.01)),
        _bar("2024-03-04", e(0.04), e(0.0), e(0.0)),
    ]
    # c = 0.01, η = 0, η' = 0.02: the product is negative.
    assert monthly(bars, correction="monthly", min_pairs=1) == {"2024-03": 0.0}


def test_a_missing_or_bad_price_breaks_the_pairs_around_it():
    e = math.exp
    good = _bar("2024-01-02", e(0.02), e(-0.02), e(0.01))
    bars = [good, Bar("2024-01-03T00:00:00+00:00", {"High": 2.0, "Low": 1.0}),
            _bar("2024-01-04", 1.0, 0.0, 1.0), good, good]  # fmt: skip
    assert monthly(bars, min_pairs=1) == pytest.approx({"2024-01": 0.02})
    assert monthly(bars, min_pairs=2) == {}  # only the last pair counts


def test_the_default_needs_ten_pairs():
    bars = _simulate(0.02, days=21)
    assert list(monthly(bars)) == ["2024-01"]  # 20 pairs
    assert monthly(bars[:10]) == {}  # 9 pairs
    assert list(monthly(bars[:11])) == ["2024-01"]  # 10 pairs


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"correction": "daily"}, "correction 'daily' is not one of ('two-day', 'monthly')"),
    ({"min_pairs": 0}, "min_pairs 0 is below 1"),
])  # fmt: skip
def test_monthly_refuses_bad_settings(kwargs, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        monthly([], **kwargs)


def test_the_lag_moves_each_estimate_a_month_on():
    assert _next("2024-01") == "2024-02"
    assert _next("2024-11") == "2024-12"
    assert _next("2024-12") == "2025-01"
    assert lagged({"2024-12": 0.01, "2025-01": 0.02}) == {"2025-01": 0.01, "2025-02": 0.02}


def test_ranks_run_from_zero_to_one_with_ties_averaged():
    assert _ranks({"a": 3.0, "b": 1.0, "c": 2.0}) == {"a": 1.0, "b": 0.0, "c": 0.5}
    assert _ranks({"a": 1.0, "b": 1.0, "c": 2.0}) == {"a": 0.25, "b": 0.25, "c": 1.0}


def test_fill_takes_the_nearest_neighbour_in_size_and_volatility_ranks():
    spreads = {"big": 0.001, "mid": None, "small": 0.03, "tiny": None}
    size = {"big": 100.0, "mid": 90.0, "small": 2.0, "tiny": 1.0}
    ivol = {"big": 0.1, "mid": 0.12, "small": 0.5, "tiny": 0.6}
    assert fill(spreads, size, ivol) == {"big": 0.001, "mid": 0.001, "small": 0.03, "tiny": 0.03}


def test_fill_weighs_both_ranks():
    """Stock d is nearest b in volatility, but a is nearer once size counts too."""
    spreads = {"a": 0.01, "b": None, "c": 0.03, "d": 0.05}
    size = {"a": 1.0, "b": 1.0, "c": 1.0, "d": 2.0}
    ivol = {"a": 2.0, "b": 4.0, "c": 1.0, "d": 3.0}
    assert fill(spreads, size, ivol)["b"] == 0.01


def test_fill_breaks_a_tie_alphabetically():
    spreads = {"a": 0.01, "b": None, "c": 0.02}
    size = {"a": 1.0, "b": 2.0, "c": 3.0}
    ivol = {"a": 1.0, "b": 2.0, "c": 3.0}
    assert fill(spreads, size, ivol)["b"] == 0.01


@pytest.mark.parametrize(("spreads", "size", "message"), [
    ({"a": 0.01}, {"a": 1.0}, "1 stock(s): a fill needs at least 2"),
    ({"a": 0.01, "b": None}, {"a": 1.0}, "every stock needs a size and an idiosyncratic"),
    ({"a": None, "b": None}, {"a": 1.0, "b": 2.0}, "no stock has an estimate to fill from"),
])  # fmt: skip
def test_fill_refuses_what_it_cant_fill(spreads, size, message):
    with pytest.raises(ValueError, match="^" + re.escape(message)):
        fill(spreads, size, dict.fromkeys(spreads, 0.1))


def test_fill_needs_a_volatility_for_every_stock():
    with pytest.raises(ValueError, match="idiosyncratic volatility"):
        fill({"a": 0.01, "b": None}, {"a": 1.0, "b": 2.0}, {"a": 0.1})
