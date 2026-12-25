"""The number of independent trials behind a family (#89)."""

import math
import random
import re
import statistics

import pytest

import open_familyoffice.evaluation.stats.independence as independence
from open_familyoffice.evaluation.stats.independence import (
    _distances,
    _kmeans,
    _quality,
    _solve,
    above_noise,
    cluster_returns,
    clustered,
    correlations,
    dsr_trials,
    eigenvalues,
    interpolated,
    noise_edge,
    sharpe_variance,
)
from open_familyoffice.evaluation.stats.metrics import Z, expected_max


def _family(sources=5, copies=8, t=250, noise=0.5, seed=1):
    """``sources`` independent series, each with ``copies`` noisy copies: K is ``sources``."""
    r = random.Random(seed)
    src = [[r.gauss(0, 1) for _ in range(t)] for _ in range(sources)]
    return [[s[i] + r.gauss(0, noise) for i in range(t)] for s in src for _ in range(copies)]


def test_a_family_of_five_sources_has_five_independent_trials():
    rows = _family()
    labels = clustered(rows, max_k=10, restarts=3, seed=0)
    assert max(labels) + 1 == 5
    assert labels == [i // 8 for i in range(40)]  # each source's copies together
    assert above_noise(rows) == 5
    # Eq. 9 sees only the mean correlation, which is low across sources: it overstates N.
    assert 5 < interpolated(rows) < 40


def test_eq_9_gives_m_for_uncorrelated_trials_and_1_for_identical_ones():
    base = [1.0, 2.0, 3.0, 5.0]
    assert interpolated([base, base, base]) == pytest.approx(1.0)
    # Two orthogonal centred rows: ρ̄ = 0, so N̂ = M = 2.
    assert interpolated([[1.0, -1.0, 1.0, -1.0], [1.0, 1.0, -1.0, -1.0]]) == pytest.approx(2.0)
    # ρ̄ = −1: N̂ = −1 + 2·2 = 3. The interpolation isn't bounded by M.
    assert interpolated([[1.0, 2.0, 3.0], [3.0, 2.0, 1.0]]) == pytest.approx(3.0)


def test_correlations_by_hand():
    c = correlations([[1.0, 2.0, 3.0], [2.0, 4.0, 7.0]])
    assert c[0][0] == pytest.approx(1.0) and c[1][1] == pytest.approx(1.0)
    assert c[0][1] == pytest.approx(c[1][0]) == pytest.approx(statistics.correlation(
        [1.0, 2.0, 3.0], [2.0, 4.0, 7.0]))  # fmt: skip


def test_eigenvalues_of_known_matrices():
    assert eigenvalues([[2.0, 1.0], [1.0, 2.0]]) == pytest.approx([3.0, 1.0])
    # numpy.linalg.eigvalsh gives 6.669079, 3.476024 and 1.854897.
    values = eigenvalues([[4.0, 1.0, 2.0], [1.0, 3.0, 0.0], [2.0, 0.0, 5.0]])
    assert values == pytest.approx([6.669079, 3.476024, 1.854897], abs=1e-6)
    assert eigenvalues([[1.0, 0.0], [0.0, 3.0]]) == [3.0, 1.0]  # already diagonal
    assert sum(eigenvalues([[1.0, 0.3, 0.2], [0.3, 1.0, 0.1], [0.2, 0.1, 1.0]])) == (
        pytest.approx(3.0))  # fmt: skip


def test_a_matrix_counts_as_diagonal_only_below_the_threshold():
    a = 2.0**-41  # two entries each side: 2 · 2 · a² = 2⁻⁸⁰, exactly the threshold
    at = [[1.0, a, a], [a, 1.0, 0.0], [a, 0.0, 1.0]]
    with pytest.raises(ValueError, match="no convergence"):
        eigenvalues(at, sweeps=0)
    below = [[1.0, a, 0.0], [a, 1.0, 0.0], [0.0, 0.0, 1.0]]
    assert eigenvalues(below, sweeps=0) == [1.0, 1.0, 1.0]


def test_eigenvalues_stop_at_their_sweep_limit():
    one = eigenvalues([[2.0, 1.0], [1.0, 2.0]], sweeps=1)
    assert one == pytest.approx([3.0, 1.0])  # one rotation diagonalises a 2 × 2
    uneven = eigenvalues([[4.0, 1.0], [1.0, 3.0]], sweeps=1)
    assert uneven == pytest.approx([3.5 + math.sqrt(1.25), 3.5 - math.sqrt(1.25)])
    with pytest.raises(ValueError, match="^no convergence in 0 sweeps$"):
        eigenvalues([[2.0, 1.0], [1.0, 2.0]], sweeps=0)
    assert eigenvalues([[2.0, 0.0], [0.0, 1.0]], sweeps=0) == [2.0, 1.0]  # already diagonal


def test_independent_trials_have_no_eigenvalue_far_above_the_edge():
    rows = _family(sources=12, copies=1, t=400, noise=0.0, seed=3)
    assert above_noise(rows) <= 1


def test_kmeans_and_quality_by_hand():
    points = [[0.0], [0.1], [5.0], [5.1]]
    labels = _kmeans(points, 2, random.Random(0), steps=10)
    assert labels[0] == labels[1] != labels[2] == labels[3]
    assert _quality(points, labels) > 10
    assert _quality(points, [0, 0, 0, 0]) == -math.inf  # one cluster
    assert _quality([[0.0], [1.0]], [0, 1]) == -math.inf  # silhouettes all 0: no spread


def test_kmeans_keeps_the_centre_of_a_cluster_that_empties():
    labels = _kmeans([[0.0], [0.0], [0.0], [1.0]], 3, random.Random(1), steps=10)
    assert len(labels) == 4 and labels[3] != labels[0]


def test_clustered_numbers_clusters_in_order_of_appearance():
    rows = _family(sources=3, copies=3, t=200, seed=2)
    rows = rows[3:6] + rows[:3] + rows[6:]
    assert clustered(rows, seed=0) == [0, 0, 0, 1, 1, 1, 2, 2, 2]


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"max_k": 1}, "max_k 1 is not in [2, 8]: clustering needs 3 trials"),
    ({"max_k": 9}, "max_k 9 is not in [2, 8]: clustering needs 3 trials"),
    ({"restarts": 0}, "restarts 0 is below 1"),
])  # fmt: skip
def test_clustered_refuses_bad_settings(kwargs, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        clustered(_family(sources=3, copies=3, t=50), **kwargs, seed=0)


def test_cluster_returns_are_the_minimum_variance_portfolio():
    rows = [[0.01, -0.02, 0.03, 0.0, 0.01], [0.02, -0.01, 0.01, 0.01, -0.01],
            [0.05, 0.02, -0.03, 0.01, 0.0]]  # fmt: skip
    (series, other) = cluster_returns(rows, [0, 0, 1])
    assert other == rows[2]
    # Two assets: w₁ = (σ₂² − σ₁₂)/(σ₁² + σ₂² − 2σ₁₂).
    a, b = rows[0], rows[1]
    v1, v2, c12 = statistics.variance(a), statistics.variance(b), statistics.covariance(a, b)
    w = (v2 - c12) / (v1 + v2 - 2 * c12)
    assert series == pytest.approx([w * x + (1 - w) * y for x, y in zip(a, b, strict=True)])
    assert statistics.variance(series) <= min(v1, v2)


def test_cluster_returns_refuse_a_singular_cluster_and_wrong_labels():
    base = [0.01, -0.02, 0.03, 0.0]
    with pytest.raises(ValueError, match="^the covariance is singular: the cluster has too few"):
        cluster_returns([base, [2 * x for x in base]], [0, 0])
    with pytest.raises(ValueError, match="^1 labels for 2 trials$"):
        cluster_returns([base, base], [0])


def test_solve_by_hand():
    assert _solve([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0]) == pytest.approx([0.8, 1.4])
    assert _solve([[0.0, 1.0], [1.0, 0.0]], [2.0, 3.0]) == pytest.approx([3.0, 2.0])  # a pivot


def test_sharpe_variance_and_exhibit_6():
    """López de Prado (2019), Exhibit 6: four clusters' daily Sharpe ratios and DSRs."""
    srs = [0.0974, 0.0923, 0.1255, 0.0629]
    assert statistics.stdev(srs) == pytest.approx(0.0256, abs=5e-5)
    sr0 = expected_max(4, statistics.variance(srs))
    assert sr0 == pytest.approx(0.0270, abs=1e-4)
    skews, kurts = [-0.3333, -0.4520, -0.4194, 0.8058], [11.2773, 6.0953, 7.4035, 14.2807]
    ns = [2172, 2168, 2174, 2172]

    # The paper's PSR is the 2012 form, with its error at SR̂ and T − 1, not the code's 2026 one.
    def psr_2012(sr, n, skew, kurt):
        return Z.cdf(
            (sr - sr0) * math.sqrt(n - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr**2)
        )

    got = [psr_2012(sr, n, s, k) for sr, n, s, k in zip(srs, ns, skews, kurts, strict=True)]
    # The paper prints 0.9558 for the last. The SRs come rounded to 4 places, so allow 1e-3.
    assert got == pytest.approx([0.9993, 0.9985, 1.0000, 0.9558], abs=1e-3)
    rows = [[0.1, 0.3, 0.2], [0.0, 0.4, 0.2]]
    expected = statistics.variance([0.2 / 0.1, 0.2 / statistics.stdev([0.0, 0.4, 0.2])])
    assert sharpe_variance(rows) == pytest.approx(expected)


@pytest.mark.parametrize(("rows", "message"), [
    ([[0.1, 0.2, 0.3]], "1 trial(s): an estimate needs at least 2"),
    ([[0.1, 0.2, 0.3], [0.1, 0.2]], "the trials' rows differ in length: use the shared times"),
    ([[0.1, 0.2], [0.2, 0.1]], "2 time(s): an estimate needs at least 3"),
    ([[0.1, 0.1, 0.1], [0.1, 0.2, 0.3]], "a trial's returns are constant: it has no correlation"),
])  # fmt: skip
def test_the_estimates_refuse_what_they_cant_compare(rows, message):
    for estimate in (interpolated, above_noise, correlations):
        with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
            estimate(rows)


def test_sharpe_variance_refuses_too_few_or_constant_series():
    with pytest.raises(ValueError, match="^1 series: a variance needs at least 2$"):
        sharpe_variance([[0.1, 0.2]])
    with pytest.raises(ValueError, match="^a series has no Sharpe ratio"):
        sharpe_variance([[0.1, 0.2], [0.1, 0.1]])


def test_eigenvalues_skip_an_entry_that_is_already_zero():
    assert eigenvalues([[2.0, 1.0, 0.0], [1.0, 2.0, 0.0], [0.0, 0.0, 1.0]]) == pytest.approx(
        [3.0, 1.0, 1.0]
    )


def test_kmeans_stops_at_its_step_limit():
    points = [[0.0], [0.1], [5.0], [5.1]]
    assert len(_kmeans(points, 2, random.Random(0), steps=1)) == 4
    assert _kmeans(points, 2, random.Random(0), steps=0) == []


def test_eigenvalues_go_on_past_a_zero_entry_in_the_same_row():
    values = eigenvalues([[1.0, 0.0, 1.0], [0.0, 2.0, 0.0], [1.0, 0.0, 3.0]])
    assert values == pytest.approx([2 + math.sqrt(2), 2.0, 2 - math.sqrt(2)])


def test_the_noise_edge():
    assert noise_edge(1, 4) == 2.25
    assert noise_edge(4, 4) == 4.0


def _silhouette_quality(points, labels):
    """A plain reference: each point's silhouette from its nearest other cluster."""
    s = []
    for i, p in enumerate(points):
        own = [math.dist(p, q) for j, q in enumerate(points) if j != i and labels[j] == labels[i]]
        others = {}
        for j, q in enumerate(points):
            if labels[j] != labels[i]:
                others.setdefault(labels[j], []).append(math.dist(p, q))
        a, b = statistics.fmean(own), min(statistics.fmean(d) for d in others.values())
        s.append((b - a) / max(a, b))
    return statistics.fmean(s) / statistics.pstdev(s)


def test_quality_uses_the_nearest_other_cluster_not_all_of_them():
    points = [[0.0], [0.1], [5.0], [5.3], [10.0], [10.6]]
    labels = [0, 0, 1, 1, 2, 2]
    assert _quality(points, labels) == pytest.approx(_silhouette_quality(points, labels))


def test_three_trials_split_into_a_pair_and_one_by_default():
    rows = _family(sources=2, copies=2, t=200, seed=4)[:3]
    assert clustered(rows, seed=0) == [0, 0, 1]
    assert clustered(rows, max_k=2, seed=0) == [0, 0, 1]


def test_the_seed_makes_a_clustering_repeatable():
    r = random.Random(7)
    noise = [[r.gauss(0, 1) for _ in range(60)] for _ in range(12)]
    runs = {tuple(clustered(noise, max_k=6, restarts=1, seed=3)) for _ in range(5)}
    assert len(runs) == 1


def test_solve_pivots_on_the_largest_entry_and_refuses_an_exactly_singular_matrix():
    perm = [[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]
    assert _solve(perm, [1.0, 2.0, 3.0]) == pytest.approx([2.0, 1.0, 3.0])
    with pytest.raises(ValueError, match="^the covariance is singular"):
        _solve([[1.0, 1.0], [1.0, 1.0]], [1.0, 1.0])


def test_quality_gives_a_trial_alone_in_its_cluster_a_silhouette_of_zero():
    points = [[0.0], [0.2], [5.0], [9.0], [9.1]]
    labels = [0, 0, 1, 2, 2]
    # a is the mean distance within the cluster, b the mean to the nearest other cluster.
    s = [(5.0 - 0.2) / 5.0, (4.8 - 0.2) / 4.8, 0.0, (4.0 - 0.1) / 4.0, (4.1 - 0.1) / 4.1]
    assert _quality(points, labels) == pytest.approx(statistics.fmean(s) / statistics.pstdev(s))


def test_distances_by_hand():
    (first, second) = _distances([[1.0, 0.5], [0.5, 1.0]])
    assert first == pytest.approx([0.0, math.sqrt(0.5)])
    assert second == pytest.approx([math.sqrt(0.5), 0.0])
    assert _distances([[1.0 + 1e-15]]) == [[0.0]]  # rounding above 1 floors at 0


def test_solve_refuses_a_zero_matrix():
    with pytest.raises(ValueError, match="^the covariance is singular"):
        _solve([[0.0, 0.0], [0.0, 0.0]], [1.0, 1.0])


def _active_bets(m=20, t=500, seed=3):
    """M trials on one benchmark, each with its own active bet: returns and active returns."""
    r = random.Random(seed)
    bench = [r.gauss(0, 1) for _ in range(t)]
    active = [[r.gauss(0, 0.3) for _ in range(t)] for _ in range(m)]
    return [[b + a for b, a in zip(bench, row, strict=True)] for row in active], active


def test_independent_active_bets_count_as_every_trial():
    rows, active = _active_bets()
    assert above_noise(rows) == 1  # the benchmark: one common factor
    assert above_noise(active) == 0  # pure noise
    assert dsr_trials(active) == 20  # so N is M, not 0 or 1
    assert dsr_trials(rows) == 1  # a count of 1 stands: here the active bets weren't removed


def test_dsr_trials_keeps_a_nonzero_count():
    rows = _family()  # five sources, eight near-copies each
    assert dsr_trials(rows) == above_noise(rows) == 5


def test_dsr_trials_refuses_bad_input():
    with pytest.raises(ValueError, match="at least 2"):
        dsr_trials([[0.1, 0.2, 0.3]])


def test_clustered_tries_each_k_with_its_restarts_and_keeps_the_first_best(monkeypatch):
    calls = []

    def kmeans(points, k, rng, steps):
        calls.append((k, steps))
        return [0, 0, 1, 1, 1] if len(calls) == 1 else [0, 1, 1, 1, 1]

    monkeypatch.setattr(independence, "_kmeans", kmeans)
    monkeypatch.setattr(independence, "_quality", lambda points, labels: 1.0)
    r = random.Random(0)
    rows = [[r.gauss(0, 1) for _ in range(30)] for _ in range(5)]
    labels = clustered(rows, max_k=3, seed=0)
    assert calls == [(2, 100)] * 10 + [(3, 100)] * 10  # k from 2 to max_k, 10 restarts each
    assert labels == [0, 0, 1, 1, 1]  # a tie keeps the first clustering
