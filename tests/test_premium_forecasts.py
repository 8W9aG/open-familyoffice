"""A return forecast against the prevailing historical mean (#551)."""

import math

import numpy as np
import pytest

from open_familyoffice.evaluation.stats import premium_forecasts as pf
from open_familyoffice.evaluation.stats.metrics import long_run_variance

ACTUAL = [0.02, -0.01, 0.03, 0.00]
FORECAST = [0.01, 0.00, 0.02, 0.01]
BASE = [0.005, 0.005, 0.005, 0.005]


def test_the_prevailing_mean_uses_only_the_past():
    assert pf.prevailing_mean([1.0, 3.0, 5.0, 7.0], 1) == [1.0, 2.0, 3.0]
    assert pf.prevailing_mean([1.0, 3.0, 5.0, 7.0], 3) == [3.0]
    for first in (0, 4):
        with pytest.raises(ValueError, match=rf"first {first} is not in \[1, 4\)"):
            pf.prevailing_mean([1.0, 3.0, 5.0, 7.0], first)


def test_oos_r2_and_the_cumulative_gain_by_hand():
    mine = sum((r - f) ** 2 for r, f in zip(ACTUAL, FORECAST, strict=True))
    base = sum((r - b) ** 2 for r, b in zip(ACTUAL, BASE, strict=True))
    assert pf.oos_r2(ACTUAL, FORECAST, BASE) == pytest.approx(1 - mine / base)
    gains = pf.cumulative_gain(ACTUAL, FORECAST, BASE)
    assert gains[-1] == pytest.approx(base - mine) and len(gains) == 4
    assert gains[0] == pytest.approx((0.02 - 0.005) ** 2 - (0.02 - 0.01) ** 2)
    assert pf.oos_r2(ACTUAL, BASE, BASE) == 0.0  # the baseline itself scores 0
    with pytest.raises(ValueError, match="^the prevailing mean has no error: R² has no value$"):
        pf.oos_r2([1.0, 1.0], [0.0, 2.0], [1.0, 1.0])


@pytest.mark.parametrize("short", [0, 1, 2])  # the actual returns, the forecasts or the baseline
@pytest.mark.parametrize("check", [pf.oos_r2, pf.cumulative_gain, pf.clark_west])
def test_each_series_must_line_up_with_the_others(short, check):
    series = [list(ACTUAL), list(FORECAST), list(BASE)]
    series[short] = series[short][:3]
    with pytest.raises(ValueError, match=r"^lengths \[3, 4\]: use the same times"):
        check(*series)


def test_the_series_must_line_up():
    with pytest.raises(ValueError, match=r"1 value\(s\)"):
        pf.cumulative_gain([1.0], [1.0], [1.0])
    with pytest.raises(ValueError, match=r"lags 4 is not in \[0, 4\)"):
        pf.clark_west(ACTUAL, FORECAST, BASE, lags=4)
    with pytest.raises(ValueError, match=r"lags -1 is not in \[0, 4\)"):
        pf.clark_west(ACTUAL, FORECAST, BASE, lags=-1)


def test_clark_west_by_hand():
    f = [(r - b) ** 2 - ((r - h) ** 2 - (b - h) ** 2)
         for r, h, b in zip(ACTUAL, FORECAST, BASE, strict=True)]  # fmt: skip
    for lags in (0, 1):
        test = pf.clark_west(ACTUAL, FORECAST, BASE, lags)
        se = math.sqrt(long_run_variance(f, lags) / 4)
        assert test.mean == pytest.approx(sum(f) / 4) and test.se == pytest.approx(se)
        assert test.statistic == pytest.approx(test.mean / se)
        assert test.p == pytest.approx(1 - pf.Z.cdf(test.mean / se))
    assert pf.clark_west(ACTUAL, FORECAST, BASE) == pf.clark_west(ACTUAL, FORECAST, BASE, 0)
    with pytest.raises(ValueError, match="^the adjusted differences have no variance: the test"):
        pf.clark_west([1.0, 1.0], [1.0, 1.0], [1.0, 1.0])


def _forecasts(seed, beta, n=400, first=60):
    """Returns r = β·x(t−1) + ε, and expanding-OLS forecasts against the prevailing mean."""
    rng = np.random.default_rng(seed)
    x = rng.normal(size=n)
    r = np.empty(n)
    r[0] = rng.normal() * 0.04
    r[1:] = beta * x[:-1] + rng.normal(size=n - 1) * 0.04
    forecast = []
    for t in range(first, n):
        cols = np.column_stack([np.ones(t - 1), x[: t - 1]])
        b = np.linalg.lstsq(cols, r[1:t], rcond=None)[0]
        forecast.append(float(b[0] + b[1] * x[t - 1]))
    return list(r[first:]), forecast, pf.prevailing_mean(list(r), first)


def _naive_p(actual, forecast, base):
    """The one-sided p-value of the plain squared-error difference, as Diebold and Mariano."""
    d = [(r - b) ** 2 - (r - h) ** 2 for r, h, b in zip(actual, forecast, base, strict=True)]
    return 1 - pf.Z.cdf((sum(d) / len(d)) / math.sqrt(long_run_variance(d, 0) / len(d)))


def test_a_real_predictor_is_found_and_noise_is_not():
    actual, forecast, base = _forecasts(551, beta=0.02)
    found = pf.clark_west(actual, forecast, base)
    assert found.p < 0.01 and pf.oos_r2(actual, forecast, base) > 0.1
    noise = sum(pf.clark_west(*_forecasts(seed, beta=0.0)).p < 0.05 for seed in range(200))
    # No more than its 5% size would allow: 3 of 200 here, so a little cautious.
    assert noise <= 20


def test_clark_west_finds_a_weak_predictor_that_the_plain_test_misses():
    runs = [_forecasts(1000 + seed, beta=0.006) for seed in range(60)]
    adjusted = sum(pf.clark_west(*run).p < 0.05 for run in runs)
    plain = sum(_naive_p(*run) < 0.05 for run in runs)
    # The larger model's estimation noise biases the plain test against it: 44 against 14 here.
    assert adjusted > 2 * plain
