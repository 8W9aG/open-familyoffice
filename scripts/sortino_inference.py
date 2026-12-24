"""The estimators and return processes of the Sortino ratio study (#29, RQ2).

The Sortino ratio here is the one that
``open_familyoffice.evaluation.stats.metrics.sortino`` computes. With excess returns
Y = X − k over a target k, it is mean(Y)/σ⁻. Here σ⁻ is the root of the mean of
Y² 1{Y ≤ 0}, and the mean runs over all n returns. The functions here
compute it for many samples at once, one sample per row, with numpy.
``tests/test_sortino_inference.py`` checks them against ``metrics.sortino``.

The return processes have zero-mean shocks with a stated standard deviation. A sample's
returns are a mean plus the shocks. So the true ratio of a process depends only on its
mean, and :func:`mean_for` finds the mean that gives a stated true ratio.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

DAILY, MONTHLY = 252, 12  # periods a year
SD = {DAILY: 0.01, MONTHLY: 0.045}  # the shocks' standard deviation, per period
GARCH = (0.08, 0.90)  # GARCH(1,1)'s α and β; the constant sets the unconditional variance
BURN = 500  # the GARCH periods dropped before a sample starts
RHO = 0.2  # AR(1)'s autocorrelation
DF = 5  # the Student t's degrees of freedom
PROCESSES = ("normal", "t5", "garch", "ar1")
TRUTH_DRAWS = 4_000_000  # the draws that fix the true ratio of a process with no closed form
Z95 = NormalDist().inv_cdf(0.975)
N01 = NormalDist()

Rng = np.random.Generator
Array = np.ndarray


def garch_sd(z: Array, sd: float) -> Array:
    """The conditional standard deviation of GARCH(1,1) shocks from standard normal draws.

    The shocks are the deviation times the draws. Their unconditional deviation is ``sd``.

    Args:
        z: Standard normal draws, one row per sample, with :data:`BURN` extra columns.
        sd: The unconditional standard deviation.

    Returns:
        The deviations, of z's shape. Drop the first :data:`BURN` columns before use.
    """
    alpha, beta = GARCH
    omega = sd**2 * (1 - alpha - beta)
    var = np.full(z.shape[0], sd**2)
    out = np.empty_like(z)
    for t in range(z.shape[1]):
        out[:, t] = np.sqrt(var)
        var = omega + alpha * (out[:, t] * z[:, t]) ** 2 + beta * var
    return out


def _ar1(z: Array, sd: float) -> Array:
    """AR(1) shocks with autocorrelation :data:`RHO` and stationary deviation ``sd``.

    Args:
        z: Standard normal draws, one row per sample.
        sd: The stationary standard deviation.

    Returns:
        The shocks, which start in the stationary distribution.
    """
    out = np.empty_like(z)
    out[:, 0] = sd * z[:, 0]
    innovation = sd * math.sqrt(1 - RHO**2)
    for t in range(1, z.shape[1]):
        out[:, t] = RHO * out[:, t - 1] + innovation * z[:, t]
    return out


def shocks(process: str, rng: Rng, rows: int, n: int, sd: float) -> Array:
    """Zero-mean shocks of a process, one sample of ``n`` periods per row.

    Args:
        process: One of :data:`PROCESSES`.
        rng: The random generator.
        rows: The samples.
        n: The periods in each sample.
        sd: The shocks' standard deviation.

    Returns:
        An array of shape (rows, n).

    Raises:
        ValueError: The process is not one of :data:`PROCESSES`.
    """
    if process == "normal":
        return sd * rng.standard_normal((rows, n))
    if process == "t5":
        return sd * rng.standard_t(DF, (rows, n)) / math.sqrt(DF / (DF - 2))
    if process == "garch":
        z = rng.standard_normal((rows, n + BURN))
        return np.asarray((garch_sd(z, sd) * z)[:, BURN:])
    if process == "ar1":
        return _ar1(rng.standard_normal((rows, n)), sd)
    raise ValueError(f"unknown process {process!r}")


def normal_ratio(mean: float, sd: float) -> float:
    """The true Sortino ratio at target 0 of Normal returns, per period.

    E[Y² 1{Y ≤ 0}] = (μ² + σ²)Φ(−μ/σ) − μσφ(μ/σ) for Y ~ N(μ, σ²).

    Args:
        mean: The mean μ.
        sd: The standard deviation σ.

    Returns:
        The ratio μ/σ⁻.
    """
    c = -mean / sd
    m2 = (mean**2 + sd**2) * N01.cdf(c) - mean * sd * N01.pdf(c)
    return mean / math.sqrt(m2)


def _sample_ratio(mean: float, draws: Array) -> float:
    """The Sortino ratio at target 0 of ``mean`` plus a large sample of shocks.

    Args:
        mean: The mean.
        draws: The shocks.

    Returns:
        The ratio.
    """
    down = np.minimum(mean + draws, 0.0)
    return mean / math.sqrt(float(np.mean(down**2)))


def mean_for(process: str, ratio: float, sd: float, seed: int = 0) -> float:
    """The mean that gives a process a true Sortino ratio of ``ratio`` per period.

    The Normal and AR(1) processes have Normal margins, so the closed form fixes the ratio.
    The others use :data:`TRUTH_DRAWS` draws of the shocks. The search is a bisection,
    because the ratio rises with the mean.

    Args:
        process: One of :data:`PROCESSES`.
        ratio: The true ratio, per period, at target 0.
        sd: The shocks' standard deviation.
        seed: The seed of the draws.

    Returns:
        The mean.
    """
    if process in ("normal", "ar1"):
        ratio_of = lambda m: normal_ratio(m, sd)  # noqa: E731
    else:
        rows = TRUTH_DRAWS // 2000
        draws = shocks(process, np.random.default_rng(seed), rows, 2000, sd).ravel()
        ratio_of = lambda m: _sample_ratio(m, draws)  # noqa: E731
    low, high = -3 * sd, 3 * sd
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if ratio_of(mid) < ratio else (low, mid)
    return (low + high) / 2


def ratios(y: Array) -> tuple[Array, Array]:
    """The Sortino ratio of each row at target 0, with De Capitani's i.i.d. error.

    The formulas are those of ``metrics.sortino``. A row with no return at or below 0 has
    no finite ratio, and gets NaN.

    Args:
        y: The excess returns, one sample per row.

    Returns:
        The ratios and their standard errors.
    """
    n = y.shape[1]
    mu = y.mean(axis=1)
    down = np.minimum(y, 0.0)
    m2, m3, m4 = ((down**k).mean(axis=1) for k in (2, 3, 4))
    with np.errstate(divide="ignore", invalid="ignore"):
        m2 = np.where(m2 > 0, m2, np.nan)
        ratio = mu / np.sqrt(m2)
        var = y.var(axis=1)
        v = var / m2 - ratio * (m3 - mu * m2) / m2**1.5 + ratio**2 * (m4 - m2**2) / (4 * m2**2)
    return ratio, np.sqrt(np.maximum(v, 0.0) / n)


def influence(y: Array) -> Array:
    """The influence function of each row's Sortino ratio, one value per period.

    For the ratio μ/√μ₂⁻, it is (Yₜ − μ)/√μ₂⁻ − υ(Dₜ − μ₂⁻)/(2μ₂⁻), with Dₜ = Yₜ² 1{Yₜ ≤ 0}.
    Its variance is De Capitani's i.i.d. variance, and its long-run variance is the variance
    for dependent returns.

    Args:
        y: The excess returns, one sample per row.

    Returns:
        An array of y's shape.
    """
    mu = y.mean(axis=1, keepdims=True)
    d = np.minimum(y, 0.0) ** 2
    m2 = d.mean(axis=1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = mu / np.sqrt(m2)
        return np.asarray((y - mu) / np.sqrt(m2) - ratio * (d - m2) / (2 * m2))


def lags(n: int) -> int:
    """The Newey–West lags for ``n`` periods: ⌊4(n/100)^(2/9)⌋.

    Args:
        n: The periods.

    Returns:
        The lags, at least 1.
    """
    return max(1, math.floor(4 * (n / 100) ** (2 / 9)))


def hac_se(f: Array) -> Array:
    """The Newey–West standard error of the mean of each row of an influence function.

    Args:
        f: The influence values, one row per sample, each with mean 0.

    Returns:
        The standard errors.
    """
    n = f.shape[1]
    lrv = (f**2).mean(axis=1)
    for k in range(1, lags(n) + 1):
        weight = 1 - k / (lags(n) + 1)
        lrv = lrv + 2 * weight * (f[:, k:] * f[:, :-k]).sum(axis=1) / n
    return np.asarray(np.sqrt(np.maximum(lrv, 0.0) / n))


def block(n: int) -> int:
    """The mean block length of the stationary bootstrap: about n^(1/3).

    Args:
        n: The periods.

    Returns:
        The length, at least 2.
    """
    return max(2, round(n ** (1 / 3)))


def stationary(rng: Rng, n: int, size: int) -> Array:
    """Indices of ``size`` draws of the stationary bootstrap (Politis & Romano, 1994).

    Each period starts a new block at a random place with chance 1/:func:`block`.
    Otherwise it follows the period before, and wraps round at the end.

    Args:
        rng: The random generator.
        n: The periods.
        size: The draws.

    Returns:
        An integer array of shape (size, n).
    """
    new = rng.random((size, n)) < 1 / block(n)
    new[:, 0] = True
    starts = rng.integers(0, n, (size, n))
    t = np.arange(n)
    last = np.maximum.accumulate(np.where(new, t, 0), axis=1)
    return np.asarray((np.take_along_axis(starts, last, axis=1) + t - last) % n)


def wilson(hits: int, total: int) -> list[float]:
    """The 95% Wilson interval of a share.

    Args:
        hits: The successes.
        total: The trials, at least 1.

    Returns:
        The low and high ends, rounded to 4 places.
    """
    p = hits / total
    centre = (p + Z95**2 / (2 * total)) / (1 + Z95**2 / total)
    half = Z95 * math.sqrt(p * (1 - p) / total + Z95**2 / (4 * total**2)) / (1 + Z95**2 / total)
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]
