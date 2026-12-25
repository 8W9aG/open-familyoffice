"""Implied probabilities from decimal betting odds by Shin's method (#746)."""

import math

import pytest

from open_familyoffice.betting import odds as odds_mod
from open_familyoffice.betting.odds import probabilities


def test_strumbelj_2014_three_way_example_and_basic_normalisation():
    # Štrumbelj (2014) example: odds 1.80, 3.75, 4.33.
    shin, z = probabilities((1.80, 3.75, 4.33))
    assert tuple(round(p, 3) for p in shin) == (0.535, 0.250, 0.215)
    assert sum(shin) == pytest.approx(1.0, abs=1e-11)
    assert 0.02 < z < 0.03

    basic, z_basic = probabilities((1.80, 3.75, 4.33), method="basic")
    assert tuple(round(p, 3) for p in basic) == (0.528, 0.253, 0.219)
    assert z_basic == 0.0
    # Shin shifts probability from the long shot to the favourite relative to basic.
    assert shin[0] > basic[0] and shin[2] < basic[2]

    # Four outcomes (n - 2 = 2) and high booksum (beta = 2.0) both sum to 1.
    four, z4 = probabilities((2.0, 4.0, 5.0, 10.0))
    assert sum(four) == pytest.approx(1.0, abs=1e-11) and z4 > 0.0
    heavy, z_heavy = probabilities((1.5, 1.5, 1.5))
    assert heavy == pytest.approx((1 / 3, 1 / 3, 1 / 3), abs=1e-11) and z_heavy > 0.0


@pytest.mark.parametrize("odds", [(1.05, 9.0), (1.90, 1.90), (1.50, 2.50), (1.20, 4.50)])
def test_two_outcomes_shin_equals_additive_method(odds):
    probs, z = probabilities(odds)
    pi = [1.0 / o for o in odds]
    beta = sum(pi)
    additive = tuple(q - (beta - 1.0) / 2.0 for q in pi)
    assert probs == pytest.approx(additive, abs=1e-12)
    assert sum(probs) == pytest.approx(1.0, abs=1e-12)
    assert z > 0.0


def test_booksum_of_exactly_one_returns_zero_z_and_unchanged_inverse_odds():
    probs, z = probabilities((2.0, 4.0, 4.0))
    assert z == 0.0 and probs == (0.5, 0.25, 0.25)
    two, z2 = probabilities((2.0, 2.0))
    assert z2 == 0.0 and two == (0.5, 0.5)


def test_refuses_invalid_odds_too_few_outcomes_bad_method_and_negative_margin():
    with pytest.raises(ValueError, match="one of shin, basic"):
        probabilities((2.0, 2.0), method="power")
    with pytest.raises(ValueError, match="at least 2"):
        probabilities(())
    with pytest.raises(ValueError, match="at least 2"):
        probabilities((2.0,))
    for bad in ((1.0, 2.0), (0.5, 2.0), (-2.0, 2.0), (math.inf, 2.0), (math.nan, 2.0)):
        with pytest.raises(ValueError, match="finite and above 1"):
            probabilities(bad)
    with pytest.raises(ValueError, match="below 1"):
        probabilities((2.5, 2.5))
    # Basic normalisation still accepts odds whose booksum is below 1.
    basic, z = probabilities((2.5, 2.5), method="basic")
    assert basic == pytest.approx((0.5, 0.5)) and z == 0.0


def test_fixed_point_convergence_bound_and_zero_tolerance(monkeypatch):
    # Sharp 1.4% overround 3-way markets converge cleanly with monotone bisection (#742).
    sharp, z_sharp = probabilities((2.28, 3.30, 3.67))
    assert sum(sharp) == pytest.approx(1.0, abs=1e-11) and 0.0 < z_sharp < 0.02
    monkeypatch.setattr(odds_mod, "TOLERANCE", 0.0)
    probs, z = probabilities((1.5, 1.5, 1.5))
    assert probs == pytest.approx((1 / 3, 1 / 3, 1 / 3)) and z == pytest.approx(0.5)
    monkeypatch.setattr(odds_mod, "MAX_ITER", 1)
    with pytest.raises(RuntimeError, match=r"^Shin fixed-point iteration did not converge$"):
        probabilities((1.80, 3.75, 4.33))
