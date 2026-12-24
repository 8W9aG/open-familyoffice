"""The metrics of a strategy's returns, each with its standard error (#8).

Each metric takes per-period returns and gives an :class:`Estimate`: its value, and its
standard error, or None where none is known. The formulas and their sources are in
``docs/soundness.md`` (M1 to M5), with the reviews that support them:

- The Sharpe ratio, with Lo's (2002) IID error, and Lo's η(q), which annualises it for
  returns with lag-1 autocorrelation (#2745).
- The probabilistic Sharpe ratio and its minimum track record length, in the 2026 form
  (López de Prado et al.). This form allows for lag-1 autocorrelation. Also the deflated Sharpe
  ratio (2014), a PSR against the expected best of the trials. It reads its trial count and
  the trials' variance from the ledger (#7).
- The Sortino ratio at a stated target, with De Capitani's (2011) error.
- The maximum drawdown, CVaR and capital efficiency. No formula gives their error, so it
  comes from a circular block bootstrap.

Kurtosis is raw, not excess: 3 for a normal distribution.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from statistics import NormalDist

import numpy as np

from open_familyoffice.autocorrelation import MAX_RHO as MAX_RHO
from open_familyoffice.autocorrelation import annual as annual
from open_familyoffice.autocorrelation import eta as eta
from open_familyoffice.autocorrelation import lag1, sr_variance
from open_familyoffice.bootstrap_blocks import bootstrap_starts as bootstrap_starts
from open_familyoffice.bootstrap_blocks import rows
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.tails import TailIndex as TailIndex
from open_familyoffice.evaluation.stats.tails import tail_index as tail_index

EULER = 0.5772156649015329  # the Euler–Mascheroni constant, in DSR's expected maximum
Z = NormalDist()  # the standard normal distribution


def sharpe_ratio(values: Sequence[float]) -> float | None:
    """The per-period Sharpe ratio: the mean over the sample standard deviation.

    Args:
        values: The returns.

    Returns:
        The ratio, or None with fewer than 2 returns or none that differ.

    Examples:
        >>> sharpe_ratio([1.0, 2.0, 3.0]), sharpe_ratio([0.5]), sharpe_ratio([0.2, 0.2])
        (2.0, None, None)
    """
    if len(values) < 2:
        return None
    sd = statistics.stdev(values)
    return None if sd == 0 else statistics.fmean(values) / sd


def moments(values: Sequence[float]) -> tuple[float, float]:
    """The skewness and the raw kurtosis of ``values``, from their population moments.

    Args:
        values: The returns, at least 2 that differ.

    Returns:
        (skewness, kurtosis). The kurtosis of a normal distribution is 3.

    Examples:
        >>> moments([1.0, 2.0, 3.0, 4.0])
        (0.0, 1.64)
    """
    mean = statistics.fmean(values)
    m2 = statistics.fmean((v - mean) ** 2 for v in values)
    m3 = statistics.fmean((v - mean) ** 3 for v in values)
    m4 = statistics.fmean((v - mean) ** 4 for v in values)
    return m3 / m2**1.5, m4 / m2**2


def _ratio(values: Sequence[float], name: str) -> float:
    """The Sharpe ratio of ``values``, which must exist.

    Args:
        values: The returns.
        name: The metric that needs it, for the error.

    Returns:
        The ratio.

    Raises:
        ValueError: There are fewer than 2 returns, or none that differ.
    """
    sr = sharpe_ratio(values)
    if sr is None:
        raise ValueError(f"{name} needs at least 2 returns that differ")
    return sr


def sharpe(values: Sequence[float]) -> Estimate:
    """The per-period Sharpe ratio, with Lo's IID error √((1 + SR²/2)/T).

    Lo's error assumes normal, independent returns. Report the lag-1 autocorrelation beside
    it (``docs/soundness.md``, M1).

    Args:
        values: The returns.

    Returns:
        The estimate.

    Examples:
        >>> round(sharpe([1.0, 2.0, 3.0]).se, 4)
        1.0
    """
    sr = _ratio(values, "the Sharpe ratio")
    return Estimate(sr, math.sqrt((1 + sr * sr / 2) / len(values)))


def psr_from(sr: float, n: int, skew: float, kurt: float, threshold: float = 0.0,
             rho: float = 0.0) -> float:  # fmt: skip
    """The probabilistic Sharpe ratio from its inputs, in the 2026 form (#2745).

    PSR = Z[(SR − SR₀)/√(V(SR₀)/T)], with V of :func:`sr_variance` taken at the threshold SR₀
    (López de Prado et al. 2026), all at the returns' own period.

    Args:
        sr: The Sharpe ratio, per period.
        n: The number of returns, T.
        skew: Their skewness, γ₃.
        kurt: Their raw kurtosis, γ₄.
        threshold: The Sharpe ratio to beat, SR₀, per period.
        rho: Their lag-1 autocorrelation.

    Returns:
        The probability that the true Sharpe ratio exceeds the threshold.

    Examples:
        >>> round(psr_from(0.456, 24, -2.448, 10.164, rho=0.2), 3)
        0.966
    """
    var = sr_variance(threshold, skew, kurt, rho)
    return Z.cdf((sr - threshold) * math.sqrt(n) / math.sqrt(var))


def psr(values: Sequence[float], threshold: float = 0.0) -> float:
    """The probabilistic Sharpe ratio of ``values`` against ``threshold``, with their ρ̂₁.

    Args:
        values: The returns, in time order.
        threshold: The Sharpe ratio to beat, per period.

    Returns:
        The probability that the true Sharpe ratio exceeds the threshold.
    """
    return psr_from(_ratio(values, "PSR"), len(values), *moments(values), threshold, lag1(values))


def min_track_record(sr: float, skew: float, kurt: float, threshold: float = 0.0,
                     confidence: float = 0.95, rho: float = 0.0) -> float:  # fmt: skip
    """MinTRL: the returns needed to show that the true Sharpe ratio exceeds ``threshold``.

    T* = V(SR₀)·(Z_c/(SR − SR₀))², with V of :func:`sr_variance` taken at the threshold
    (López de Prado et al. 2026, #2745), in periods of the returns' own frequency.

    Args:
        sr: The observed Sharpe ratio, per period.
        skew: The returns' skewness, γ₃.
        kurt: Their raw kurtosis, γ₄.
        threshold: The Sharpe ratio to beat, SR₀, per period.
        confidence: The confidence, in (0, 1).
        rho: The returns' lag-1 autocorrelation.

    Returns:
        The number of returns.

    Raises:
        ValueError: The Sharpe ratio doesn't exceed the threshold, or the confidence is not
            in (0, 1).

    Examples:
        >>> round(min_track_record(0.456, -2.448, 10.164, rho=0.2), 1)
        19.5
    """
    if sr <= threshold:
        raise ValueError(f"the Sharpe ratio {sr} doesn't exceed the threshold {threshold}")
    if not 0 < confidence < 1:
        raise ValueError(f"confidence {confidence} is not in (0, 1)")
    var = sr_variance(threshold, skew, kurt, rho)
    return var * (Z.inv_cdf(confidence) / (sr - threshold)) ** 2


def expected_max(trials: int, variance: float) -> float:
    """SR₀: the expected best Sharpe ratio of ``trials`` with no skill (2014).

    SR₀ = √V·((1 − γ)Z⁻¹[1 − 1/N] + γZ⁻¹[1 − 1/(Ne)]), with γ the Euler–Mascheroni constant.

    Args:
        trials: The number of trials, N, at least 2, from the ledger (#7).
        variance: The variance of the trials' Sharpe ratios, V, per period.

    Returns:
        SR₀, per period.

    Raises:
        ValueError: There are fewer than 2 trials, or the variance is negative.

    Examples:
        >>> round(expected_max(100, 0.5 / 250), 4)
        0.1132
    """
    if trials < 2:
        raise ValueError(f"{trials} trial(s): DSR needs at least 2")
    if variance < 0:
        raise ValueError(f"the variance of the trials' Sharpe ratios is negative: {variance}")
    q1, q2 = Z.inv_cdf(1 - 1 / trials), Z.inv_cdf(1 - 1 / (trials * math.e))
    return math.sqrt(variance) * ((1 - EULER) * q1 + EULER * q2)


def dsr(values: Sequence[float], trials: int, variance: float) -> float:
    """The deflated Sharpe ratio: the PSR against SR₀ of the trials (2014).

    The PSR is the 2026 form, with the returns' ρ̂₁ (:func:`psr`, #2745).

    Args:
        values: The returns of the selected trial, in time order.
        trials: The number of trials, from ``Ledger.count`` (#7).
        variance: The variance of the trials' Sharpe ratios, from ``Ledger.sharpes``.

    Returns:
        The probability that the true Sharpe ratio exceeds the best of the trials by luck.
    """
    return psr(values, expected_max(trials, variance))


def sortino(values: Sequence[float], target: float = 0.0) -> Estimate:
    """The Sortino ratio at ``target``, with De Capitani's delta-method error.

    With Y = X − target, the ratio is mean(Y)/σ⁻, where σ⁻ = (mean of Y² for Y ≤ 0)^½ over
    all n returns. Its variance is σ²/μ₂⁻ − υ(μ₃⁻ − μμ₂⁻)/(μ₂⁻)^(3/2) + υ²(μ₄⁻ − μ₂⁻²)/(4μ₂⁻²),
    where μₖ⁻ is the mean of Yᵏ for Y ≤ 0. The error needs four finite moments.

    Args:
        values: The returns.
        target: The minimum acceptable return, per period. Store it with the result.

    Returns:
        The estimate.

    Raises:
        ValueError: There are fewer than 2 returns, or none is at or below the target, so
            the ratio has no finite value.
    """
    if len(values) < 2:
        raise ValueError("the Sortino ratio needs at least 2 returns")
    y = [v - target for v in values]
    n, mu = len(y), statistics.fmean(y)
    # The lower partial moments are means over all n returns, not over the ones below.
    down = [v for v in y if v <= 0]  # pragma: no mutate, equivalent: Y = 0 adds 0
    m2, m3, m4 = (sum(v**k for v in down) / n for k in (2, 3, 4))
    if m2 == 0:
        raise ValueError(f"no return is below the target {target}: the ratio has no finite value")
    ratio = mu / math.sqrt(m2)
    var_y = statistics.fmean((v - mu) ** 2 for v in y)
    v = var_y / m2 - ratio * (m3 - mu * m2) / m2**1.5 + ratio**2 * (m4 - m2**2) / (4 * m2**2)
    return Estimate(ratio, math.sqrt(max(v, 0.0) / n))


def max_drawdown(values: Sequence[float]) -> float:
    """The largest fall of compounded wealth from a peak, as a share of the peak.

    Args:
        values: The returns, as fractions: 0.01 is 1%.

    Returns:
        The drawdown, from 0 (none) to 1 (all of the wealth).

    Examples:
        >>> round(max_drawdown([0.1, -0.5, 0.2]), 4)
        0.5
    """
    wealth = peak = 1.0
    worst = 0.0
    for r in values:
        wealth *= 1 + r
        peak = max(peak, wealth)
        worst = max(worst, 1 - wealth / peak)
    return worst


def cvar(values: Sequence[float], alpha: float = 0.05) -> float:
    """CVaR (expected shortfall): the mean return of the worst ``alpha`` share of periods.

    Args:
        values: The returns.
        alpha: The share of the worst periods, in (0, 1).

    Returns:
        The mean return of the worst ⌈alpha·n⌉ periods. A loss is negative.

    Raises:
        ValueError: ``alpha`` is not in (0, 1), or there are no returns.

    Examples:
        >>> cvar([0.03, -0.02, 0.01, -0.05], alpha=0.5)
        -0.035
    """
    if not 0 < alpha < 1:
        raise ValueError(f"alpha {alpha} is not in (0, 1)")
    if not values:
        raise ValueError("CVaR needs at least 1 return")
    worst = sorted(values)[: exceedances(len(values), alpha)]
    return statistics.fmean(worst)


def cvar_estimate(values: Sequence[float], alpha: float = 0.05, lags: int = 5) -> Estimate:
    """CVaR with Chen's (2008) standard error, which allows for dependent returns.

    The sample CVaR is the mean of the worst ⌈alpha·n⌉ returns (:func:`cvar`). Let $q$ be the
    largest of them, and $Z_t = (q - r_t)\\,1(r_t \\le q)$. Chen's expansion writes the error
    as $1/\\alpha$ times the mean of $Z_t$. So its variance is $\\mathrm{LRV}(Z)/(n\\alpha^2)$.
    :func:`long_run_variance` gives the long-run variance. The review is
    ``docs/literature/expected-shortfall.md``.

    Args:
        values: The returns, at least 2.
        alpha: The share of the worst periods, in (0, 1).
        lags: The Newey–West lags, from 0 to n − 1. Set 0 for independent returns.

    Returns:
        The CVaR and its standard error. The error rests on only ⌈alpha·n⌉ returns
        (:func:`exceedances`), so treat it with care when that is small.

    Raises:
        ValueError: There are fewer than 2 returns, or ``lags`` is out of range.
    """
    n = len(values)
    if n < 2:
        raise ValueError(f"{n} return(s): CVaR's error needs at least 2")
    if not 0 <= lags < n:
        raise ValueError(f"lags {lags} is not in [0, {n})")
    value = cvar(values, alpha)
    q = sorted(values)[exceedances(n, alpha) - 1]
    z = [(q - r) if r <= q else 0.0 for r in values]  # pragma: no mutate, equivalent: q - q is 0
    return Estimate(value, math.sqrt(max(long_run_variance(z, lags), 0.0) / n) / alpha)


def exceedances(n: int, alpha: float) -> int:
    """How many returns CVaR averages: ⌈alpha·n⌉, its effective sample size.

    Args:
        n: The number of returns.
        alpha: The share of the worst periods.

    Returns:
        The count.

    Examples:
        >>> exceedances(250, 0.05), exceedances(250, 0.01)
        (13, 3)
    """
    return math.ceil(alpha * n)


def capital_efficiency(pnl: Sequence[float], margin: Sequence[float]) -> float:
    """The return on margin: the mean profit per period over the mean margin held.

    Args:
        pnl: Each period's profit or loss, in the account's currency.
        margin: Each period's margin held, in the same currency, above 0 on average.

    Returns:
        The return on margin, per period.

    Raises:
        ValueError: The series differ in length, or the mean margin is not above 0.

    Examples:
        >>> capital_efficiency([10.0, -5.0, 15.0], [100.0, 100.0, 100.0])
        0.0666...
    """
    if len(pnl) != len(margin) or not pnl:
        raise ValueError(f"{len(pnl)} profits against {len(margin)} margins")
    mean_margin = statistics.fmean(margin)
    if mean_margin <= 0:
        raise ValueError(f"the mean margin is {mean_margin}, not above 0")
    return statistics.fmean(pnl) / mean_margin


def long_run_variance(values: Sequence[float], lags: int) -> float:
    """The Newey–West (Bartlett) long-run variance of ``values``.

    It is the variance plus 2·Σₖ (1 − k/(lags + 1))·γₖ over the autocovariances γₖ up to
    ``lags``. The mean of n values has 1/n of it as its variance. The weights fall to 0 at
    lags + 1, which keeps the sum from going negative.

    Args:
        values: The series, in time order.
        lags: The autocovariance lags, from 0 to len(values) − 1.

    Returns:
        The long-run variance, with divisor n.

    Examples:
        >>> round(long_run_variance([1.0, 2.0, 2.0, 1.0, 3.0], 1), 4)
        0.312
    """
    arr = np.asarray(values, dtype=float)
    n = len(arr)
    dev = arr - float(arr.mean())
    variance = float(np.dot(dev, dev)) / n
    for k in range(1, lags + 1):  # pragma: no mutate, equivalent: lag lags + 1 has weight 0
        weight = 1 - k / (lags + 1)
        variance += 2 * weight * float(np.dot(dev[k:], dev[:-k])) / n
    return variance


def bootstrap_se(
    statistic: Callable[[list[int]], float], n: int, block: int, reps: int = 1000, seed: int = 0,
    starts: np.ndarray | None = None,
) -> float:  # fmt: skip
    """The standard error of ``statistic`` by a circular block bootstrap.

    Each draw joins blocks of ``block`` consecutive periods, wrapping round at the end,
    until it has ``n`` periods. ``statistic`` takes the drawn periods' indices, so it can
    resample paired series, such as profit and margin, together.

    Args:
        statistic: The statistic of the periods with the given indices.
        n: The number of periods.
        block: The block length, at least 1. It should cover the returns' dependence.
        reps: The number of draws, at least 2.
        seed: The random seed, so that the error can be repeated.
        starts: The draws' blocks' starts from :func:`bootstrap_starts` with the same ``n``,
            ``block``, ``reps`` and ``seed``, or None to draw them. Several statistics of the
            same periods can share them, and so draw once (#1748).

    Returns:
        The standard deviation of the statistic over the draws.

    Raises:
        ValueError: ``n`` is below 2, ``block`` is not in [1, n], or ``reps`` is below 2.
    """
    if n < 2 or not 1 <= block <= n or reps < 2:
        raise ValueError(
            f"n {n}, block {block} and reps {reps}: need n ≥ 2, 1 ≤ block ≤ n, reps ≥ 2"
        )
    starts = bootstrap_starts(n, block, reps, seed) if starts is None else starts
    return statistics.stdev(statistic(idx) for idx in rows(starts, n, block))


def bootstrapped(
    metric: Callable[[list[float]], float],
    values: Sequence[float],
    block: int,
    reps: int = 1000,
    seed: int = 0,
) -> Estimate:
    """A metric of ``values`` with its circular block bootstrap error.

    Args:
        metric: The metric of a list of returns, such as :func:`max_drawdown` or
            :func:`cvar`.
        values: The returns.
        block: The block length.
        reps: The number of draws.
        seed: The random seed.

    Returns:
        The estimate.

    Examples:
        >>> e = bootstrapped(max_drawdown, [0.1, -0.2, 0.05, -0.1, 0.2, -0.05], block=2)
        >>> round(e.value, 4), e.se > 0
        (0.244, True)
    """
    data = list(values)
    se = bootstrap_se(lambda idx: metric([data[i] for i in idx]), len(data), block, reps, seed)
    return Estimate(metric(data), se)


def mean_gross(held: Sequence[Mapping[str, float]]) -> float:
    """A run's mean gross exposure: the mean over its periods of Σ|w|.

    It was in :mod:`verdict`, which still imports it. A report in the simulate phase reads it
    too, so it is here, where a change to the verdict doesn't touch it (#3196).

    Args:
        held: The weights held over each period.

    Returns:
        The mean, or 0 for a run with no periods.
    """
    return statistics.fmean(sum(abs(w) for w in h.values()) for h in held) if held else 0.0
