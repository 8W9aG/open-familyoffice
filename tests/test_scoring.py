"""Proper scoring rules (``evaluation/stats/scoring.py``), with Gneiting & Raftery's values."""

import math
import random

import pytest

from open_familyoffice.evaluation.stats import scoring
from open_familyoffice.evaluation.stats.scoring import (
    brier,
    compare,
    default_lags,
    interval_score,
    log_score,
    quantile_score,
)

Z975 = 1.959963984540054  # Φ⁻¹(0.975)


@pytest.mark.parametrize(
    "probs",
    [(0.3, 0.7), (0.0, 1.0), (0.2, 0.5, 0.3), (0.25, 0.25, 0.25, 0.25)],
)
def test_brier_is_the_negated_reward_of_table_1(probs):
    """The quadratic reward is 2pᵢ − Σⱼpⱼ² − 1. The loss here negates it."""
    for i, p in enumerate(probs):
        reward = 2 * p - sum(q * q for q in probs) - 1
        assert brier(probs, i) == pytest.approx(-reward)


def test_brier_runs_from_0_to_2():
    assert brier((0.0, 1.0), 1) == 0
    assert brier((0.0, 1.0), 0) == 2
    assert brier((0.4, 0.6), 1) == pytest.approx(0.32)  # 0.4² + 0.4²


def test_log_score_is_the_negated_log_of_the_outcome():
    assert log_score((0.2, 0.5, 0.3), 1) == pytest.approx(math.log(2))
    assert log_score((0.25, 0.75), 0) == pytest.approx(math.log(4))
    assert log_score((1.0, 0.0), 0) == 0
    assert log_score((1.0, 0.0), 1) == math.inf


@pytest.mark.parametrize("score", [brier, log_score])
def test_each_event_score_is_lowest_at_the_true_probability(score):
    """Propriety: the expected loss under a true p is lowest when the forecast is p."""
    true = 0.3
    grid = [k / 100 for k in range(1, 100)]

    def expected(q):
        return true * score((1 - q, q), 1) + (1 - true) * score((1 - q, q), 0)

    assert min(grid, key=expected) == pytest.approx(true)


@pytest.mark.parametrize(
    ("probs", "outcome", "message"),
    [
        ((0.5, 0.6), 0, "sum to"),
        ((1.2, -0.2), 0, "outside"),
        ((0.5, 0.5), 2, "not one of the 2"),
        ((0.5, 0.5), -1, "not one of the 2"),
    ],
)
def test_a_forecast_that_isnt_a_distribution_is_refused(probs, outcome, message):
    for score in (brier, log_score):
        with pytest.raises(ValueError, match=message):
            score(probs, outcome)


def test_the_probabilities_may_sum_to_1_within_the_tolerance():
    near = (1 / 3, 1 / 3, 1 / 3)
    assert brier(near, 0) == pytest.approx(2 / 3)
    with pytest.raises(ValueError, match="sum to"):
        brier((0.5, 0.5 + 10 * scoring.TOLERANCE), 0)
    assert brier((0.5, 0.5 + scoring.TOLERANCE / 2), 0) == pytest.approx(0.5)
    assert brier((1.0, scoring.TOLERANCE), 0) == pytest.approx(0.0)  # exactly at it


def test_a_probability_above_1_is_refused_even_within_the_tolerance():
    with pytest.raises(ValueError, match="outside"):
        brier((1 + scoring.TOLERANCE / 2, 0.0), 0)


def test_quantile_score_is_the_pinball_loss():
    assert quantile_score(1.0, 3.0, 0.9) == pytest.approx(0.9 * 2)  # above: α per unit
    assert quantile_score(1.0, 0.0, 0.9) == pytest.approx(0.1 * 1)  # below: 1 − α per unit
    assert quantile_score(1.0, 1.0, 0.9) == 0  # x = r is "at or below"
    assert quantile_score(2.0, 1.0, 0.25) == pytest.approx(0.75)


def test_quantile_score_is_lowest_at_the_true_quantile():
    """Propriety on a uniform sample: the 0.2-quantile of 0..99 is about 20."""
    xs = range(100)
    grid = [r / 2 for r in range(0, 200)]

    def total(r):
        return sum(quantile_score(r, x, 0.2) for x in xs)

    best = min(grid, key=total)
    assert 19 <= best <= 20


def test_interval_score_charges_the_width_and_each_miss():
    assert interval_score(-2.0, 2.0, 0.5, 0.05) == 4.0
    assert interval_score(-2.0, 2.0, 3.0, 0.05) == pytest.approx(4 + 40 * 1)  # above by 1
    assert interval_score(-2.0, 2.0, -2.5, 0.1) == pytest.approx(4 + 20 * 0.5)  # below by 0.5
    assert interval_score(-2.0, 2.0, 2.0, 0.05) == 4.0  # the ends are inside
    assert interval_score(-2.0, 2.0, -2.0, 0.05) == 4.0
    assert interval_score(1.0, 1.0, 1.0, 0.5) == 0.0


def test_an_inverted_interval_is_refused():
    with pytest.raises(ValueError, match="lower 2.0 is above upper 1.0"):
        interval_score(2.0, 1.0, 0.0, 0.05)


@pytest.mark.parametrize("alpha", [0.0, 1.0, -0.1, 1.5])
def test_a_level_outside_0_and_1_is_refused(alpha):
    with pytest.raises(ValueError, match="not in \\(0, 1\\)"):
        quantile_score(0.0, 0.0, alpha)
    with pytest.raises(ValueError, match="not in \\(0, 1\\)"):
        interval_score(-1.0, 1.0, 0.0, alpha)


def test_the_bilinear_process_of_table_2():
    """Gneiting & Raftery's interval I: the true conditional 95% interval.

    The process is X_{t+1} = X_t/2 + (1 + X_t/2)ε_t, with standard normal ε_t. Over
    100,000 one-step forecasts, the paper reports coverage 95.01%, width 4.00 and an
    interval score of 4.77. This is one seeded path, so the values match to within the
    path's noise.
    """
    rng = random.Random(109)
    x, n = 0.0, 100_000
    hits = width = total = 0.0
    for _ in range(n):
        centre, half = x / 2, Z975 * abs(1 + x / 2)
        x = x / 2 + (1 + x / 2) * rng.gauss(0.0, 1.0)
        hits += centre - half <= x <= centre + half
        width += 2 * half
        total += interval_score(centre - half, centre + half, x, 0.05)
    assert hits / n == pytest.approx(0.9501, abs=0.003)
    assert width / n == pytest.approx(4.00, abs=0.05)
    assert total / n == pytest.approx(4.77, abs=0.08)


def test_default_lags():
    assert [default_lags(n) for n in (2, 10, 100, 1000, 10_000)] == [1, 2, 4, 6, 11]


def test_compare_with_no_lags_is_the_plain_mean_test():
    d = compare([0.1, 0.3, 0.2, 0.4], [0.2, 0.4, 0.4, 0.4], lags=0)
    # Differences −0.1, −0.1, −0.2, 0: mean −0.1, variance 0.02/4, SE √(0.005/4).
    assert (d.n, d.lags) == (4, 0)
    assert d.mean == pytest.approx(-0.1)
    assert d.se == pytest.approx(math.sqrt(0.005 / 4))
    assert d.statistic == pytest.approx(-0.1 / math.sqrt(0.005 / 4))
    assert d.p_value == pytest.approx(math.erfc(abs(d.statistic) / math.sqrt(2)))
    assert d.p_value == pytest.approx(0.00468, abs=1e-5)


def test_compare_weights_the_autocovariances():
    """With lag 1 and weight 1/2: variance = γ₀ + 2·½·γ₁, by hand."""
    scores, reference = [1.0, 2.0, 2.0, 1.0, 3.0], [0.0] * 5
    d = compare(scores, reference, lags=1)
    dev = [v - 1.8 for v in scores]
    g0 = sum(v * v for v in dev) / 5
    g1 = sum(dev[t] * dev[t - 1] for t in range(1, 5)) / 5
    assert d.mean == pytest.approx(1.8)
    assert d.se == pytest.approx(math.sqrt((g0 + g1) / 5))
    d2 = compare(scores, reference, lags=2)  # weights 2/3 and 1/3
    g2 = sum(dev[t] * dev[t - 2] for t in range(2, 5)) / 5
    assert d2.se == pytest.approx(math.sqrt((g0 + 2 * (2 / 3) * g1 + 2 * (1 / 3) * g2) / 5))


def test_compare_uses_the_default_lags():
    scores = [math.sin(k) for k in range(200)]
    d = compare(scores, [0.0] * 200)
    assert d.lags == default_lags(200) == 4
    assert d.se == pytest.approx(compare(scores, [0.0] * 200, lags=4).se)


def test_serial_correlation_widens_the_error():
    """Positively correlated differences: the Newey–West error is above the plain one."""
    rng = random.Random(7)
    e, d = 0.0, []
    for _ in range(500):
        e = 0.8 * e + rng.gauss(0.0, 1.0)
        d.append(e)
    plain, nw = compare(d, [0.0] * 500, lags=0), compare(d, [0.0] * 500, lags=10)
    assert nw.se > 1.5 * plain.se


@pytest.mark.parametrize(
    ("scores", "reference", "lags", "message"),
    [
        ([0.1, 0.2], [0.1], None, "^2 scores against 1: use the same events$"),
        ([0.1], [0.2], None, "^1 events: a comparison needs at least 2$"),
        ([0.1, 0.2], [0.0, 0.0], -1, "^lags -1 is not in \\[0, 2\\)$"),
        ([0.1, 0.2], [0.0, 0.0], 2, "^lags 2 is not in \\[0, 2\\)$"),
        ([0.3, 0.3, 0.3], [0.1, 0.1, 0.1], 0, "^the differences are constant"),
    ],
)
def test_compare_refuses_what_it_cant_test(scores, reference, lags, message):
    with pytest.raises(ValueError, match=message):
        compare(scores, reference, lags=lags)


def test_compare_accepts_the_largest_lag():
    d = compare([0.1, 0.4, 0.2], [0.0, 0.0, 0.0], lags=2)
    assert d.lags == 2 and d.se > 0
