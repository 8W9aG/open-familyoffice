"""PBO and the sensitivity profile, SPA_c and StepM, and the bootstraps behind them (#11)."""

import inspect
import math
import random
import re
import statistics
import warnings

import numpy as np
import pytest

from open_familyoffice.evaluation.stats import selection
from open_familyoffice.evaluation.stats.bootstrap import circular, circular_batch, stationary
from open_familyoffice.evaluation.stats.metrics import long_run_variance
from open_familyoffice.evaluation.stats.overfitting import (
    Pbo,
    Profile,
    _relative_rank,
    _score,
    pbo,
    sensitivity,
)
from open_familyoffice.evaluation.stats.selection import Spa, recentred, spa, stepm


def _noise(trials, n, seed):
    r = random.Random(seed)
    return [[r.gauss(0, 1) for _ in range(n)] for _ in range(trials)]


# The bootstraps


def test_circular_blocks_are_consecutive_and_wrap():
    idx = circular(5, 3, random.Random(4))
    assert len(idx) == 5
    assert all(b == (a + 1) % 5 for a, b in zip(idx[0:3], idx[1:3], strict=False))
    assert circular(3, 3, random.Random(0)) in ([0, 1, 2], [1, 2, 0], [2, 0, 1])


def test_stationary_blocks_have_mean_length_one_over_q():
    rng = random.Random(2)
    idx = [i for _ in range(200) for i in stationary(100, 0.25, rng)]
    breaks = sum(b != (a + 1) % 100 for a, b in zip(idx, idx[1:], strict=False))
    assert len(idx) / (breaks + 1) == pytest.approx(4.0, rel=0.1)  # 1/q = 4
    assert stationary(4, 1.0, random.Random(0)) == stationary(4, 1.0, random.Random(0))
    assert len(stationary(1, 0.5, random.Random(0))) == 1


@pytest.mark.parametrize(("fn", "args", "message"), [
    (circular, (0, 1), "n 0 and block 1: need n ≥ 1 and 1 ≤ block ≤ n"),
    (circular, (3, 4), "n 3 and block 4: need n ≥ 1 and 1 ≤ block ≤ n"),
    (circular, (3, 0), "n 3 and block 0: need n ≥ 1 and 1 ≤ block ≤ n"),
    (stationary, (0, 0.5), "n 0 and q 0.5: need n ≥ 1 and 0 < q ≤ 1"),
    (stationary, (3, 0.0), "n 3 and q 0.0: need n ≥ 1 and 0 < q ≤ 1"),
    (stationary, (3, 1.5), "n 3 and q 1.5: need n ≥ 1 and 0 < q ≤ 1"),
])  # fmt: skip
def test_the_bootstraps_refuse_bad_settings(fn, args, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        fn(*args, random.Random(0))


# PBO


def test_relative_rank_averages_ties():
    assert _relative_rank([1.0, 2.0, 3.0], 2) == pytest.approx(3 / 4)  # highest of 3
    assert _relative_rank([1.0, 2.0, 3.0], 0) == pytest.approx(1 / 4)
    assert _relative_rank([2.0, 2.0, 1.0], 0) == pytest.approx(2.5 / 4)  # tied for 2nd and 3rd


def test_pbo_is_low_when_one_trial_dominates():
    rows = _noise(10, 160, seed=3)
    rows[4] = [x + 1.0 for x in rows[4]]
    result = pbo(rows, s=8)
    assert result.pbo == 0.0 and result.blocks == 8
    assert len(result.logits) == math.comb(8, 4)
    assert all(x > 0 for x in result.logits)


def test_pbo_on_noise_averages_a_half():
    """With no skill, the in-sample best is a random draw out of sample: PBO ≈ 0.5 on average."""
    values = [pbo(_noise(10, 80, seed), s=4).pbo for seed in range(60)]
    assert statistics.fmean(values) == pytest.approx(0.5, abs=0.1)


def test_pbo_by_hand():
    """Two trials, four times, s = 2: in sample [0, 1], out of sample [2, 3], and back."""
    rows = [[1.0, 3.0, 1.0, 2.0], [2.0, 2.5, 2.0, 2.2]]
    # Trial 1 has the higher Sharpe ratio on both halves, so it is best in and out of sample.
    result = pbo(rows, s=2)
    # Out of sample it ranks 2nd of 2, so ω̄ = 2/3 and λ = ln 2, in both splits.
    assert result == Pbo(0.0, (pytest.approx(math.log(2)),) * 2, 2)


def test_a_middle_rank_has_a_logit_of_zero_and_counts_as_overfit():
    """The in-sample best ranks 2nd of 3 out of sample in both splits: ω̄ = 0.5, λ = 0."""
    rows = [[3.0, 2.0], [2.0, 3.0], [1.0, 1.0]]

    def total(r, times, n):
        return sum(r[n][t] for t in times)

    result = pbo(rows, s=2, metric=total)
    assert result.logits == (0.0, 0.0) and result.pbo == 1.0


def test_pbo_scores_a_trial_with_no_ratio_lowest():
    rows = [[1.0, 1.0, 1.0, 1.0], [0.1, 0.3, 0.2, 0.4]]  # the first has no spread
    result = pbo(rows, s=2)
    assert result.pbo == 0.0  # the second is best in sample, and best out of sample


def test_pbo_takes_a_metric():
    rows = [[1.0, 1.0, 1.0, 1.0], [0.0, 0.0, 0.0, 0.0]]

    def mean(r, times, n):
        return sum(r[n][t] for t in times)

    assert pbo(rows, s=2, metric=mean).pbo == 0.0


def test_pbo_uses_sixteen_blocks_by_default():
    assert pbo(_noise(2, 32, seed=1)).blocks == 16
    assert len(pbo(_noise(2, 32, seed=1)).logits) == 12_870


def test_fast_pbo_matches_scalar_sharpe_across_edge_cases():
    """Vectorized PBO matches scalar Sharpe on uneven blocks, ties, constants and mixed scales."""
    rng = random.Random(17)
    base = _noise(5, 53, seed=7)
    cases = [
        (base, 8),  # uneven block lengths
        ([base[0], list(base[0]), base[1]], 6),  # tied trials
        ([[0.1] * 8, [0.1, 0.2, 0.1, 0.3, 0.2, 0.4, 0.1, 0.5]], 4),  # non-dyadic constant row
        (
            [
                [0.0, 0.0, 1e6, 1e6 + 1.0, 1e6, 1e6 + 2.0, 0.0, 0.0],
                [0.0, 0.0, 1e6, 1e6 + 1.5, 1e6, 1e6 + 1.0, 0.0, 0.0],
                [0.1] * 8,
            ],
            4,
        ),  # extreme mixed scale between blocks
        (
            [
                [1e8 + x for x in (0.0, 1.0, 0.5, 2.0, 0.2, 1.5, 0.3, 1.1)],
                [1e8 + x for x in (0.0, 1.5, 0.4, 1.2, 0.1, 2.0, 0.2, 1.8)],
            ],
            4,
        ),  # large constant offset where naive E[X^2] - E[X]^2 loses precision
        ([[1.0, 2.0], [3.0, 4.0]], 2),  # 1 observation per block -> every Sharpe is -inf
        ([[rng.gauss(0.2, 1.0) for _ in range(11)] for _ in range(4)], 4),  # small uneven blocks
    ]
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        for rows, s in cases:
            fast = pbo(rows, s=s)
            ref = pbo(rows, s=s, metric=lambda r, times, n: _score(r, times, n))
            assert fast.pbo == pytest.approx(ref.pbo)
            assert fast.logits == pytest.approx(ref.logits)
            assert fast.blocks == ref.blocks


def test_fast_pbo_uses_exact_between_and_within_block_variance():
    """Sharpe ranking distinguishes within-block and between-block spread on uneven blocks."""
    # Trial 0 has low within-block spread and high between-block jump; trial 1 reverses that.
    rows = [
        [1.0, 1.01, 1.0, 1.01, 2.0, 2.01, 2.0, 2.01, 3.0],
        [0.5, 2.5, 0.5, 2.5, 1.5, 1.5, 1.5, 1.5, 1.5],
        [1.0, 1.2, 1.1, 1.3, 1.2, 1.4, 1.3, 1.5, 1.4],
    ]
    fast = pbo(rows, s=4)
    ref = pbo(rows, s=4, metric=lambda r, times, n: _score(r, times, n))
    assert fast == ref


@pytest.mark.parametrize(("rows", "s", "message"), [
    ([[0.1, 0.2]], 2, "1 trial(s): PBO needs at least 2"),
    ([[0.1, 0.2, 0.3], [0.1, 0.2]], 2, "the trials' rows differ in length: use the shared times"),
    ([[0.1, 0.2, 0.3], [0.3, 0.2, 0.1]], 3, "s 3 is not an even number of at least 2"),
    ([[0.1, 0.2, 0.3], [0.3, 0.2, 0.1]], 0, "s 0 is not an even number of at least 2"),
    ([[0.1, 0.2], [0.3, 0.2]], 4, "4 parts of 2 observations: each part needs one"),
])  # fmt: skip
def test_pbo_refuses_what_it_cant_compute(rows, s, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        pbo(rows, s=s)


# The sensitivity profile


def test_a_plateau_and_a_peak():
    plateau = {
        (1.0, 1.0): 0.9,
        (1.0, 2.0): 1.0,
        (2.0, 1.0): 0.95,
        (2.0, 2.0): 0.92,
        (3.0, 2.0): 0.2,
    }
    p = sensitivity(plateau, baseline=0.5)
    assert p.beats == pytest.approx(4 / 5) and p.best == 1.0
    # The best (1, 2) has neighbours (2, 2) and (1, 1): its plateau averages 0.94.
    assert p.best_neighbours == pytest.approx((1.0 + 0.92 + 0.9) / 3)
    values = list(plateau.values())
    assert p.mean == pytest.approx(statistics.fmean(values))
    assert p.sd == pytest.approx(statistics.stdev(values))
    assert p.best_z == pytest.approx((1.0 - p.mean) / p.sd)
    peak = sensitivity({(1.0,): 0.0, (2.0,): 2.0, (3.0,): 0.0, (4.0,): 0.1}, baseline=0.5)
    assert peak.beats == pytest.approx(1 / 4)
    assert peak.best_neighbours == pytest.approx(2 / 3)  # a lone spike


def test_a_set_level_with_the_baseline_doesnt_beat_it():
    p = sensitivity({(1.0,): 0.5, (2.0,): 0.8, (3.0,): 0.2}, baseline=0.5)
    assert p.beats == pytest.approx(1 / 3)


def test_the_best_set_at_an_edge_has_one_neighbour_on_that_axis():
    p = sensitivity({(1.0,): 1.0, (2.0,): 0.4, (3.0,): 0.1}, baseline=0.0)
    assert p.best_neighbours == pytest.approx(0.7)
    assert p == Profile(1.0, pytest.approx(0.5), p.sd, 1.0, p.best_z, pytest.approx(0.7))


@pytest.mark.parametrize(("grid", "message"), [
    ({(1.0,): 0.5}, "1 parameter set(s): a profile needs at least 2"),
    ({(1.0,): 0.5, (1.0, 2.0): 0.4}, "the parameter sets differ in length"),
    ({(1.0,): 0.5, (2.0,): 0.5}, "every parameter set has the same metric: no spread to profile"),
])  # fmt: skip
def test_sensitivity_refuses_what_it_cant_profile(grid, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        sensitivity(grid, 0.0)


# SPA_c and StepM


def _family(edge, seed=1, n=300, trials=8):
    r = random.Random(seed)
    bench = [r.gauss(0, 1) for _ in range(n)]
    rows = [[r.gauss(0, 1) for _ in range(n)] for _ in range(trials)]
    if edge:
        rows[3] = [bench[t] + edge + r.gauss(0, 0.5) for t in range(n)]
    return rows, bench


def test_spa_finds_a_planted_edge_and_not_noise():
    rows, bench = _family(edge=0.4)
    found = spa(rows, bench, q=0.5, reps=200, seed=2)
    assert found.p_value < 0.05 and found.statistic > 3 and found.trials == 8
    rows, bench = _family(edge=0.0)
    noise = spa(rows, bench, q=0.5, reps=200, seed=2)
    assert 0.1 < noise.p_value < 1  # a share of the draws, never above 1


def test_spa_recentres_at_minus_the_root_of_two_log_log_n():
    edge = -math.sqrt(2 * math.log(math.log(100)))
    means, t = [-0.5, -0.2, -0.01, 0.2], [-6.0, edge, edge + 1e-9, 2.0]
    assert recentred(means, t, 100) == [-0.5, -0.2, 0.0, 0.0]  # at the edge, it keeps its mean
    assert recentred([0.3], [1.0], 3) == [0.0]


def test_spa_with_only_losing_trials_has_a_statistic_of_zero():
    bench = [0.5 + 0.1 * math.sin(t) for t in range(100)]
    rows = [[b - 1.0 + 0.2 * math.cos(t * (k + 1)) for t, b in enumerate(bench)] for k in range(3)]
    result = spa(rows, bench, q=0.5, reps=100, seed=1)
    assert result.statistic == 0.0 and result.p_value == pytest.approx(0.0)
    assert result == Spa(0.0, result.p_value, 3)


def test_stepm_rejects_the_planted_trial_only():
    rows, bench = _family(edge=0.4)
    assert stepm(rows, bench, alpha=0.1, block=5, lags=2, reps=200, seed=3) == [3]
    rows, bench = _family(edge=0.0)
    assert stepm(rows, bench, alpha=0.1, block=5, lags=2, reps=200, seed=3) == []


def test_stepm_steps_down_to_a_weaker_trial():
    rows, bench = _family(edge=0.0, seed=4)
    r = random.Random(9)
    rows[1] = [b + 1.0 + r.gauss(0, 0.5) for b in bench]  # strong
    rows[5] = [b + 0.15 + r.gauss(0, 0.5) for b in bench]  # weaker
    assert stepm(rows, bench, alpha=0.1, block=5, lags=2, reps=300, seed=1) == [1, 5]


def test_the_tests_use_their_default_draws():
    assert inspect.signature(spa).parameters["reps"].default == 1000
    assert inspect.signature(stepm).parameters["reps"].default == 1000
    rows, bench = _family(edge=0.4, n=60, trials=4)
    assert spa(rows, bench, q=0.5) == spa(rows, bench, q=0.5, reps=1000, seed=0)
    assert stepm(rows, bench, 0.1, 3, 1, seed=0) == stepm(rows, bench, 0.1, 3, 1, reps=1000, seed=0)


@pytest.mark.parametrize(("rows", "bench", "message"), [
    ([], [0.1, 0.2, 0.3], "no trial to test"),
    ([[0.1, 0.2]], [0.1, 0.2], "2 period(s): the tests need at least 3"),
    ([[0.1, 0.2]], [0.1, 0.2, 0.3], "a trial's row differs in length from the benchmark's"),
    ([[1.5, 2.5, 3.5]], [1.0, 2.0, 3.0], "a trial's difference from the benchmark has no spread"),
])  # fmt: skip
def test_the_tests_refuse_what_they_cant_test(rows, bench, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        spa(rows, bench, q=0.5, reps=10)
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        stepm(rows, bench, 0.1, 1, 0, reps=10, seed=0)


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"alpha": 0.0}, "alpha 0.0 is not in (0, 1)"),
    ({"alpha": 1.0}, "alpha 1.0 is not in (0, 1)"),
    ({"lags": -1}, "lags -1 is not in [0, 5)"),
    ({"lags": 5}, "lags 5 is not in [0, 5)"),
    ({"reps": 1}, "reps 1 is below 2"),
])  # fmt: skip
def test_stepm_refuses_bad_settings(kwargs, message):
    settings = {"alpha": 0.1, "block": 1, "lags": 0, "reps": 10, "seed": 0, **kwargs}
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        stepm([[0.1, 0.5, 0.2, 0.4, 0.3]], [0.0] * 5, **settings)


def test_spa_refuses_too_few_draws():
    with pytest.raises(ValueError, match="^reps 1 is below 2$"):
        spa([[0.1, 0.5, 0.2]], [0.0] * 3, q=0.5, reps=1)


def test_a_sparse_grid_skips_the_missing_neighbours():
    """(2, 2) is best. Its neighbour (1, 2) exists, and (2, 1) and (3, 2) are not on the grid."""
    grid = {(1.0, 2.0): 0.4, (2.0, 2.0): 0.9, (3.0, 1.0): 0.1, (2.0, 3.0): 0.6}
    assert sensitivity(grid, 0.0).best_neighbours == pytest.approx((0.9 + 0.4 + 0.6) / 3)


def test_spa_runs_with_two_draws():
    rows, bench = _family(edge=0.4, n=60, trials=4)
    assert spa(rows, bench, q=0.5, reps=2, seed=1).trials == 4


def test_stepm_runs_with_two_draws():
    rows, bench = _family(edge=0.4, n=60, trials=4)
    assert stepm(rows, bench, 0.4, 3, 1, reps=2, seed=1) == stepm(
        rows, bench, 0.4, 3, 1, reps=2, seed=1
    )


def test_stepm_can_reject_every_trial():
    r = random.Random(5)
    bench = [r.gauss(0, 1) for _ in range(200)]
    rows = [[b + 1.0 + r.gauss(0, 0.5) for b in bench] for _ in range(2)]
    assert stepm(rows, bench, alpha=0.1, block=5, lags=2, reps=200, seed=1) == [0, 1]


def test_circular_batch_matches_circular_and_validates():
    for n, block, count in ((5, 3, 12), (10, 10, 8), (17, 5, 15), (3, 1, 6)):
        r1, r2 = random.Random(7), random.Random(7)
        expected = [circular(n, block, r1) for _ in range(count)]
        assert circular_batch(n, block, count, r2).tolist() == expected
    with pytest.raises(ValueError, match="need n ≥ 1 and 1 ≤ block ≤ n"):
        circular_batch(0, 1, 2, random.Random(0))
    with pytest.raises(ValueError, match="need n ≥ 1 and 1 ≤ block ≤ n"):
        circular_batch(4, 5, 2, random.Random(0))
    with pytest.raises(ValueError, match="need n ≥ 1 and 1 ≤ block ≤ n"):
        circular_batch(4, 0, 2, random.Random(0))
    with pytest.raises(ValueError, match="count 0: need count ≥ 1"):
        circular_batch(4, 2, 0, random.Random(0))


def test_block_starts_give_the_rows_of_circular_and_the_same_bootstrap_error():
    from open_familyoffice import bootstrap_blocks as bootstrap
    from open_familyoffice.evaluation.stats import metrics

    for n, block, count in ((5, 3, 12), (10, 10, 8), (17, 5, 15), (3, 1, 6), (1, 1, 1)):
        r1, r2 = random.Random(7), random.Random(7)
        expected = [circular(n, block, r1) for _ in range(count)]
        starts = bootstrap.block_starts(n, block, count, r2)
        assert starts.shape == (count, -(-n // block))
        assert list(bootstrap.rows(starts, n, block)) == expected
        # The rows are lists of Python ints, as circular gives them.
        assert all(type(i) is int for row in bootstrap.rows(starts, n, block) for i in row)
    xs = [random.Random(3).gauss(0.0, 1.0) for _ in range(40)]

    def mean(idx):
        return statistics.fmean(xs[i] for i in idx)

    rng, n, block, reps = random.Random(11), 40, 5, 50
    reference = statistics.stdev(mean(circular(n, block, rng)) for _ in range(reps))
    starts = metrics.bootstrap_starts(n, block, reps, seed=11)
    assert metrics.bootstrap_se(mean, n, block, reps, 11) == reference
    assert metrics.bootstrap_se(mean, n, block, reps, 11, starts) == reference
    with pytest.raises(ValueError, match="count 0: need count ≥ 1"):
        bootstrap.block_starts(4, 2, 0, random.Random(0))


def test_vectorized_spa_and_stepm_match_scalar_reference_and_chunks(monkeypatch):
    rng = random.Random(42)
    n, m, reps = 90, 5, 120
    bench = [rng.gauss(0.0, 1.0) for _ in range(n)]
    rows = [[b + 1e8 + rng.gauss(0.06 * k, 0.4) for b in bench] for k in range(m)]
    # Subtract the constant offset on the benchmark too for an unbiased reference check.
    bench_off = [b + 1e8 for b in bench]
    d = [[rows[k][t] - bench_off[t] for t in range(n)] for k in range(m)]
    means = [statistics.fmean(row) for row in d]
    root = math.sqrt(n)

    # Scalar SPA_c reference on the exact same stationary RNG stream.
    r_spa = random.Random(11)
    samples = [stationary(n, 0.4, r_spa) for _ in range(reps)]
    boot = [[statistics.fmean(row[i] for i in idx) for row in d] for idx in samples]
    omega = [
        math.sqrt(statistics.fmean((root * (b[k] - means[k])) ** 2 for b in boot)) for k in range(m)
    ]
    t = [root * means[k] / omega[k] for k in range(m)]
    stat = max(0.0, *t)
    mu = recentred(means, t, n)
    stars = [max(root * (b[k] - means[k] + mu[k]) / omega[k] for k in range(m)) for b in boot]
    ref_spa = Spa(stat, sum(s > stat for s in stars) / reps, m)

    # Scalar StepM reference on the exact same circular RNG stream.
    r_step = random.Random(13)
    errors = [math.sqrt(max(long_run_variance(row, 3), 0.0) / n) for row in d]
    z = [means[k] / errors[k] for k in range(m)]
    dev_ref = []
    for _ in range(reps):
        idx = circular(n, 5, r_step)
        s = [[row[i] for i in idx] for row in d]
        dev_ref.append(
            [
                (statistics.fmean(s[k]) - means[k])
                / max(math.sqrt(max(long_run_variance(s[k], 3), 0.0) / n), 1e-300)
                for k in range(m)
            ]
        )
    active, ref_rej = set(range(m)), []
    while active:
        maxima = sorted(max(row[k] for k in active) for row in dev_ref)
        crit = maxima[math.ceil(0.9 * len(dev_ref)) - 1]
        newly = sorted(k for k in active if z[k] > crit)
        if not newly:
            break
        ref_rej += newly
        active -= set(newly)

    # Force multi-chunk execution to exercise chunk boundary loops in both functions.
    monkeypatch.setattr(selection, "_CHUNK_ELEMENTS", 1500)
    drawn = []
    orig_batch = selection.circular_batch

    def _spy_batch(n_arg, block_arg, count_arg, rng_arg):
        drawn.append(count_arg)
        return orig_batch(n_arg, block_arg, count_arg, rng_arg)

    monkeypatch.setattr(selection, "circular_batch", _spy_batch)
    got_spa = spa(rows, bench_off, q=0.4, reps=reps, seed=11)
    assert got_spa.statistic == pytest.approx(ref_spa.statistic, rel=1e-12, abs=1e-12)
    assert got_spa.p_value == pytest.approx(ref_spa.p_value)
    assert got_spa.trials == m
    assert stepm(rows, bench_off, 0.1, 5, 3, reps=reps, seed=13) == sorted(ref_rej)
    assert sum(drawn) == reps and len(drawn) > 1

    # Moderate non-zero p-value checks exact studentization (/ omega, not * omega).
    mod_rows, mod_bench = _family(edge=0.05, seed=8, n=120, trials=4)
    mod_d = [[mod_rows[k][t] - mod_bench[t] for t in range(120)] for k in range(4)]
    mod_means = [statistics.fmean(row) for row in mod_d]
    r_mod = random.Random(3)
    mod_samples = [stationary(120, 0.5, r_mod) for _ in range(80)]
    mod_boot = [[statistics.fmean(row[i] for i in idx) for row in mod_d] for idx in mod_samples]
    mod_root = math.sqrt(120)
    mod_omega = [
        math.sqrt(statistics.fmean((mod_root * (b[k] - mod_means[k])) ** 2 for b in mod_boot))
        for k in range(4)
    ]
    mod_t = [mod_root * mod_means[k] / mod_omega[k] for k in range(4)]
    mod_stat = max(0.0, *mod_t)
    mod_mu = recentred(mod_means, mod_t, 120)
    mod_stars = [
        max(mod_root * (b[k] - mod_means[k] + mod_mu[k]) / mod_omega[k] for k in range(4))
        for b in mod_boot
    ]
    mod_got = spa(mod_rows, mod_bench, q=0.5, reps=80, seed=3)
    assert 0.0 < mod_got.p_value < 1.0
    assert mod_got.p_value == pytest.approx(sum(s > mod_stat for s in mod_stars) / 80)


def test_spa_p_value_counts_strictly_greater_bootstrap_draws():
    # A draw of all 1s has boot_dev == mean, so star == statistic must not be counted.
    assert spa([[0.0, 1.0, 0.0, 1.0]], [0.0] * 4, q=1.0, reps=40, seed=0).p_value == 0.0


def test_stepm_handles_zero_spread_bootstrap_sample():
    # Almost-constant differences produce constant circular bootstrap draws (se == 0 -> floor).
    bench = [0.0] * 12
    assert stepm([[0.0] * 11 + [1.0]], bench, 0.1, 2, 1, reps=40, seed=0) == [0]
    assert stepm([[0.0] * 11 + [-1.0]], bench, 0.1, 2, 1, reps=40, seed=0) == []


def test_lrv_root_and_step_down_boundary():
    # Direct check against metrics.long_run_variance on autocorrelated rows (2D and 3D).
    raw = np.array([[1.0, 2.0, 2.0, 1.0, 3.0, 2.5], [0.5, 1.5, 2.5, 2.0, 1.0, 0.0]], dtype=float)
    centered = raw - raw.mean(axis=1, keepdims=True)
    for lags in (0, 2):
        want = [math.sqrt(long_run_variance(row.tolist(), lags)) for row in raw]
        assert selection._lrv_root(centered, lags).tolist() == pytest.approx(want, rel=1e-12)
        assert selection._lrv_root(centered[:, None, :], lags)[:, 0].tolist() == pytest.approx(
            want, rel=1e-12
        )
    # A statistic equal to the critical value must not be rejected (> not >=).
    z = np.array([2.0, 1.0])
    dev = np.array([[2.0, 0.5], [1.0, 0.5]])
    assert selection._step_down(z, dev, alpha=0.25) == []
    # Rejects in two rounds without revisiting already-rejected columns.
    z2 = np.array([5.0, 1.2])
    dev2 = np.array([[4.0, 0.5], [3.0, 1.0], [2.0, 0.8], [1.0, 0.2]])
    assert selection._step_down(z2, dev2, alpha=0.25) == [0, 1]
