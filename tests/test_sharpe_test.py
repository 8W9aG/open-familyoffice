"""Ledoit & Wolf's test for a difference of Sharpe ratios (#238)."""

import math
import random
import statistics

import pytest

from open_familyoffice.evaluation.stats import sharpe_test as st


def pair(n=120, seed=1, shift=0.0):
    rng = random.Random(seed)
    a = [rng.gauss(0.01 + shift, 0.05) for _ in range(n)]
    b = [0.5 * x + rng.gauss(0.005, 0.04) for x in a]
    return a, b


def sharpe(x):
    return statistics.fmean(x) / statistics.pstdev(x)


def test_the_difference_is_of_the_two_sharpe_ratios_with_divisor_t():
    a, b = pair()
    assert st.difference(a, b) == pytest.approx(sharpe(a) - sharpe(b))


def test_the_gradient_matches_finite_differences():
    m = (0.01, 0.02, 0.003, 0.002)
    grad = st.gradient(m)
    for k in range(4):
        h = 1e-7
        up = list(m)
        up[k] += h
        down = list(m)
        down[k] -= h
        numeric = (st._delta(tuple(up)) - st._delta(tuple(down))) / (2 * h)
        assert grad[k] == pytest.approx(numeric, rel=1e-5)


def test_the_kernels_weights():
    assert st.parzen(0.0) == 1.0
    assert st.parzen(0.25) == pytest.approx(1 - 6 / 16 + 6 / 64)
    assert st.parzen(-0.5) == pytest.approx(0.25)
    assert st.parzen(0.75) == pytest.approx(2 * 0.25**3)
    assert st.parzen(1.0) == 0.0 and st.parzen(1.5) == 0.0
    assert st.quadratic_spectral(0.0) == 1.0
    z = 6 * math.pi / 5
    assert st.quadratic_spectral(1.0) == pytest.approx(
        25 / (12 * math.pi**2) * (math.sin(z) / z - math.cos(z))
    )
    assert set(st.KERNELS) == {"parzen", "qs"}
    assert st.KERNELS["parzen"][1] == 2.6614 and st.KERNELS["qs"][1] == 1.3221


def test_with_no_lags_the_hac_error_is_the_iid_delta_method_error():
    a, b = pair()
    m = st._moments(a, b)
    y = st._series(a, b, m)
    n = len(a)
    psi = st.psi_hac(y, "parzen", width=0.0)
    gamma0 = [[sum(r[p] * r[q] for r in y) / n * n / (n - 4) for q in range(4)] for p in range(4)]
    flat = [v for row in gamma0 for v in row]
    assert [v for row in psi for v in row] == pytest.approx(flat)
    assert [v for row in st.psi_hac(y, "qs", width=0.0) for v in row] == pytest.approx(flat)


def test_the_hac_sums_both_sides_of_each_lag():
    y = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]] + [[0.0] * 4] * 4
    psi = st.psi_hac(y, "parzen", width=2.0)  # lag 1 has weight parzen(0.5) = 0.25
    assert psi[0][1] == pytest.approx(0.25 / 6 * 6 / 2)
    assert psi[1][0] == pytest.approx(psi[0][1])
    assert psi[0][0] == pytest.approx(1 / 6 * 6 / 2)


def test_andrews_bandwidth_follows_its_formula():
    rng = random.Random(3)
    y = [[rng.gauss(0, 1) for _ in range(4)] for _ in range(200)]
    top = bottom = 0.0
    for a in range(4):
        x = [r[a] for r in y]
        rho = sum(x[t] * x[t - 1] for t in range(1, 200)) / sum(
            x[t - 1] ** 2 for t in range(1, 200)
        )
        s4 = statistics.fmean([(x[t] - rho * x[t - 1]) ** 2 for t in range(1, 200)]) ** 2
        top += 4 * rho**2 * s4 / (1 - rho) ** 8
        bottom += s4 / (1 - rho) ** 4
    assert st.bandwidth(y, 2.6614) == pytest.approx(2.6614 * (top / bottom * 200) ** 0.2)


def test_the_bandwidth_of_a_series_with_a_zero_column_is_finite():
    y = [[0.0, 1.0 * (t % 2), 0.5, 0.1 * t] for t in range(10)]
    assert math.isfinite(st.bandwidth(y, 2.6614))


def test_the_hac_test_gives_a_two_sided_normal_p_value():
    a, b = pair()
    test = st.hac_test(a, b)
    z = abs(test.delta) / test.se
    assert test.p_value == pytest.approx(2 * (1 - statistics.NormalDist().cdf(z)))
    shifted = st.hac_test(a, b, null=test.delta)
    assert shifted.p_value == pytest.approx(1.0)
    assert st.hac_test(a, b, kernel="qs").se != test.se


def test_an_unknown_kernel_is_refused():
    a, b = pair()
    with pytest.raises(ValueError, match="no kernel"):
        st.hac_test(a, b, kernel="bartlett")


@pytest.mark.parametrize(
    ("a", "b", "match"),
    [
        ([1.0] * 10, [1.0] * 9, "differ in length"),
        ([1.0, 2.0] * 2 + [3.0], [1.0, 2.0] * 2 + [3.0], "at least 6"),
        ([1.0, 2.0] * 3 + [math.nan], [1.0, 2.0] * 3 + [1.0], "finite"),
        ([1.0] * 8, [1.0, 2.0] * 4, "doesn't vary"),
        ([1.0, 2.0] * 4, [3.0] * 8, "doesn't vary"),
    ],
)
def test_malformed_series_are_refused(a, b, match):
    with pytest.raises(ValueError, match=match):
        st.difference(a, b)


def test_six_periods_are_enough():
    assert math.isfinite(
        st.difference([1.0, 2.0, 1.5, 3.0, 2.5, 1.0], [2.0, 1.0, 3.0, 1.0, 2.0, 2.5])
    )


def test_the_bootstrap_is_reproducible_and_its_p_value_counts_the_observed_sample():
    a, b = pair()
    first = st.bootstrap_test(a, b, 4, reps=199, seed=7)
    assert first == st.bootstrap_test(a, b, 4, reps=199, seed=7)
    assert first.delta == st.hac_test(a, b).delta and first.se == st.hac_test(a, b).se
    assert 1 / 200 <= first.p_value <= 1
    assert round(first.p_value * 200) == pytest.approx(first.p_value * 200)
    one = st.bootstrap_test(a, b, 4, reps=1, seed=7)
    assert one.p_value in (0.5, 1.0)


def test_the_bootstrap_rejects_a_clear_difference_and_not_a_true_null():
    a, b = pair(n=480, shift=0.05)  # a far better Sharpe ratio for a
    assert st.bootstrap_test(a, b, 2, reps=199, seed=1).p_value < 0.01
    at_null = st.bootstrap_test(a, b, 2, reps=199, seed=1, null=st.difference(a, b))
    assert at_null.p_value > 0.5


def test_a_bootstrap_sample_with_no_spread_counts_against_the_null():
    a = [0.0] * 5 + [1.0]
    b = [1.0, 2.0, 1.5, 3.0, 2.5, 1.0]
    test = st.bootstrap_test(a, b, 1, reps=400, seed=2)
    assert test.p_value > 0.3  # many samples miss the one non-zero return


def test_the_bootstrap_refuses_bad_settings():
    a, b = pair()
    with pytest.raises(ValueError, match="reps"):
        st.bootstrap_test(a, b, 4, reps=0, seed=1)
    with pytest.raises(ValueError, match="block"):
        st.bootstrap_test(a, b, 121, reps=1, seed=1)


def test_the_block_estimate_of_psi_uses_whole_blocks_only():
    y = [[1.0, 0.0, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0], [5.0, 0.0, 0.0, 0.0]]
    psi = st._psi_blocks(y, 2)  # one block of two; the third row is left out
    assert psi[0][0] == pytest.approx((2 / math.sqrt(2)) ** 2)
    assert st._psi_blocks(y, 1)[0][0] == pytest.approx((1 + 1 + 25) / 3)


def test_the_size_stays_near_five_percent_for_iid_normal_returns():
    """Table 1: the time-series bootstrap rejected 4.8% of true nulls (normal, i.i.d.)."""
    rejected = 0
    sims = 60
    for s in range(sims):
        rng = random.Random(100 + s)
        a = [rng.gauss(0.005, 0.04) for _ in range(60)]
        b = [rng.gauss(0.005, 0.04) for _ in range(60)]
        rejected += st.bootstrap_test(a, b, 1, reps=39, seed=s).p_value <= 0.05
    assert rejected / sims <= 0.15  # 5% ± about 3 standard errors at 60 simulations


def test_the_hac_size_is_near_five_percent_for_iid_normal_returns():
    """Table 1: the HAC test rejected 5.3% of true nulls (normal, i.i.d.)."""
    rejected = 0
    for s in range(300):
        rng = random.Random(1000 + s)
        a = [rng.gauss(0.005, 0.04) for _ in range(120)]
        b = [rng.gauss(0.005, 0.04) for _ in range(120)]
        rejected += st.hac_test(a, b).p_value <= 0.05
    assert 0.02 <= rejected / 300 <= 0.10


def test_the_var1_fit_recovers_a_known_system():
    rng = random.Random(5)
    a, b = [0.0], [0.0]
    for _ in range(3000):
        a.append(0.1 + 0.5 * a[-1] - 0.2 * b[-1] + rng.gauss(0, 0.1))
        b.append(-0.05 + 0.3 * a[-2 if len(a) > 1 else -1] + 0.1 * b[-1] + rng.gauss(0, 0.1))
    coef, resid = st._var1(a, b)
    assert coef[0] == pytest.approx([0.1, 0.5, -0.2], abs=0.03)
    assert len(resid) == len(a) - 1
    assert resid[0][0] == pytest.approx(a[1] - st._fit(coef[0], a[0], b[0]))
    assert resid[5][1] == pytest.approx(b[6] - st._fit(coef[1], a[5], b[5]))
    assert st._fit([1.0, 2.0, 3.0], 10.0, 100.0) == 321.0


def test_solve_handles_a_pivot_and_refuses_a_singular_system():
    assert st._solve([[0.0, 1.0], [1.0, 0.0]], [2.0, 3.0]) == pytest.approx([3.0, 2.0])
    m = [[1.0, 0.0, 0.0], [2.0, 1.0, 0.0], [0.0, 0.0, 1.0]]  # the largest pivot isn't last
    assert st._solve(m, [1.0, 3.0, 4.0]) == pytest.approx([1.0, 1.0, 4.0])
    with pytest.raises(ValueError, match="singular"):
        st._solve([[1.0, 2.0], [2.0, 4.0]], [1.0, 2.0])


def test_calibration_returns_one_of_the_blocks_reproducibly():
    a, b = pair(n=40)
    first = st.calibrate_block(a, b, blocks=(1, 2, 4), sims=4, reps=19, seed=3)
    assert first in (1, 2, 4)
    assert first == st.calibrate_block(a, b, blocks=(1, 2, 4), sims=4, reps=19, seed=3)
    assert st.calibrate_block(a, b, blocks=(2,), sims=1, reps=9, seed=3, burn=0) == 2


def test_calibration_picks_the_block_whose_rate_is_nearest_alpha(monkeypatch):
    a, b = pair(n=40)
    p_values = {1: [0.0] * 4, 2: [0.0, 0.5, 0.5, 0.5], 4: [0.5] * 4}  # rates 1, 0.25 and 0
    calls = {size: iter(ps * 3) for size, ps in p_values.items()}

    def fake(sa, sb, size, **kw):
        return st.Difference(0.0, 1.0, next(calls[size]))

    monkeypatch.setattr(st, "bootstrap_test", fake)
    assert st.calibrate_block(a, b, blocks=(1, 2, 4), alpha=0.05, sims=4, seed=1) == 4
    assert st.calibrate_block(a, b, blocks=(1, 2, 4), alpha=0.2, sims=4, seed=1) == 2
    assert st.calibrate_block(a, b, blocks=(1, 4), alpha=0.5, sims=4, seed=1) == 1  # a tie


@pytest.mark.parametrize(
    "kwargs",
    [{"blocks": ()}, {"alpha": 0.0}, {"alpha": 1.0}, {"sims": 0}, {"burn": -1}],
)
def test_calibration_refuses_bad_settings(kwargs):
    a, b = pair(n=40)
    with pytest.raises(ValueError, match="need blocks"):
        st.calibrate_block(a, b, seed=1, **({"sims": 1, "reps": 1} | kwargs))


def test_psi_defaults_to_the_parzen_kernel():
    a, b = pair()
    y = st._series(a, b, st._moments(a, b))
    assert st.psi_hac(y) == st.psi_hac(y, "parzen")


def test_calibration_passes_its_settings_and_reproducible_seeds_to_each_test(monkeypatch):
    a, b = pair(n=40)
    seen = []

    def fake(sa, sb, size, **kw):
        seen.append((size, kw["reps"], kw["seed"], kw["null"]))
        return st.Difference(0.0, 1.0, 1.0)

    monkeypatch.setattr(st, "bootstrap_test", fake)
    st.calibrate_block(a, b, blocks=(1, 2), sims=50, seed=9)
    first = list(seen)
    assert {r for _, r, _, _ in first} == {199}  # the default reps
    assert all(0 <= s < 2**31 for _, _, s, _ in first)
    assert all(n == st.difference(a, b) for _, _, _, n in first)
    seen.clear()
    st.calibrate_block(a, b, blocks=(1, 2), sims=50, seed=9, reps=7)
    assert [s for _, _, s, _ in seen] == [s for _, _, s, _ in first]
    assert {r for _, r, _, _ in seen} == {7}


def test_a_unit_root_column_adds_no_weight_to_the_bandwidth():
    rng = random.Random(4)
    y = [[rng.gauss(0, 1), 1.0, rng.gauss(0, 1), rng.gauss(0, 1)] for _ in range(50)]
    without = [[r[0], 0.0, r[2], r[3]] for r in y]
    assert st.bandwidth(y, 2.6614) == pytest.approx(st.bandwidth(without, 2.6614))


def test_a_pseudo_series_runs_from_the_first_pair_with_drawn_residuals():
    coef = [[0.0, 0.5, 0.0], [0.1, 0.0, 0.2]]
    resid = [[0.01 * i, -0.02 * i] for i in range(9)]
    sa, sb = st._pseudo((1.0, 2.0), coef, resid, 10, random.Random(3), 3, 0)
    rng = random.Random(3)
    draws = st.circular(9, 3, rng) + st.circular(9, 3, rng)
    a, b = [1.0], [2.0]
    for e in draws[:9]:
        a, b = (
            a + [st._fit(coef[0], a[-1], b[-1]) + resid[e][0]],
            b + [st._fit(coef[1], a[-1], b[-1]) + resid[e][1]],
        )
    assert (sa, sb) == (a, b)
    long_a, _ = st._pseudo((1.0, 2.0), coef, resid, 10, random.Random(3), 3, 25)
    assert len(long_a) == 10 and long_a[0] != 1.0


def test_a_p_value_at_alpha_is_a_rejection(monkeypatch):
    a, b = pair(n=40)
    monkeypatch.setattr(
        st,
        "bootstrap_test",
        lambda sa, sb, size, **kw: st.Difference(0.0, 1.0, 0.05 if size == 1 else 1.0),
    )
    assert st.calibrate_block(a, b, blocks=(1, 2), alpha=0.05, sims=2, seed=1) == 2


def test_a_short_bandwidth_still_weighs_the_first_lags():
    a, b = pair()
    y = st._series(a, b, st._moments(a, b))
    assert st.psi_hac(y, "qs", width=0.5) != st.psi_hac(y, "qs", width=0.0)


def test_samples_with_no_spread_count_once_each():
    a = [0.0] * 11 + [1.0]
    b = [1.0, 2.0, 1.5, 3.0, 2.5, 1.0] * 2
    # A null far from Δ: no sample with spread reaches d, so only those without count.
    test = st.bootstrap_test(a, b, 1, reps=200, seed=4, null=100.0)
    rng = random.Random(4)
    flat = 0
    for _ in range(200):
        idx = st.circular(12, 1, rng)
        flat += len({a[i] for i in idx}) == 1 or len({b[i] for i in idx}) == 1
    assert flat > 0 and test.p_value == pytest.approx((1 + flat) / 201)


def test_calibration_defaults_follow_the_paper(monkeypatch):
    a, b = pair(n=40)
    calls = []
    real = st._pseudo

    def spy(start, coef, resid, n, rng, average, burn):
        calls.append((average, burn))
        return real(start, coef, resid, n, rng, average, burn)

    monkeypatch.setattr(st, "_pseudo", spy)
    monkeypatch.setattr(st, "bootstrap_test", lambda *x, **kw: st.Difference(0.0, 1.0, 1.0))
    st.calibrate_block(a, b, blocks=(1,), seed=1)
    assert len(calls) == 1000 and set(calls) == {(5, 50)}
    assert st.BLOCKS == (1, 2, 4, 6, 8, 10)


def test_each_pseudo_series_starts_from_the_data_first_pair(monkeypatch):
    a, b = pair(n=40)
    starts = []
    real = st._pseudo

    def spy(start, *args):
        starts.append(start)
        return real(start, *args)

    monkeypatch.setattr(st, "_pseudo", spy)
    monkeypatch.setattr(st, "bootstrap_test", lambda *x, **kw: st.Difference(0.0, 1.0, 1.0))
    st.calibrate_block(a, b, blocks=(1,), sims=2, seed=1)
    assert starts == [(a[0], b[0])] * 2
