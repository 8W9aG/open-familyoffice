"""The causal estimators of ``open_familyoffice/filters`` (#3787)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from open_familyoffice.filters import har, kalman, shrinkage


def _start(n: int, k: int, memory: float = 50.0) -> kalman.Kalman:
    """A filter with a zero mean, a unit prior and one memory for each coefficient."""
    return kalman.Kalman(np.zeros((n, k)), np.ones((n, k)),
                         np.full((n, k), kalman.drift(memory, 1.0)))  # fmt: skip


def _data(seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Two series on a constant and a regressor, the second with gaps."""
    rng = np.random.default_rng(seed)
    x = np.dstack([np.ones((300, 2)), rng.normal(size=(300, 2))])
    y = 0.5 + 2.0 * x[:, :, 1] + rng.normal(size=(300, 2))
    y[10:20, 1] = np.nan
    return y, x


def test_drift_is_the_inverse_of_the_squared_memory_and_of_the_moment():
    assert kalman.drift(10.0, 4.0) == pytest.approx(1 / 400)
    assert kalman.drift(math.inf, 4.0) == 0.0
    assert kalman.drift(1.0, 0.5) == 2.0
    for memory, moment in ((0.0, 1.0), (1.0, 0.0), (-1.0, 1.0), (1.0, -1.0)):
        with pytest.raises(ValueError, match=r"memory .* and moment .*: both must be positive"):
            kalman.drift(memory, moment)


def test_the_steady_state_gain_is_one_over_the_memory():
    ones = np.ones((1, 1))
    filtered = _start(1, 1, memory=100.0)
    for _ in range(2000):
        filtered.update(np.zeros(1), ones)
    filtered.mean[:] = 0.0
    filtered.update(np.ones(1), ones)
    assert filtered.mean[0, 0] == pytest.approx(0.01, rel=0.01)


def test_with_no_drift_the_filter_is_recursive_least_squares():
    y, x = _data()
    filtered = kalman.Kalman(np.zeros((2, 2)), np.full((2, 2), 1e8), np.zeros((2, 2)))
    kalman.run(y, x, filtered)
    for n in range(2):
        seen = np.isfinite(y[:, n])
        ols, *_ = np.linalg.lstsq(x[seen, n], y[seen, n], rcond=None)
        np.testing.assert_allclose(filtered.mean[n], ols, atol=1e-6)
        np.testing.assert_allclose(filtered.cov[n], np.linalg.inv(x[seen, n].T @ x[seen, n]),
                                   atol=1e-6)  # fmt: skip


def test_forecast_and_update_match_one_step_by_hand():
    filtered = kalman.Kalman(np.array([[1.0]]), np.array([[2.0]]), np.array([[1.0]]))
    x = np.array([[2.0]])
    forecast, scale = filtered.forecast(x)
    assert forecast[0] == 2.0
    assert scale[0] == 13.0  # 2 * (2 + 1) * 2 + 1
    filtered.update(np.array([15.0]), x)
    assert filtered.mean[0, 0] == pytest.approx(1 + 6 / 13 * 13)
    assert filtered.cov[0, 0, 0] == pytest.approx(3 - 36 / 13)


def test_a_missing_observation_or_regressor_keeps_the_state():
    filtered = _start(3, 1)
    filtered.update(np.array([np.nan, 1.0, 1.0]), np.array([[1.0], [np.nan], [1.0]]))
    assert filtered.mean[0, 0] == filtered.mean[1, 0] == 0.0
    assert filtered.cov[0, 0, 0] == filtered.cov[1, 0, 0] == 1.0
    assert filtered.mean[2, 0] > 0 and filtered.cov[2, 0, 0] < 1


def test_run_gives_each_times_values_from_before_it():
    y = np.array([[3.0], [np.nan], [5.0], [4.0]])
    with np.errstate(all="raise"):
        path = kalman.run(y, np.ones((4, 1, 1)), kalman.Kalman(np.zeros((1, 1)), np.ones((1, 1)),
                                                           np.zeros((1, 1))))  # fmt: skip
    assert path.coefficients[:, 0, 0] == pytest.approx([0, 1.5, 1.5, 8 / 3])
    assert path.forecast[:, 0] == pytest.approx([0, 1.5, 1.5, 8 / 3])
    assert path.scale[:, 0] == pytest.approx([2, 1.5, 1.5, 4 / 3])
    first, second = 9 / 2, 3.5**2 / 1.5
    assert math.isnan(path.noise[0, 0])
    assert path.noise[1:, 0] == pytest.approx([first, first, (first + second) / 2])
    one = -(math.log(first) + math.log(2)) / 2
    both = -(2 * math.log((first + second) / 2) + math.log(2) + math.log(1.5)) / 2
    assert path.score[:, 0] == pytest.approx([0, one, one, both])


def test_a_perfect_fit_has_a_score_of_zero():
    with np.errstate(all="raise"):
        path = kalman.run(np.zeros((3, 1)), np.ones((3, 1, 1)), _start(1, 1))
    assert path.score[:, 0].tolist() == [0.0, 0.0, 0.0]


def test_the_score_falls_by_the_log_of_the_datas_scale():
    y, x = np.array([[3.0], [1.0], [2.0]]), np.ones((3, 1, 1))
    small, large = (kalman.run(k * y, x, _start(1, 1)).score[:, 0] for k in (0.01, 1.0))
    assert small - large == pytest.approx([0.0, math.log(100), 2 * math.log(100)])


def test_select_finds_the_memory_of_the_data_for_each_series():
    rng = np.random.default_rng(3)
    steps = np.column_stack([rng.normal(size=1500) * 0.5, np.zeros(1500)])
    y = np.cumsum(steps, axis=0) + rng.normal(size=(1500, 2))
    x = np.ones((1500, 2, 1))
    starts = [_start(2, 1, m) for m in (1000.0, 2.0)]
    path, choice = kalman.select(y, x, starts)
    assert choice[0].tolist() == [0, 0]
    assert choice[-1].tolist() == [1, 0]
    fast, slow = (kalman.run(y, x, _start(2, 1, m)) for m in (2.0, 1000.0))
    for name in ("coefficients", "forecast", "scale", "noise", "score"):
        np.testing.assert_array_equal(getattr(path, name)[-1, 0], getattr(fast, name)[-1, 0])
        np.testing.assert_array_equal(getattr(path, name)[-1, 1], getattr(slow, name)[-1, 1])


def test_no_kalman_output_reads_a_later_value():
    y, x = _data()
    late_y, late_x = y.copy(), x.copy()
    late_y[200:] += 50.0
    late_x[201:] *= -3.0
    make = lambda: [_start(2, 2, m) for m in (5.0, 50.0, 500.0)]  # noqa: E731
    (path, choice), (after, chosen) = (
        kalman.select(*d, make()) for d in ((y, x), (late_y, late_x))
    )
    np.testing.assert_array_equal(choice[:201], chosen[:201])
    for name in ("coefficients", "forecast", "scale", "noise", "score"):
        np.testing.assert_array_equal(getattr(path, name)[:201], getattr(after, name)[:201])
    assert not np.array_equal(path.forecast[201:], after.forecast[201:])


def test_shrink_solves_the_moment_equation_and_weights_by_inverse_variance():
    x, v = np.array([1.0, 2.0, 4.0, 9.0]), np.array([0.5, 1.0, 1.0, 4.0])
    pool = shrinkage.shrink(x, v)
    w = 1 / (v + pool.spread)
    assert pool.mean == pytest.approx(w @ x / w.sum())
    assert w @ (x - pool.mean) ** 2 == pytest.approx(3.0)
    np.testing.assert_allclose(pool.weights, pool.spread / (pool.spread + v))
    np.testing.assert_allclose(pool.shrunk, pool.mean + pool.weights * (x - pool.mean))
    np.testing.assert_allclose(pool.variances, pool.weights * v)


def test_shrink_reproduces_the_worked_examples_of_paule_and_mandel():
    two = shrinkage.shrink([1.533, 16.55], [0.0238, 0.0625])
    assert two.spread == pytest.approx(112.7120, abs=1e-4)
    assert two.mean == pytest.approx(9.0402, abs=1e-4)
    # The heat of vaporisation of cadmium. The paper prints the variances in whole thousands.
    cadmium = shrinkage.shrink([27044, 26022, 26340, 26787, 26796], [3e3, 76e3, 464e3, 3e3, 14e3])
    assert cadmium.spread == pytest.approx(105e3, abs=500)
    assert cadmium.mean == pytest.approx(26713, abs=1)


def test_shrink_with_equal_variances_takes_the_noise_off_the_sample_variance():
    pool = shrinkage.shrink([0.0, 2.0, 4.0], [1.0, 1.0, 1.0])
    assert pool.mean == pytest.approx(2.0)
    assert pool.spread == pytest.approx(3.0)
    assert pool.shrunk == pytest.approx([0.5, 2.0, 3.5])


def test_shrink_toward_a_known_mean_counts_every_unit():
    pool = shrinkage.shrink([1.0, 3.0], [1.0, 1.0], mean=0.0)
    assert pool.mean == 0.0
    assert pool.spread == pytest.approx(4.0)
    assert pool.shrunk == pytest.approx([0.8, 2.4])
    assert shrinkage.shrink([3.0], [1.0], mean=0.0).spread == pytest.approx(8.0)


def test_estimates_no_further_apart_than_their_noise_all_move_to_the_mean():
    pool = shrinkage.shrink([0.0, 1.0], [1.0, 3.0])
    assert pool.spread == 0.0
    assert pool.mean == pytest.approx(0.25)
    assert pool.shrunk == pytest.approx([0.25, 0.25])
    assert pool.weights.tolist() == pool.variances.tolist() == [0.0, 0.0]


def test_a_spread_of_exactly_the_noise_is_zero():
    assert shrinkage.shrink([0.0, 2.0], [2.0, 2.0]).spread == 0.0


def test_a_known_mean_far_from_the_estimates_is_still_solved():
    assert shrinkage.shrink([3.0, 5.0], [1.0, 1.0], mean=-4.0).spread == pytest.approx(64.0)


def test_shrinkage_cuts_the_error_of_noisy_estimates():
    rng = np.random.default_rng(5)
    truth = rng.normal(1.0, 0.3, size=20_000)
    v = rng.uniform(0.05, 0.5, size=20_000)
    noisy = truth + rng.normal(size=20_000) * np.sqrt(v)
    pool = shrinkage.shrink(noisy, v)
    assert pool.spread == pytest.approx(0.09, rel=0.1)
    assert ((pool.shrunk - truth) ** 2).mean() < 0.5 * ((noisy - truth) ** 2).mean()
    assert ((pool.shrunk - truth) ** 2).mean() == pytest.approx(pool.variances.mean(), rel=0.05)


def test_shrink_refuses_what_it_cannot_shrink():
    with pytest.raises(ValueError, match="2 estimates and 1 variances"):
        shrinkage.shrink([1.0, 2.0], [1.0])
    with pytest.raises(ValueError, match=r"1 unit\(s\): too few to shrink"):
        shrinkage.shrink([1.0], [1.0])
    with pytest.raises(ValueError, match=r"0 unit\(s\)"):
        shrinkage.shrink([], [], mean=0.0)
    for bad in (0.0, -1.0, math.inf, math.nan):
        with pytest.raises(ValueError, match="^each variance must be positive and finite$"):
            shrinkage.shrink([1.0, 2.0], [1.0, bad])


def test_rates_take_their_noise_at_the_pooled_rate():
    pool = shrinkage.rates([0, 30, 90], [10, 100, 100])
    p = 120 / 210
    same = shrinkage.shrink([0.0, 0.3, 0.9], [p * (1 - p) / n for n in (10, 100, 100)])
    np.testing.assert_allclose(pool.shrunk, same.shrunk)
    assert 0 < pool.shrunk[0] < 0.3
    assert pool.weights[0] < pool.weights[1] == pool.weights[2]


def test_rates_that_all_agree_are_the_pooled_rate():
    for successes, rate in (([0, 0], 0.0), ([5, 8], 1.0)):
        pool = shrinkage.rates(successes, [5, 8])
        assert (pool.mean, pool.spread) == (rate, 0.0)
        assert pool.shrunk.tolist() == [rate, rate]
        assert pool.weights.tolist() == pool.variances.tolist() == [0.0, 0.0]


def test_rates_refuse_impossible_counts():
    with pytest.raises(ValueError, match="1 successes and 2 trials"):
        shrinkage.rates([1], [1, 2])
    for successes, trials in (([0, 1], [0, 2]), ([-1, 1], [2, 2]), ([3, 1], [2, 2])):
        with pytest.raises(
            ValueError, match="^each unit needs trials, and from 0 to that many successes$"
        ):
            shrinkage.rates(successes, trials)
    for empty in ([], [0]):
        with pytest.raises(ValueError, match="too few to shrink"):
            shrinkage.rates(empty, [4] * len(empty))
    assert shrinkage.rates([1, 1], [1, 2]).mean > 0


def test_har_gives_the_day_the_week_and_the_month_only_with_a_full_month():
    values = [float(i) for i in range(30)]
    out = har.har(values)
    assert out[: har.MONTH - 1] == [None] * (har.MONTH - 1)
    assert out[har.MONTH - 1] == (21.0, 19.0, 10.5)
    assert out[29] == (29.0, 27.0, 18.5)
    gap = [*values[:25], None, *values[26:]]
    assert har.har(gap)[29] is None and har.har(gap)[24] == out[24]


def test_walk_forward_fits_only_earlier_days_and_recovers_the_coefficients():
    rng = np.random.default_rng(1)
    days = np.repeat(np.arange(100), 5)
    x = rng.normal(size=(500, 2))
    y = 1.0 + 2.0 * x[:, 0] - 0.5 * x[:, 1]
    forecast, fits = har.walk_forward(days, x, y, first=40, step=21)
    assert np.isnan(forecast[days < 40]).all() and not np.isnan(forecast[days >= 40]).any()
    assert [f.start for f in fits] == [40, 61, 82]
    assert [f.rows for f in fits] == [200, 305, 410]
    assert fits[0].coefficients == pytest.approx((1.0, 2.0, -0.5))
    assert fits[0].variance == pytest.approx(0.0, abs=1e-20)
    np.testing.assert_allclose(forecast[days >= 40], y[days >= 40])
    # A target that jumps from day 61 on is unseen by the fit of the block from 40.
    jump = y + 10.0 * (days >= 61)
    seen, _ = har.walk_forward(days, x, jump, first=40, step=21)
    np.testing.assert_allclose(seen[(days >= 40) & (days < 61)], y[(days >= 40) & (days < 61)])
    with pytest.raises(ValueError, match="rows to fit"):
        har.walk_forward(days, x, y, first=0)


def test_walk_forward_skips_a_block_with_no_rows():
    days = np.array([0, 1, 2, 3, 30, 31])
    x = np.arange(6.0).reshape(-1, 1)
    forecast, fits = har.walk_forward(days, x, 2 * x[:, 0], first=3, step=5)
    assert [f.start for f in fits] == [3, 28]
    assert forecast[-1] == pytest.approx(10.0)


def test_a_fit_has_a_row_for_a_day_alone_at_the_start_of_its_block():
    x = np.arange(6.0).reshape(-1, 1)
    forecast, fits = har.walk_forward([0, 1, 2, 3, 8, 13], x, 2 * x[:, 0], first=3, step=5)
    assert [(f.start, f.rows) for f in fits] == [(3, 3), (8, 4), (13, 5)]
    assert forecast[3:] == pytest.approx([6.0, 8.0, 10.0])
    assert har.walk_forward([0, 1], x[:2], x[:2, 0], first=3)[1] == []


def _variances(n: int = 200) -> list[float | None]:
    """A persistent variance series."""
    rng = np.random.default_rng(7)
    level, out = 0.0, []
    for e in rng.normal(size=n):
        level = 0.9 * level + 0.3 * e
        out.append(math.exp(level - 9.0))
    return out


def test_variance_is_the_log_normal_mean_of_the_blocks_own_fit():
    values = _variances()
    logs = [math.log(v) for v in values]
    out = har.variance(values, first=100, step=30)
    assert out[:100] == [None] * 100 and None not in out[100:]
    for i, start in ((100, 100), (129, 100), (130, 130), (199, 190)):
        rows = [(1.0, *f) for f in har.har(logs)[21:start]]
        beta, *_ = np.linalg.lstsq(np.array(rows), np.array(logs[22 : start + 1]), rcond=None)
        s2 = (np.array(logs[22 : start + 1]) - np.array(rows) @ beta).var()
        assert out[i] == pytest.approx(math.exp(np.dot(beta, (1.0, *har.har(logs)[i])) + s2 / 2))
    assert har.variance(values, first=100)[121] != out[121]  # the default step refits at 121


def test_no_variance_forecast_reads_a_later_value():
    values = _variances()
    out = har.variance(values, first=60)
    for late in ([v * 40 for v in values[150:]], [None] * 50):
        assert har.variance([*values[:150], *late], first=60)[:150] == out[:150]


def test_a_day_with_no_variance_gives_no_forecast_for_its_month():
    values = _variances()
    for gap in (None, 0.0):
        out = har.variance([*values[:120], gap, *values[121:]], first=60)
        assert out[119] is not None and out[120:142] == [None] * 22 and out[142] is not None
    assert har.variance(values[:50], first=60) == [None] * 50


def test_variance_refuses_a_first_fit_with_too_few_days():
    with pytest.raises(ValueError, match="the block from day 25 has 4 rows to fit"):
        har.variance(_variances(), first=25)
    assert har.variance(_variances(), first=26)[26] is not None
