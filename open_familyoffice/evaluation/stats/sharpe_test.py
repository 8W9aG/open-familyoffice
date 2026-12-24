"""Ledoit & Wolf's (2008) test for a difference of two Sharpe ratios (#238).

It tests a strategy's Sharpe ratio against its benchmark's on the same periods
(``docs/soundness.md``, M7). The benchmark is buy-and-hold of its universe, or 1/N. The review is
``docs/literature/sharpe-ratio-difference-test.md``.

Δ = Sh₁ − Sh₂ is a function of the two means and the two uncentred second moments. So
the delta method gives its error from their long-run covariance Ψ.

- :func:`hac_test` estimates Ψ with a Parzen or QS kernel and Andrews' (1991) automatic
  bandwidth. It is the fast first check on long series, but often liberal in small ones.
- :func:`bootstrap_test` is the studentized circular block bootstrap, with the shared
  :func:`open_familyoffice.evaluation.stats.bootstrap.circular`. Its size stayed near the
  nominal level in every design of the paper's Table 1.
- :func:`calibrate_block` picks the bootstrap's block size by the paper's Algorithm 3.1.

**Never the JKM test.** Jobson & Korkie's test, as Memmel corrected it, assumes i.i.d.
normal returns. It rejected a true null up to 14.5% of the time at a nominal 5%.

The HAC error here is not prewhitened. Ledoit and Wolf's own code prewhitens the error of
the observed statistic. In Table 1, with autocorrelation, the plain HAC test rejected
6.9% of true nulls at 5%, and the prewhitened one 6.1%. With i.i.d. returns they agree.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from statistics import NormalDist

from open_familyoffice.evaluation.stats.bootstrap import circular

MIN_PERIODS = 6  # the fewest paired periods: Ψ's small-sample factor is T/(T − 4)
BLOCKS = (1, 2, 4, 6, 8, 10)  # the block sizes that Algorithm 3.1 tries, for T = 120


@dataclass(frozen=True)
class Difference:
    """A test of Sh₁ − Sh₂ against a null value.

    Attributes:
        delta: The observed difference of the two Sharpe ratios, per period.
        se: Its standard error, from the HAC estimate of Ψ.
        p_value: The two-sided p-value.
    """

    delta: float
    se: float
    p_value: float


def _pairs(r1: Sequence[float], r2: Sequence[float]) -> tuple[list[float], list[float]]:
    """The two return series as lists, after checking them.

    Args:
        r1: The first strategy's returns.
        r2: The second's, on the same periods.

    Returns:
        The two lists.

    Raises:
        ValueError: The series differ in length, are shorter than :data:`MIN_PERIODS`, hold
            a value that isn't finite, or one of them doesn't vary.
    """
    a, b = list(r1), list(r2)
    if len(a) != len(b):
        raise ValueError(f"the two series differ in length: {len(a)} and {len(b)}")
    if len(a) < MIN_PERIODS:
        raise ValueError(f"{len(a)} periods: the test needs at least {MIN_PERIODS}")
    if not all(math.isfinite(v) for v in a + b):
        raise ValueError("a return is not a finite number")
    if statistics.pvariance(a) == 0 or statistics.pvariance(b) == 0:
        raise ValueError("a series doesn't vary, so its Sharpe ratio is undefined")
    return a, b


def _moments(a: list[float], b: list[float]) -> tuple[float, float, float, float]:
    """The two means and the two uncentred second moments, with divisor T.

    Args:
        a: The first series.
        b: The second series.

    Returns:
        (μ₁, μ₂, γ₁, γ₂).
    """
    return (statistics.fmean(a), statistics.fmean(b), statistics.fmean([v * v for v in a]),
            statistics.fmean([v * v for v in b]))  # fmt: skip


def difference(r1: Sequence[float], r2: Sequence[float]) -> float:
    """Sh₁ − Sh₂, each the mean over the standard deviation with divisor T.

    Args:
        r1: The first strategy's returns.
        r2: The second's, on the same periods.

    Returns:
        The difference, per period.
    """
    return _delta(_moments(*_pairs(r1, r2)))


def _delta(m: tuple[float, float, float, float]) -> float:
    """Δ from the moments: μ₁/√(γ₁ − μ₁²) − μ₂/√(γ₂ − μ₂²).

    Args:
        m: (μ₁, μ₂, γ₁, γ₂).

    Returns:
        Δ.
    """
    mu1, mu2, g1, g2 = m
    return mu1 / math.sqrt(g1 - mu1 * mu1) - mu2 / math.sqrt(g2 - mu2 * mu2)


def gradient(m: tuple[float, float, float, float]) -> list[float]:
    """The gradient of Δ in (μ₁, μ₂, γ₁, γ₂), for the delta method.

    Args:
        m: (μ₁, μ₂, γ₁, γ₂).

    Returns:
        (γ₁/s₁³, −γ₂/s₂³, −μ₁/(2s₁³), μ₂/(2s₂³)), where sᵢ² = γᵢ − μᵢ².
    """
    mu1, mu2, g1, g2 = m
    c1, c2 = (g1 - mu1 * mu1) ** 1.5, (g2 - mu2 * mu2) ** 1.5
    return [g1 / c1, -g2 / c2, -0.5 * mu1 / c1, 0.5 * mu2 / c2]


def _series(
    a: list[float], b: list[float], m: tuple[float, float, float, float]
) -> list[list[float]]:
    """The four centred series of the delta method: rᵢ − μᵢ and rᵢ² − γᵢ, each period.

    Args:
        a: The first series.
        b: The second series.
        m: Their moments.

    Returns:
        One row of four values per period.
    """
    mu1, mu2, g1, g2 = m
    return [[x - mu1, y - mu2, x * x - g1, y * y - g2] for x, y in zip(a, b, strict=True)]


def parzen(x: float) -> float:
    """The Parzen kernel's weight at ``x``, the lag over the bandwidth.

    Args:
        x: The lag over the bandwidth.

    Returns:
        1 − 6x² + 6|x|³ to |x| = ½, then 2(1 − |x|)³ to 1, then 0.
    """
    x = abs(x)
    if x <= 0.5:
        return 1 - 6 * x * x + 6 * x**3
    return 2 * (1 - x) ** 3 if x <= 1 else 0.0


def quadratic_spectral(x: float) -> float:
    """The quadratic spectral (QS) kernel's weight at ``x``, the lag over the bandwidth.

    Args:
        x: The lag over the bandwidth.

    Returns:
        25/(12π²x²)·(sin(z)/z − cos z), with z = 6πx/5, and 1 at x = 0.
    """
    if x == 0:
        return 1.0
    z = 6 * math.pi * x / 5
    return 25 / (12 * math.pi**2 * x * x) * (math.sin(z) / z - math.cos(z))


# Each kernel, and the constant of Andrews' (1991) automatic bandwidth for it.
KERNELS: dict[str, tuple[Callable[[float], float], float]] = {
    "parzen": (parzen, 2.6614),
    "qs": (quadratic_spectral, 1.3221),
}


def bandwidth(y: list[list[float]], constant: float) -> float:
    """Andrews' (1991) automatic bandwidth, from an AR(1) fit to each series.

    α(2) = Σ 4ρ²σ⁴/(1 − ρ)⁸ / Σ σ⁴/(1 − ρ)⁴ over the four series, each weighted 1.
    The bandwidth is ``constant``·(α(2)·T)^(1/5).

    Args:
        y: The four centred series, one row per period.
        constant: The kernel's constant: 2.6614 for Parzen, 1.3221 for QS.

    Returns:
        The bandwidth, in periods.
    """
    top = bottom = 0.0
    for a in range(4):
        x = [row[a] for row in y]
        lagged = sum(x[t - 1] ** 2 for t in range(1, len(x)))
        if not lagged:
            continue  # a series of zeros has no AR(1) fit and adds nothing
        rho = sum(x[t] * x[t - 1] for t in range(1, len(x))) / lagged
        if rho >= 1:
            continue  # a unit root has no long-run variance to weigh
        resid = [x[t] - rho * x[t - 1] for t in range(1, len(x))]
        s4 = statistics.fmean([e * e for e in resid]) ** 2
        top += 4 * rho * rho * s4 / (1 - rho) ** 8
        bottom += s4 / (1 - rho) ** 4
    return constant * (top / bottom * len(y)) ** 0.2 if bottom else 0.0


def psi_hac(
    y: list[list[float]], kernel: str = "parzen", width: float | None = None
) -> list[list[float]]:
    """The kernel estimate of Ψ, the long-run covariance of the four series.

    Ψ = T/(T − 4)·[Γ₀ + Σⱼ k(j/S)·(Γⱼ + Γⱼ')], with Γⱼ = (1/T)·Σₜ yₜ·yₜ₋ⱼ'. The factor
    T/(T − 4) is Ledoit and Wolf's small-sample adjustment for the four moments.

    Args:
        y: The four centred series, one row per period.
        kernel: A key of :data:`KERNELS`.
        width: The bandwidth S, by default Andrews' automatic one.

    Returns:
        Ψ, a 4 × 4 matrix.

    Raises:
        ValueError: The kernel is unknown.
    """
    if kernel not in KERNELS:
        raise ValueError(f"no kernel {kernel!r}: one of {sorted(KERNELS)}")
    weight, constant = KERNELS[kernel]
    n = len(y)
    s = bandwidth(y, constant) if width is None else width
    psi = [[0.0] * 4 for _ in range(4)]
    for j in range(n):
        w = 1.0 if j == 0 else (weight(j / s) if s else 0.0)
        if w == 0 and kernel == "parzen":
            continue  # the Parzen weight is 0 past the bandwidth
        for t in range(j, n):
            for p in range(4):
                for q in range(4):
                    g = w * y[t][p] * y[t - j][q] / n
                    psi[p][q] += g  # Γⱼ
                    if j:
                        psi[q][p] += g  # Γⱼ', for each lag past 0
    return [[v * n / (n - 4) for v in row] for row in psi]


def _se(grad: list[float], psi: list[list[float]], n: int) -> float:
    """√(∇'Ψ∇/T): the delta method's standard error of Δ.

    Args:
        grad: The gradient of Δ.
        psi: Ψ.
        n: T.

    Returns:
        The standard error, never negative.
    """
    quad = sum(grad[p] * psi[p][q] * grad[q] for p in range(4) for q in range(4))
    return math.sqrt(max(quad, 0.0) / n)


def hac_test(r1: Sequence[float], r2: Sequence[float], *, null: float = 0.0,
             kernel: str = "parzen") -> Difference:  # fmt: skip
    """Test Sh₁ − Sh₂ = ``null`` with a HAC error and the normal distribution.

    Args:
        r1: The first strategy's returns, such as the strategy's.
        r2: The second's, such as its benchmark's, on the same periods.
        null: The difference under the null, 0 by default.
        kernel: A key of :data:`KERNELS`.

    Returns:
        The difference, its error and the two-sided p-value.
    """
    a, b = _pairs(r1, r2)
    m = _moments(a, b)
    delta = _delta(m)
    se = _se(gradient(m), psi_hac(_series(a, b, m), kernel), len(a))
    p = 2 * (1 - NormalDist().cdf(abs(delta - null) / se))
    return Difference(delta, se, p)


def _psi_blocks(y: list[list[float]], block: int) -> list[list[float]]:
    """Ψ from the block means of a bootstrap sample (the paper's §3.2.2).

    With l = ⌊T/b⌋ blocks of b periods, ζⱼ = √b·(the mean of yₜ over block j), and
    Ψ = (1/l)·Σⱼ ζⱼζⱼ'.

    Args:
        y: The four centred series of the sample, one row per period.
        block: The block length b.

    Returns:
        Ψ, a 4 × 4 matrix.
    """
    count = len(y) // block
    scale = 1 / math.sqrt(block)  # √b times the block's mean is its sum over √b
    psi = [[0.0] * 4 for _ in range(4)]
    for j in range(count):
        rows = y[j * block : (j + 1) * block]
        zeta = [scale * sum(r[p] for r in rows) for p in range(4)]
        for p in range(4):
            zp = zeta[p] / count
            row = psi[p]
            for q in range(4):
                row[q] += zp * zeta[q]
    return psi


def bootstrap_test(r1: Sequence[float], r2: Sequence[float], block: int, *, reps: int = 4999,
                   seed: int, null: float = 0.0) -> Difference:  # fmt: skip
    """Test Sh₁ − Sh₂ = ``null`` with the studentized circular block bootstrap.

    The observed statistic is d = |Δ − null|/se, with the HAC error. Each bootstrap sample
    gives d* = |Δ* − Δ|/se*, with se* from its own block estimate of Ψ. The p-value is
    (1 + #{d* ≥ d})/(reps + 1).

    Args:
        r1: The first strategy's returns.
        r2: The second's, on the same periods.
        block: The block length, from 1 to T. :func:`calibrate_block` chooses it.
        reps: The number of bootstrap samples, at least 1.
        seed: The random seed, which every run states, so that it can be repeated.
        null: The difference under the null, 0 by default.

    Returns:
        The difference, its HAC error and the bootstrap p-value.

    Raises:
        ValueError: ``reps`` is below 1, or the block is out of range.
    """
    if reps < 1:
        raise ValueError(f"reps {reps} is below 1")
    observed = hac_test(r1, r2, null=null)
    a, b = list(r1), list(r2)
    n = len(a)
    d = abs(observed.delta - null) / observed.se
    rng = random.Random(seed)
    above = 0
    for _ in range(reps):
        idx = circular(n, block, rng)
        sa, sb = [a[i] for i in idx], [b[i] for i in idx]
        m = _moments(sa, sb)
        if m[2] - m[0] ** 2 <= 0 or m[3] - m[1] ** 2 <= 0:
            above += 1  # a sample with no spread gives no statistic: count it against
            continue
        se = _se(gradient(m), _psi_blocks(_series(sa, sb, m), block), n)
        if se == 0 or abs(_delta(m) - observed.delta) / se >= d:
            above += 1
    return Difference(observed.delta, observed.se, (1 + above) / (reps + 1))


def _var1(a: list[float], b: list[float]) -> tuple[list[list[float]], list[list[float]]]:
    """A VAR(1) fit by least squares: each series on a constant and both lagged series.

    Args:
        a: The first series.
        b: The second series.

    Returns:
        The coefficients, one row (c, on a, on b) per series, and the residuals, one row
        (e₁, e₂) per period from the second.
    """
    x = [[1.0, a[t - 1], b[t - 1]] for t in range(1, len(a))]
    xtx = [[sum(r[i] * r[j] for r in x) for j in range(3)] for i in range(3)]
    coef = [_solve(xtx, [sum(r[i] * s[t + 1] for t, r in enumerate(x)) for i in range(3)])
            for s in (a, b)]  # fmt: skip
    resid = [[s[t + 1] - _fit(coef[k], r[1], r[2]) for k, s in enumerate((a, b))]
             for t, r in enumerate(x)]  # fmt: skip
    return coef, resid


def _pseudo(start: tuple[float, float], coef: list[list[float]], resid: list[list[float]],
            n: int, rng: random.Random, average: int,
            burn: int) -> tuple[list[float], list[float]]:  # fmt: skip
    """One pseudo-series of ``n`` periods from the fitted VAR(1).

    It starts at the data's first pair, and runs ``burn`` + n − 1 steps. Each step adds
    a residual pair that a circular block bootstrap of ``average`` periods draws. The
    last n periods are kept.

    Args:
        start: The data's first pair of returns.
        coef: The VAR(1)'s coefficients.
        resid: Its residual pairs, one per period from the second.
        n: The periods to keep.
        rng: The random source.
        average: The residual bootstrap's block length.
        burn: The periods simulated and dropped first.

    Returns:
        The two pseudo-series.
    """
    steps = burn + n - 1
    draws: list[int] = []
    while len(draws) < steps:
        draws += circular(len(resid), average, rng)
    path = [list(start)]
    for e in draws[:steps]:
        path.append([_fit(coef[k], *path[-1]) + resid[e][k] for k in range(2)])
    return [p[0] for p in path[-n:]], [p[1] for p in path[-n:]]


def _fit(coef: list[float], x: float, y: float) -> float:
    """One VAR(1) equation's fitted value: c + a·x + b·y.

    Args:
        coef: The equation's (c, a, b).
        x: The first series' last value.
        y: The second series' last value.

    Returns:
        The fitted value.
    """
    return coef[0] + coef[1] * x + coef[2] * y


def _solve(m: list[list[float]], v: list[float]) -> list[float]:
    """The solution of a small linear system m·x = v, by Gaussian elimination.

    Args:
        m: A square matrix.
        v: The right-hand side.

    Returns:
        x.

    Raises:
        ValueError: The matrix is singular, such as when a series is constant.
    """
    k = len(v)
    rows = [list(m[i]) + [v[i]] for i in range(k)]
    for c in range(k):
        pivot = max(range(c, k), key=lambda r: abs(rows[r][c]))
        if abs(rows[pivot][c]) < 1e-12:
            raise ValueError("the VAR(1) fit is singular")
        rows[c], rows[pivot] = rows[pivot], rows[c]
        for r in range(k):
            if r != c:
                f = rows[r][c] / rows[c][c]
                rows[r] = [rows[r][i] - f * rows[c][i] for i in range(k + 1)]
    return [rows[i][k] / rows[i][i] for i in range(k)]


def calibrate_block(r1: Sequence[float], r2: Sequence[float], *, blocks: Sequence[int] = BLOCKS,
                    alpha: float = 0.05, sims: int = 1000, reps: int = 199, seed: int,
                    average: int = 5, burn: int = 50) -> int:  # fmt: skip
    """The block size whose bootstrap test rejects a true null nearest ``alpha`` of the time.

    Algorithm 3.1: fit a VAR(1) to the two series, and simulate ``sims`` pseudo-series of
    the same length from it. Each draws its residuals by a circular block bootstrap of
    ``average`` periods, after ``burn`` periods to settle. Then test Δ = Δ̂, the observed
    difference, on each, with each block size. Each simulation runs ``reps`` bootstrap
    samples per block size, so the cost grows as sims × len(blocks) × reps.

    Args:
        r1: The first strategy's returns.
        r2: The second's, on the same periods.
        blocks: The block sizes to try, each from 1 to T.
        alpha: The nominal level, in (0, 1).
        sims: The number of pseudo-series, at least 1.
        reps: The bootstrap samples of each test.
        seed: The random seed.
        average: The block length of the residuals' bootstrap.
        burn: The periods simulated and dropped before each pseudo-series.

    Returns:
        The chosen block size. A tie goes to the earlier one in ``blocks``.

    Raises:
        ValueError: A setting is out of range.
    """
    a, b = _pairs(r1, r2)
    if not blocks or not 0 < alpha < 1 or sims < 1 or burn < 0:
        raise ValueError(f"blocks {list(blocks)}, alpha {alpha}, sims {sims} and burn {burn}: "
                         f"need blocks, 0 < alpha < 1, sims ≥ 1 and burn ≥ 0")  # fmt: skip
    n = len(a)
    target = difference(a, b)
    coef, resid = _var1(a, b)
    rng = random.Random(seed)
    rejected = dict.fromkeys(blocks, 0)
    for _ in range(sims):
        sa, sb = _pseudo((a[0], b[0]), coef, resid, n, rng, average, burn)
        for size in blocks:
            test = bootstrap_test(sa, sb, size, reps=reps, seed=rng.randrange(2**31), null=target)
            rejected[size] += test.p_value <= alpha
    return min(blocks, key=lambda size: abs(rejected[size] / sims - alpha))
