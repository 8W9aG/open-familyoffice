"""The number of independent trials behind a family, for the deflated Sharpe ratio (#89).

DSR deflates by the expected best Sharpe ratio of N trials with no skill (``metrics.dsr``). A
parameter sweep gives many correlated trials, so the raw count M overstates N and makes DSR
too strict. Each estimate here reads the trials' returns on shared times (``Ledger.matrix``):

- :func:`interpolated`: Bailey and López de Prado's (2014) Eq. 9, N̂ = ρ̄ + (1 − ρ̄)·M.
- :func:`clustered`: the base of López de Prado and Lewis's ONC clustering, as López de Prado
  (2019) uses it. It leaves out ONC's second pass over clusters of low quality.
- :func:`above_noise`: the eigenvalues of the correlation matrix above the Marchenko–Pastur edge.

None is calibrated yet (#5, Phase 2), so report them side by side.

**They count common factors, not independent bets** (#325). Trials that share a benchmark
but take independent active bets have one common factor, the benchmark. The calibration
(#307, ``papers/evaluator-calibration/``) tested such trials. :func:`above_noise` gave a
median of 1 on their returns and 0 on their active returns. :func:`clustered` gave 2. Each
count, put into the DSR in place of N, raised false candidates to as much as 78.7%, against
38.4% with N.
A search over N independent active bets is still N trials. So don't pass these counts as the
DSR's N. Use :func:`dsr_trials`, which reads the active returns and gives M for pure noise.
"""

from __future__ import annotations

import math
import operator
import random
import statistics
from collections.abc import Sequence
from itertools import combinations

from open_familyoffice.evaluation.stats.metrics import sharpe_ratio

SWEEPS = 100  # pragma: no mutate, equivalent: Jacobi settles in far fewer sweeps
SETTLED = 2.0**-80  # about 8e-25: the off-diagonal mass at which a matrix counts as diagonal


def _shape(rows: Sequence[Sequence[float]]) -> tuple[int, int]:
    """The number of trials and of times, after a check that the rows can be compared.

    Args:
        rows: The trials' returns on shared times, one row per trial.

    Returns:
        (M, T).

    Raises:
        ValueError: There are fewer than 2 trials or 3 times, or the rows differ in length.
    """
    if len(rows) < 2:
        raise ValueError(f"{len(rows)} trial(s): an estimate needs at least 2")
    t = len(rows[0])
    if any(len(r) != t for r in rows):
        raise ValueError("the trials' rows differ in length: use the shared times")
    if t < 3:
        raise ValueError(f"{t} time(s): an estimate needs at least 3")
    return len(rows), t


def correlations(rows: Sequence[Sequence[float]]) -> list[list[float]]:
    """The Pearson correlation matrix of the trials' returns.

    Args:
        rows: The trials' returns on shared times, one row per trial.

    Returns:
        The M × M matrix.

    Raises:
        ValueError: The rows can't be compared, or a trial's returns are constant.
    """
    _shape(rows)
    centred = []
    for row in rows:
        if max(row) == min(row):
            raise ValueError("a trial's returns are constant: it has no correlation")
        mean = statistics.fmean(row)
        dev = [x - mean for x in row]
        norm = math.sqrt(sum(d * d for d in dev))
        centred.append([d / norm for d in dev])
    return [[sum(map(operator.mul, x, y)) for y in centred] for x in centred]


def interpolated(rows: Sequence[Sequence[float]]) -> float:
    """N̂ = ρ̄ + (1 − ρ̄)·M, with ρ̄ the mean correlation between distinct trials (Eq. 9).

    Args:
        rows: The trials' returns on shared times, one row per trial.

    Returns:
        N̂. It is M when the trials are uncorrelated, and 1 when they are identical. It counts
        common factors, so it is not the DSR's N (:func:`dsr_trials`).
    """
    c = correlations(rows)
    m = len(c)
    rho = sum(c[i][j] for i in range(m) for j in range(m) if i != j) / (m * (m - 1))
    return rho + (1 - rho) * m


def eigenvalues(matrix: Sequence[Sequence[float]], sweeps: int = SWEEPS) -> list[float]:
    """The eigenvalues of a symmetric matrix, by Jacobi rotations, largest first.

    Args:
        matrix: A symmetric square matrix.
        sweeps: The most sweeps over the off-diagonal entries.

    Returns:
        The eigenvalues.

    Raises:
        ValueError: The off-diagonal entries are still not 0 after ``sweeps`` sweeps.

    Examples:
        >>> [round(v, 9) for v in eigenvalues([[2.0, 1.0], [1.0, 2.0]])]
        [3.0, 1.0]
    """
    a = [list(map(float, row)) for row in matrix]
    n = len(a)
    for _ in range(sweeps):
        if _settled(a):
            break
        for p, q in combinations(range(n), 2):
            if a[p][q] == 0:
                continue
            # The rotation that zeroes a[p][q] (Golub and Van Loan, Algorithm 8.5.1).
            tau = (a[q][q] - a[p][p]) / (2 * a[p][q])
            t = math.copysign(1.0, tau) / (abs(tau) + math.sqrt(1 + tau * tau))
            c = 1 / math.sqrt(1 + t * t)
            s = t * c
            for k in range(n):
                akp, akq = a[k][p], a[k][q]
                a[k][p], a[k][q] = c * akp - s * akq, s * akp + c * akq
            for k in range(n):
                apk, aqk = a[p][k], a[q][k]
                a[p][k], a[q][k] = c * apk - s * aqk, s * apk + c * aqk
    if not _settled(a):
        raise ValueError(f"no convergence in {sweeps} sweeps")
    return sorted((a[i][i] for i in range(n)), reverse=True)


def _settled(a: list[list[float]]) -> bool:
    """Whether a matrix's off-diagonal mass is below :data:`SETTLED`.

    Args:
        a: A square matrix.

    Returns:
        True when it counts as diagonal.
    """
    n = len(a)
    return sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j) < SETTLED


def above_noise(rows: Sequence[Sequence[float]]) -> int:
    """How many eigenvalues of the trials' correlation matrix exceed (1 + √(M/T))².

    That is the Marchenko–Pastur edge: the largest eigenvalue that M independent series of
    T values would give, as M and T grow.

    Args:
        rows: The trials' returns on shared times, one row per trial.

    Returns:
        The count, at least 1 when the trials share any common move, and 0 when they are pure
        noise. It counts common factors, so it is not the DSR's N (:func:`dsr_trials`).
    """
    m, t = _shape(rows)
    edge, values = noise_edge(m, t), eigenvalues(correlations(rows))
    return sum(v > edge for v in values)  # pragma: no mutate, equivalent: a tie has measure 0


def dsr_trials(active_rows: Sequence[Sequence[float]]) -> int:
    """The number of trials for the DSR's N, from the trials' active returns.

    The count is :func:`above_noise` on the active returns. A count of 0 means that the active
    returns are all noise, so the trials are independent bets, and N is M.

    Args:
        active_rows: Each trial's return less its benchmark's, on shared times, one row each.

    Returns:
        N, from 1 to M.
    """
    count = above_noise(active_rows)
    return count if count > 0 else len(active_rows)


def noise_edge(m: int, t: int) -> float:
    """The Marchenko–Pastur edge, (1 + √(M/T))².

    Args:
        m: The number of series, M.
        t: The number of times, T.

    Returns:
        The edge.

    Examples:
        >>> noise_edge(1, 4)
        2.25
    """
    return (1 + math.sqrt(m / t)) ** 2


def _kmeans(points: list[list[float]], k: int, rng: random.Random, steps: int) -> list[int]:
    """Lloyd's k-means from k distinct random points: each point's cluster.

    Args:
        points: The points, one list of coordinates each.
        k: The number of clusters.
        rng: The random source for the starting centres.
        steps: The most assignment steps.

    Returns:
        Each point's cluster, from 0 to k − 1. A cluster that empties keeps its old centre.
    """
    centres = [list(points[i]) for i in rng.sample(range(len(points)), k)]
    labels: list[int] = []
    for _ in range(steps):
        new = [min(range(k), key=lambda j: math.dist(p, centres[j])) for p in points]
        if new == labels:
            break
        labels = new
        for j in range(k):
            members = [points[i] for i in range(len(points)) if labels[i] == j]
            if members:
                centres[j] = [
                    statistics.fmean(p[d] for p in members) for d in range(len(members[0]))
                ]
    return labels


def _quality(points: list[list[float]], labels: list[int]) -> float:
    """A clustering's quality: the mean of its silhouettes over their standard deviation.

    Args:
        points: The points.
        labels: Each point's cluster.

    Returns:
        The quality, or −∞ when it is undefined (one cluster, or silhouettes all equal).
    """
    silhouettes = []
    for i, p in enumerate(points):
        own: list[float] = []
        other: dict[int, list[float]] = {}
        for j, q in enumerate(points):
            if j != i:
                (own if labels[j] == labels[i] else other.setdefault(labels[j], [])).append(
                    math.dist(p, q)
                )
        if not other:
            return -math.inf
        if not own:
            silhouettes.append(0.0)  # a trial alone in its cluster (Rousseeuw, 1987)
            continue
        a, b = statistics.fmean(own), min(statistics.fmean(d) for d in other.values())
        silhouettes.append((b - a) / max(a, b))
    spread = statistics.pstdev(silhouettes)
    return -math.inf if spread == 0 else statistics.fmean(silhouettes) / spread


def clustered(
    rows: Sequence[Sequence[float]], *, max_k: int | None = None, restarts: int = 10, seed: int
) -> list[int]:
    """Each trial's cluster, with the number of clusters that gives the best quality.

    Each trial is the row of its correlation distances √(1 − ρ) to every trial. That is the
    paper's √((1 − ρ)/2) times √2, which changes no silhouette. k-means
    runs for k = 2 to ``max_k``, ``restarts`` times each from seeded starts. The quality of a
    clustering is the mean silhouette over the silhouettes' standard deviation.

    Args:
        rows: The trials' returns on shared times, one row per trial, at least 3.
        max_k: The most clusters to try, from 2 to M − 1. The default is M − 1.
        restarts: The k-means starts for each k, at least 1.
        seed: The random seed, which every run states, so that it can be repeated.

    Returns:
        Each trial's cluster, numbered from 0 in the order of the trials' first appearance.
        The number of clusters, K, is ``max(labels) + 1``. K counts common factors, so it is
        not the DSR's N (:func:`dsr_trials`).

    Raises:
        ValueError: There are fewer than 3 trials, or ``max_k`` or ``restarts`` is out of range.
    """
    c = correlations(rows)
    m = len(c)
    max_k = m - 1 if max_k is None else max_k
    if not 2 <= max_k <= m - 1:
        raise ValueError(f"max_k {max_k} is not in [2, {m - 1}]: clustering needs 3 trials")
    if restarts < 1:
        raise ValueError(f"restarts {restarts} is below 1")
    points = _distances(c)
    rng = random.Random(seed)
    best, best_q = [0] * m, -math.inf  # pragma: no mutate, equivalent: relabelled from 0 below
    for k in range(2, max_k + 1):
        for _ in range(restarts):
            labels = _kmeans(points, k, rng, steps=100)
            q = _quality(points, labels)
            if q > best_q:
                best, best_q = labels, q
    order = list(dict.fromkeys(best))
    return [order.index(label) for label in best]


def _distances(c: list[list[float]]) -> list[list[float]]:
    """The correlation distances √(1 − ρ), floored at 0 against rounding above 1.

    Args:
        c: A correlation matrix.

    Returns:
        The distance matrix.
    """
    return [[math.sqrt(max(0.0, 1 - rho)) for rho in row] for row in c]


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """X with a·x = b, by Gauss–Jordan elimination with partial pivots.

    Args:
        a: A square matrix.
        b: The right-hand side.

    Returns:
        x.

    Raises:
        ValueError: The matrix is singular.
    """
    n = len(a)
    m = [list(row) + [b[i]] for i, row in enumerate(a)]
    scale = max(abs(x) for row in a for x in row)
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) <= 1e-12 * scale:
            raise ValueError("the covariance is singular: the cluster has too few times")
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(n):
            if r != col:
                f = m[r][col] / m[col][col]
                m[r] = list(map(lambda x, y: x - f * y, m[r], m[col]))  # noqa: C417
    return [m[i][n] / m[i][i] for i in range(n)]


def cluster_returns(rows: Sequence[Sequence[float]], labels: Sequence[int]) -> list[list[float]]:
    """Each cluster's returns: the minimum-variance portfolio of its trials, w ∝ Σ⁻¹1.

    Args:
        rows: The trials' returns on shared times, one row per trial.
        labels: Each trial's cluster (:func:`clustered`).

    Returns:
        One row of returns per cluster, in the clusters' order.

    Raises:
        ValueError: The labels don't match the trials, or a cluster's covariance is singular.
    """
    _, t = _shape(rows)
    if len(labels) != len(rows):
        raise ValueError(f"{len(labels)} labels for {len(rows)} trials")
    series = []
    for cluster in range(max(labels) + 1):
        members = [list(rows[i]) for i in range(len(rows)) if labels[i] == cluster]
        cov = [[statistics.covariance(x, y) for y in members] for x in members]
        raw = _solve(cov, [1.0] * len(members))
        weights = [w / sum(raw) for w in raw]
        series.append([sum(weights[j] * members[j][i] for j in range(len(members)))
                       for i in range(t)])  # fmt: skip
    return series


def sharpe_variance(rows: Sequence[Sequence[float]]) -> float:
    """V[{SR_n}]: the variance, with divisor n − 1, of the rows' Sharpe ratios.

    Pass the trials' rows for M trials, or :func:`cluster_returns` for K clusters.

    Args:
        rows: Return series, at least 2.

    Returns:
        The variance, per period.

    Raises:
        ValueError: There are fewer than 2 rows, or a row has no Sharpe ratio.
    """
    ratios = [sharpe_ratio(r) for r in rows]
    if len(ratios) < 2:
        raise ValueError(f"{len(ratios)} series: a variance needs at least 2")
    if any(r is None for r in ratios):
        raise ValueError("a series has no Sharpe ratio: it is constant or too short")
    return statistics.variance(r for r in ratios if r is not None)
