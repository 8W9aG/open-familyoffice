"""The metrics with their errors (``evaluation/stats/metrics.py``), against the papers' values."""

import math
import random
import re
import statistics

import pytest

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats import metrics
from open_familyoffice.evaluation.stats.metrics import (
    bootstrap_se,
    bootstrapped,
    capital_efficiency,
    cvar,
    dsr,
    eta,
    expected_max,
    lag1,
    max_drawdown,
    min_track_record,
    moments,
    psr,
    psr_from,
    sharpe,
    sharpe_ratio,
    sortino,
    sr_variance,
)

# The 2026 paper's running example: 24 monthly returns, μ̂ 0.036%, σ̂ 0.079%, ρ̂ 0.2.
EXAMPLE_SR, SKEW, KURT, RHO = 0.036 / 0.079, -2.448, 10.164, 0.2


def _normal(n, mu, sd, seed=1):
    rng = random.Random(seed)
    return [rng.gauss(mu, sd) for _ in range(n)]


def test_sharpe_ratio_is_the_mean_over_the_sample_standard_deviation():
    assert sharpe_ratio([1.0, 2.0, 3.0]) == pytest.approx(2.0)
    assert sharpe_ratio([0.0, 2.0]) == pytest.approx(1 / math.sqrt(2))
    assert sharpe_ratio([]) is None and sharpe_ratio([0.5]) is None
    assert sharpe_ratio([0.1, 0.1, 0.1]) is None


def test_lo_error_matches_the_paper():
    """Lo (2002): with T = 60, the IID error is 0.188 at SR 1.5 and 0.303 at SR 3.0."""
    for sr, se in ((1.5, 0.188), (3.0, 0.303)):
        assert math.sqrt((1 + sr * sr / 2) / 60) == pytest.approx(se, abs=5e-4)
    e = sharpe([1.0, 2.0, 3.0])
    assert e == Estimate(pytest.approx(2.0), pytest.approx(math.sqrt((1 + 2.0) / 3)))


@pytest.mark.parametrize("values", [[], [0.1], [0.2, 0.2]])
def test_sharpe_needs_two_returns_that_differ(values):
    with pytest.raises(ValueError, match="^the Sharpe ratio needs at least 2 returns that differ$"):
        sharpe(values)
    with pytest.raises(ValueError, match="^PSR needs at least 2 returns that differ$"):
        psr(values)


def test_moments_are_the_population_skewness_and_raw_kurtosis():
    assert moments([1.0, 2.0, 3.0, 4.0]) == pytest.approx((0.0, 1.64))
    skew, kurt = moments([0.0, 0.0, 0.0, 1.0])
    assert skew == pytest.approx(2 / math.sqrt(3)) and kurt == pytest.approx(7 / 3)
    big = _normal(200_000, 0.0, 1.0)
    assert moments(big) == pytest.approx((0.0, 3.0), abs=0.03)  # a normal's kurtosis is 3


def test_psr_matches_the_2026_paper():
    """The running example: PSR 0.966 against 0 and 0.900 against 0.1 (#2745)."""
    assert psr_from(EXAMPLE_SR, 24, SKEW, KURT, rho=RHO) == pytest.approx(0.966, abs=5e-4)
    assert psr_from(EXAMPLE_SR, 24, SKEW, KURT, 0.1, RHO) == pytest.approx(0.900, abs=5e-4)
    assert psr_from(0.458, 24, 0.0, 3.0, threshold=0.458) == pytest.approx(0.5)
    # Positive autocorrelation widens the error, so it lowers a PSR above 1/2.
    assert psr_from(0.456, 24, SKEW, KURT) > psr_from(0.456, 24, SKEW, KURT, rho=RHO)


def test_sr_variance_is_the_2026_form():
    """Its deviation at SR̂ is 0.379, and 0.214 under IID Normal returns (with T = 24)."""
    assert math.sqrt(sr_variance(EXAMPLE_SR, SKEW, KURT, RHO) / 24) == pytest.approx(
        0.379, abs=5e-4
    )
    assert math.sqrt(sr_variance(EXAMPLE_SR, 0.0, 3.0) / 24) == pytest.approx(0.214, abs=5e-4)
    # With ρ = 0 it is the 2012 variance without its "1 +".
    assert sr_variance(0.3, -1.0, 6.0) == pytest.approx(1 + 0.3 + 5 / 4 * 0.09)
    assert sr_variance(0.0, 0.0, 3.0, 0.5) == pytest.approx(3.0)  # (1 + ρ)/(1 − ρ)
    assert sr_variance(0.0, 0.0, 3.0, 1.0) == sr_variance(0.0, 0.0, 3.0, metrics.MAX_RHO)
    assert sr_variance(0.0, 0.0, 3.0, -1.0) == sr_variance(0.0, 0.0, 3.0, -metrics.MAX_RHO)


def test_psr_of_returns_uses_their_own_ratio_moments_and_autocorrelation():
    values = _normal(500, 0.05, 1.0)
    sr, (skew, kurt), rho = sharpe_ratio(values), moments(values), lag1(values)
    assert rho != 0.0
    assert psr(values) == pytest.approx(psr_from(sr, 500, skew, kurt, rho=rho))
    assert psr(values, threshold=0.1) == pytest.approx(psr_from(sr, 500, skew, kurt, 0.1, rho))


def test_min_track_record_matches_the_2026_paper():
    """The running example at α = 0.05: 19.543 months against 0, 39.369 against 0.1."""
    assert min_track_record(EXAMPLE_SR, SKEW, KURT, rho=RHO) == pytest.approx(19.543, abs=5e-3)
    assert min_track_record(EXAMPLE_SR, SKEW, KURT, 0.1, rho=RHO) == pytest.approx(39.369, abs=5e-3)
    assert min_track_record(0.5, 0.0, 3.0) > min_track_record(0.5, 0.0, 3.0, confidence=0.9)
    assert min_track_record(0.5, 0.0, 3.0, confidence=0.5) == 0.0  # Z = 0


@pytest.mark.parametrize(("sr", "threshold", "confidence", "message"), [
    (0.5, 0.5, 0.95, "the Sharpe ratio 0.5 doesn't exceed the threshold 0.5"),
    (0.4, 0.5, 0.95, "the Sharpe ratio 0.4 doesn't exceed the threshold 0.5"),
    (0.5, 0.0, 1.0, "confidence 1.0 is not in (0, 1)"),
    (0.5, 0.0, 0.0, "confidence 0.0 is not in (0, 1)"),
])  # fmt: skip
def test_min_track_record_refuses_what_it_cant_compute(sr, threshold, confidence, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        min_track_record(sr, 0.0, 3.0, threshold, confidence)


def test_expected_max_matches_the_papers():
    """2014: N = 100, V = 1/2 a year, daily: 0.1132. 2026: K = 10, V = 0.1: 0.498."""
    assert expected_max(100, 0.5 / 250) == pytest.approx(0.1132, abs=5e-5)
    assert expected_max(10, 0.1) == pytest.approx(0.498, abs=5e-4)


def test_lag1_is_the_sample_lag_one_autocorrelation():
    assert lag1([1.0, 2.0, 3.0, 4.0]) == pytest.approx(0.25)
    assert lag1([1.0, -1.0, 1.0, -1.0]) == pytest.approx(-0.75)
    assert lag1([1.0, 2.0]) == 0.0 and lag1([0.3, 0.3, 0.3]) == 0.0
    rng = random.Random(3)
    ar, x = [], 0.0
    for _ in range(50_000):
        x = 0.4 * x + rng.gauss(0.0, 1.0)
        ar.append(x)
    assert lag1(ar) == pytest.approx(0.4, abs=0.02)
    assert lag1([0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]) <= metrics.MAX_RHO


def test_lag1_is_held_inside_max_rho(monkeypatch):
    from open_familyoffice import autocorrelation

    monkeypatch.setattr(autocorrelation, "MAX_RHO", 0.1)
    assert lag1([1.0, 2.0, 3.0, 4.0]) == 0.1 and lag1([1.0, -1.0, 1.0, -1.0]) == -0.1


def test_eta_matches_lo_table_2():
    """Lo (2002), Table 2, q = 12: η 3.46 at ρ = 0, 2.88 at 0.2 and 4.17 at −0.2."""
    assert eta(12) == pytest.approx(math.sqrt(12))
    assert eta(12, 0.2) == pytest.approx(2.88, abs=5e-3)
    assert eta(12, -0.2) == pytest.approx(4.17, abs=5e-3)
    # The closed form is Eq. 20 with ρₖ = ρᵏ.
    for q, rho in ((5, 0.3), (12, -0.4), (52, 0.6)):
        summed = q + 2 * sum((q - k) * rho**k for k in range(1, q))
        assert eta(q, rho) == pytest.approx(q / math.sqrt(summed))
    assert eta(251.7, -0.3) == pytest.approx(eta(252.0, -0.3), rel=2e-3)  # round(q) in ρ^q
    assert eta(12, 1.0) == eta(12, metrics.MAX_RHO) and eta(12, -1.0) == eta(12, -metrics.MAX_RHO)


def test_annual_is_eta_at_the_returns_autocorrelation():
    values = _normal(300, 0.0, 1.0, seed=5)
    assert metrics.annual(values, 252) == pytest.approx(eta(252, lag1(values)))
    assert metrics.annual([1.0, 2.0], 12) == pytest.approx(math.sqrt(12))


def test_dsr_of_returns_is_their_psr_against_the_expected_maximum():
    values = _normal(1000, 0.08, 1.0)
    assert dsr(values, 20, 0.001) == pytest.approx(psr(values, expected_max(20, 0.001)))
    assert dsr(values, 20, 0.0) == pytest.approx(psr(values))  # no spread among trials: SR₀ = 0


def test_expected_max_grows_with_the_trials_and_their_spread():
    assert expected_max(10, 0.01) < expected_max(100, 0.01) < expected_max(1000, 0.01)
    assert expected_max(100, 0.04) == pytest.approx(2 * expected_max(100, 0.01))
    assert expected_max(2, 0.0) == 0.0


@pytest.mark.parametrize(
    ("trials", "variance", "message"),
    [
        (1, 0.1, "1 trial(s): DSR needs at least 2"),
        (0, 0.1, "0 trial(s): DSR needs at least 2"),
        (10, -0.1, "the variance of the trials' Sharpe ratios is negative: -0.1"),
    ],
)
def test_expected_max_refuses_what_it_cant_compute(trials, variance, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        expected_max(trials, variance)


def test_sortino_matches_de_capitani():
    """Y ~ N(0.025, 0.1²): υ = 0.4354 and V_υ = 4.680 (simulated 4.749)."""
    values = _normal(400_000, 0.025, 0.1, seed=7)
    e = sortino(values)
    assert e.value == pytest.approx(0.4354, abs=0.012)  # 3.5 errors of √(4.68/n)
    assert e.se**2 * len(values) == pytest.approx(4.680, abs=0.08)


def test_sortino_by_hand():
    """Y = (0.02, −0.01, 0.03, −0.02): mean 0.005, μ₂⁻ = (0.0001 + 0.0004)/4 over all n."""
    values = [0.02, -0.01, 0.03, -0.02]
    m2 = (0.0001 + 0.0004) / 4
    m3 = (-0.000001 - 0.000008) / 4
    m4 = (0.00000001 + 0.00000016) / 4
    ratio = 0.005 / math.sqrt(m2)
    var_y = sum((v - 0.005) ** 2 for v in values) / 4
    v = var_y / m2 - ratio * (m3 - 0.005 * m2) / m2**1.5 + ratio**2 * (m4 - m2**2) / (4 * m2**2)
    e = sortino(values)
    assert e.value == pytest.approx(ratio) and e.se == pytest.approx(math.sqrt(v / 4))


def test_sortino_error_can_be_below_one():
    """Mostly downside: Y = (−0.01, −0.02) gives a variance of the ratio well below 1."""
    y = [-0.01, -0.02]
    mu, m2 = -0.015, (0.0001 + 0.0004) / 2
    m3, m4 = (-0.000001 - 0.000008) / 2, (0.00000001 + 0.00000016) / 2
    ratio, var_y = mu / math.sqrt(m2), 0.000025
    v = var_y / m2 - ratio * (m3 - mu * m2) / m2**1.5 + ratio**2 * (m4 - m2**2) / (4 * m2**2)
    assert 0 < v < 1
    assert sortino(y).se == pytest.approx(math.sqrt(v / 2))


def test_sortino_measures_against_its_target():
    values = [0.02, -0.01, 0.03, -0.02]
    assert sortino(values, target=0.01).value == pytest.approx(
        sortino([v - 0.01 for v in values]).value
    )
    # A return exactly at the target is downside: Y = (0, 0.02, −0.02) has σ⁻ from −0.02 only.
    assert sortino([0.01, 0.03, -0.01], target=0.01).value == pytest.approx(0.0)


def test_a_return_at_the_target_counts_as_downside_but_adds_no_deviation():
    with pytest.raises(ValueError, match="no return is below the target 0.0"):
        sortino([0.0, 0.02])  # its only downside return is exactly 0: σ⁻ = 0


@pytest.mark.parametrize(
    ("values", "target", "message"),
    [
        ([0.01], 0.0, "the Sortino ratio needs at least 2 returns"),
        ([0.01, 0.02], 0.0, "no return is below the target 0.0: the ratio has no finite value"),
        ([0.03, 0.05], 0.01, "no return is below the target 0.01: the ratio has no finite value"),
    ],
)
def test_sortino_refuses_a_strategy_with_no_downside(values, target, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        sortino(values, target)


def test_max_drawdown_compounds_from_the_peak():
    assert max_drawdown([0.1, -0.5, 0.2]) == pytest.approx(0.5)
    assert max_drawdown([0.1, -0.2, 0.05, -0.1, 0.2, -0.05]) == pytest.approx(1 - 0.8316 / 1.1)
    assert max_drawdown([0.01, 0.02, 0.03]) == 0.0  # only gains
    assert max_drawdown([]) == 0.0
    assert max_drawdown([-1.0]) == pytest.approx(1.0)
    assert max_drawdown([-0.5]) == pytest.approx(0.5)  # from the starting wealth


def test_cvar_is_the_mean_of_the_worst_periods():
    values = [0.03, -0.02, 0.01, -0.05]
    assert cvar(values, alpha=0.5) == pytest.approx(-0.035)
    assert cvar(values, alpha=0.25) == pytest.approx(-0.05)
    assert cvar(values, alpha=0.3) == pytest.approx(-0.035)  # ⌈0.3 × 4⌉ = 2 periods
    assert cvar(values) == pytest.approx(-0.05)  # the default 5% takes the worst one


@pytest.mark.parametrize(("values", "alpha", "message"), [
    ([0.1], 0.0, "alpha 0.0 is not in (0, 1)"),
    ([0.1], 1.0, "alpha 1.0 is not in (0, 1)"),
    ([], 0.05, "CVaR needs at least 1 return"),
])  # fmt: skip
def test_cvar_refuses_what_it_cant_compute(values, alpha, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        cvar(values, alpha)


def test_capital_efficiency_is_profit_over_margin():
    assert capital_efficiency([10.0, -5.0, 15.0], [100.0, 100.0, 100.0]) == pytest.approx(20 / 300)
    assert capital_efficiency([10.0, 10.0], [50.0, 150.0]) == pytest.approx(0.1)
    assert capital_efficiency([1.0], [0.5]) == pytest.approx(2.0)  # a margin below 1 is fine


@pytest.mark.parametrize(("pnl", "margin", "message"), [
    ([1.0], [1.0, 2.0], "1 profits against 2 margins"),
    ([], [], "0 profits against 0 margins"),
    ([1.0], [0.0], "the mean margin is 0.0, not above 0"),
    ([1.0, 1.0], [1.0, -3.0], "the mean margin is -1.0, not above 0"),
])  # fmt: skip
def test_capital_efficiency_refuses_what_it_cant_compute(pnl, margin, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        capital_efficiency(pnl, margin)


def test_the_bootstrap_draws_blocks_that_wrap_round():
    drawn = []
    bootstrap_se(lambda idx: drawn.append(idx) or 0.0, n=5, block=3, reps=2, seed=4)
    for idx in drawn:
        assert len(idx) == 5
        for a, b in zip(idx[0:3], idx[1:3], strict=False):
            assert b == (a + 1) % 5  # consecutive within a block, wrapping at the end
    assert len(drawn) == 2


def test_the_bootstrap_error_of_a_mean_is_near_the_textbook_one():
    values = _normal(400, 0.0, 1.0, seed=3)
    se = bootstrap_se(
        lambda idx: sum(values[i] for i in idx) / len(idx), 400, block=1, reps=2000, seed=5
    )
    assert se == pytest.approx(1 / math.sqrt(400), rel=0.1)


def test_the_bootstrap_repeats_with_its_seed():
    values = _normal(50, 0.0, 1.0)
    one = bootstrapped(max_drawdown, [v / 100 for v in values], block=5, reps=50, seed=9)
    two = bootstrapped(max_drawdown, [v / 100 for v in values], block=5, reps=50, seed=9)
    other = bootstrapped(max_drawdown, [v / 100 for v in values], block=5, reps=50, seed=10)
    assert one == two and one.se != other.se
    assert one.value == pytest.approx(max_drawdown([v / 100 for v in values]))


def test_bootstrapped_uses_its_default_draws():
    calls = []
    bootstrapped(lambda v: calls.append(1) or float(len(calls)), [0.1, 0.2, 0.3], block=1)
    assert len(calls) == 1001  # 1,000 draws, then the metric itself


def test_a_constant_series_has_no_bootstrap_error():
    e = bootstrapped(lambda v: cvar(v, 0.5), [0.01] * 10, block=2, reps=20)
    assert e == Estimate(pytest.approx(0.01), 0.0)


def test_the_bootstrap_seed_is_zero_by_default():
    values = _normal(30, 0.0, 1.0)

    def stat(idx):
        return sum(values[i] for i in idx)

    assert bootstrap_se(stat, 30, 3, reps=50) == bootstrap_se(stat, 30, 3, reps=50, seed=0)
    assert bootstrap_se(stat, 30, 3, reps=50) != bootstrap_se(stat, 30, 3, reps=50, seed=1)


def test_the_bootstrap_uses_its_default_draws():
    calls = []
    bootstrap_se(lambda idx: calls.append(1) or float(len(calls)), n=3, block=1)
    assert len(calls) == 1000


@pytest.mark.parametrize(("n", "block", "reps"), [(1, 1, 10), (5, 0, 10), (5, 6, 10), (5, 2, 1)])
def test_the_bootstrap_refuses_what_it_cant_draw(n, block, reps):
    with pytest.raises(ValueError, match=f"^n {n}, block {block} and reps {reps}: need"):
        bootstrap_se(lambda idx: 0.0, n, block, reps)


def test_the_constants():
    assert pytest.approx(0.5772156649015329) == metrics.EULER
    assert metrics.Z.cdf(0) == 0.5
    assert metrics.long_run_variance([1.0, 2.0, 2.0, 1.0, 3.0], 1) == pytest.approx(0.312)


# CVaR's standard error (Chen, 2008; #321)


def _ar1(n, phi, seed, scale=0.01):
    rng, x, out = random.Random(seed), 0.0, []
    for _ in range(n):
        x = phi * x + rng.gauss(0, scale)
        out.append(x)
    return out


def test_cvar_estimate_keeps_cvar_and_agrees_with_the_block_bootstrap():
    x = _ar1(1000, 0.0, seed=1)
    e = metrics.cvar_estimate(x, 0.05, lags=0)
    assert e.value == metrics.cvar(x, 0.05)
    boot = metrics.bootstrapped(lambda v: metrics.cvar(v, 0.05), x, block=5, reps=400, seed=1)
    assert e.se == pytest.approx(boot.se, rel=0.2)


def test_cvar_estimate_follows_chens_formula_on_a_small_case():
    x = [0.03, -0.02, 0.01, -0.05, 0.0, 0.02, -0.01, 0.04]
    e = metrics.cvar_estimate(x, 0.25, lags=0)  # the worst 2: -0.05 and -0.02, so q = -0.02
    z = [(-0.02 - r) if r <= -0.02 else 0.0 for r in x]
    se = math.sqrt(metrics.long_run_variance(z, 0) / len(x)) / 0.25
    assert e.value == pytest.approx(-0.035) and e.se == pytest.approx(se)


def test_cvar_estimates_error_grows_with_positive_dependence():
    x = _ar1(2000, 0.6, seed=3)
    assert metrics.cvar_estimate(x, 0.05, lags=10).se > metrics.cvar_estimate(x, 0.05, lags=0).se


def _t5(r):
    """A Student's t draw with 5 degrees of freedom: heavy tails, finite variance."""
    return r.gauss(0, 1) / math.sqrt(sum(r.gauss(0, 1) ** 2 for _ in range(5)) / 5)


def test_cvar_estimates_interval_covers_near_95_percent_on_heavy_tails():
    rng = random.Random(7)
    true_cvar = statistics.fmean(sorted(_t5(rng) for _ in range(200_000))[:10_000])
    hits, reps = 0, 200
    for i in range(reps):
        r = random.Random(100 + i)
        e = metrics.cvar_estimate([_t5(r) for _ in range(1000)], 0.05, lags=0)
        hits += abs(e.value - true_cvar) <= 1.96 * e.se
    assert 0.85 <= hits / reps <= 0.99


def test_exceedances_is_the_effective_sample_size():
    assert metrics.exceedances(250, 0.05) == 13 and metrics.exceedances(250, 0.01) == 3
    assert metrics.exceedances(100, 0.05) == 5


@pytest.mark.parametrize(("values", "lags", "match"), [
    ([0.01], 0, "at least 2"), ([0.01, 0.02], 2, "lags 2 is not in"),
    ([0.01, 0.02], -1, "lags -1 is not in")])  # fmt: skip
def test_cvar_estimate_refuses_bad_input(values, lags, match):
    with pytest.raises(ValueError, match=match):
        metrics.cvar_estimate(values, 0.5, lags)


def test_cvar_estimate_defaults():
    x = _ar1(300, 0.0, seed=4)
    assert metrics.cvar_estimate(x) == metrics.cvar_estimate(x, 0.05, 5)
