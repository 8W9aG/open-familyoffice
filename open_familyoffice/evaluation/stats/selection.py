"""Tests across a family of trials: Hansen's SPA_c and Romano–Wolf's StepM (#11).

Both compare each trial with a benchmark on the same periods. They use the differences
d_k,t = trial k's performance − the benchmark's, at each period t. Performance is a return
or another per-period gain, not a Sharpe ratio (``docs/literature/reality-check-and-spa.md``).

- :func:`spa` asks whether any trial beats the benchmark, after the search. It is SPA_c,
  with the consistent recentring, not White's Reality Check, which poor trials drown.
- :func:`stepm` asks which trials beat it, with the family-wise error controlled. It is the
  studentized form, which keeps its error near the nominal level on dependent data.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from open_familyoffice.evaluation.stats.bootstrap import circular_batch, stationary

_CHUNK_ELEMENTS = 1_000_000  # pragma: no mutate, equivalent: buffer memory bound only


def _differences(rows: Sequence[Sequence[float]], benchmark: Sequence[float]) -> np.ndarray:
    """Each trial's per-period difference from the benchmark as a float array.

    Args:
        rows: Each trial's performance, one row per trial, on the benchmark's periods.
        benchmark: The benchmark's performance.

    Returns:
        Array of shape ``(len(rows), len(benchmark))`` of trial minus benchmark differences.

    Raises:
        ValueError: There is no trial, fewer than 3 periods, or a row differs in length.
    """
    if not rows:
        raise ValueError("no trial to test")
    n = len(benchmark)
    if n < 3:
        raise ValueError(f"{n} period(s): the tests need at least 3")
    if any(len(r) != n for r in rows):
        raise ValueError("a trial's row differs in length from the benchmark's")
    diff: np.ndarray = np.asarray(rows, dtype=float) - np.asarray(benchmark, dtype=float)
    return diff


@dataclass(frozen=True)
class Spa:
    """Hansen's SPA_c test: whether any trial beats the benchmark.

    Attributes:
        statistic: max(0, maxₖ √n·d̄ₖ/ω̂ₖ).
        p_value: The share of bootstrap statistics above it.
        trials: How many trials were tested.
    """

    statistic: float
    p_value: float
    trials: int


def spa(
    rows: Sequence[Sequence[float]],
    benchmark: Sequence[float],
    q: float,
    reps: int = 1000,
    seed: int = 0,
) -> Spa:
    """Hansen's (2005) SPA_c test, with the stationary bootstrap.

    ω̂ₖ is the bootstrap standard deviation of √n·d̄ₖ. In the bootstrap, a trial whose
    √n·d̄ₖ/ω̂ₖ is at or below −√(2 log log n) keeps its mean. Every other trial is
    recentred to 0, the null's boundary.

    Args:
        rows: Each trial's performance, on the benchmark's periods.
        benchmark: The benchmark's performance.
        q: The stationary bootstrap's chance of a new block, in (0, 1]: its mean block
            length is 1/q. Hansen uses 0.25 for quarterly data, White 0.5 for daily data.
        reps: The number of bootstrap samples, at least 2.
        seed: The random seed.

    Returns:
        The statistic and its p-value.

    Raises:
        ValueError: The inputs are malformed, or a trial's difference has no spread.
    """
    d = _differences(rows, benchmark)
    m, n = d.shape
    if reps < 2:
        raise ValueError(f"reps {reps} is below 2")
    root = math.sqrt(n)
    means = d.mean(axis=1)
    # Center rows before resampling so bootstrap deviations avoid cancellation on large offsets.
    centered_t = np.ascontiguousarray((d - means[:, None]).T)
    rng = random.Random(seed)
    chunk = max(1, min(reps, _CHUNK_ELEMENTS // n))  # pragma: no mutate, equivalent: memory
    boot_dev = np.empty((reps, m))
    for start in range(0, reps, chunk):
        end = min(reps, start + chunk)
        counts = np.empty((end - start, n))
        for j in range(end - start):
            counts[j] = np.bincount(stationary(n, q, rng), minlength=n)
        boot_dev[start:end] = (counts @ centered_t) / n
    # ω̂ₖ: the bootstrap spread of √n·d̄ₖ around √n·d̄ₖ.
    omega = root * np.sqrt(np.mean(boot_dev * boot_dev, axis=0))
    if np.any(omega == 0.0):
        raise ValueError("a trial's difference from the benchmark has no spread")
    t = root * means / omega
    statistic = float(max(0.0, float(t.max())))
    mu = np.asarray(recentred(means.tolist(), t.tolist(), n))
    # The statistic is at least 0, so a bootstrap maximum below 0 never counts: no floor.
    stars = np.max(root * (boot_dev + mu) / omega, axis=1)
    return Spa(statistic, float(np.mean(stars > statistic)), m)


def recentred(means: list[float], t: list[float], n: int) -> list[float]:
    """SPA_c's recentring: keep a clearly losing trial's mean, and set the rest to 0.

    A trial is clearly losing when √n·d̄ₖ/ω̂ₖ is at or below −√(2 log log n) (Hansen, 2005).

    Args:
        means: Each trial's mean difference, d̄ₖ.
        t: Each trial's √n·d̄ₖ/ω̂ₖ.
        n: The number of periods, at least 3.

    Returns:
        The mean that each trial keeps in the bootstrap.

    Examples:
        >>> recentred([-0.5, -0.01, 0.2], [-6.0, -0.3, 2.0], 100)
        [-0.5, 0.0, 0.0]
    """
    edge = -math.sqrt(2 * math.log(math.log(n)))
    return [means[k] if t[k] <= edge else 0.0 for k in range(len(means))]


def _dot_last(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    """Inner product along the last axis using batched BLAS matrix multiplication.

    Args:
        left: Array of shape ``(..., n)``.
        right: Array of matching shape ``(..., n)``.

    Returns:
        Array of shape ``left.shape[:-1]`` holding row-wise inner products.
    """
    dots: np.ndarray = (left[..., None, :] @ right[..., :, None])[..., 0, 0]
    return dots


def _lrv_root(dev: np.ndarray, lags: int) -> np.ndarray:
    """Square root of Newey–West long-run variance along the last axis of zero-mean ``dev``.

    The shared ``1 / sqrt(n)`` standard-error factor cancels between observed and bootstrap
    studentized statistics, so StepM compares ratios divided by ``_lrv_root`` directly.

    Args:
        dev: Demeaned difference array of shape ``(..., n)``.
        lags: The Newey–West Bartlett lags, from 0 to ``n - 1``.

    Returns:
        Array of shape ``dev.shape[:-1]`` holding ``sqrt(max(lrv, 0))``.
    """
    n = dev.shape[-1]
    # Bartlett-weighted autocovariances match metrics.long_run_variance across every row at once.
    lrv = _dot_last(dev, dev) / n
    for lag in range(1, lags + 1):  # pragma: no mutate, equivalent: lag lags + 1 has weight 0
        weight = 1.0 - lag / (lags + 1)
        lrv += (2.0 * weight / n) * _dot_last(dev[..., lag:], dev[..., :-lag])
    root: np.ndarray = np.sqrt(np.maximum(lrv, 0.0))
    return root


def stepm(
    rows: Sequence[Sequence[float]],
    benchmark: Sequence[float],
    alpha: float,
    block: int,
    lags: int,
    *,
    reps: int = 1000,
    seed: int,
) -> list[int]:
    """Romano & Wolf's (2005) studentized StepM: which trials beat the benchmark.

    Each trial's statistic is zₖ = d̄ₖ/σ̂ₖ, with a Newey–West σ̂ₖ. Each circular block
    bootstrap sample recomputes σ̂ₖ, so the bootstrap is studentized too. Each step rejects
    the remaining trials whose zₖ exceeds the 1 − alpha quantile of the bootstrap maximum.
    The steps go on until no more trial is rejected.

    Args:
        rows: Each trial's performance, on the benchmark's periods.
        benchmark: The benchmark's performance.
        alpha: The family-wise error rate, in (0, 1).
        block: The circular bootstrap's block length.
        lags: The Newey–West lags, from 0 to n − 1.
        reps: The number of bootstrap samples, at least 2.
        seed: The random seed, which every run states, so that it can be repeated.

    Returns:
        The rows of the trials that beat the benchmark, in order.

    Raises:
        ValueError: The inputs are malformed, a setting is out of range, or a trial's
            difference has no spread.
    """
    d = _differences(rows, benchmark)
    m, n = d.shape
    if not 0 < alpha < 1:
        raise ValueError(f"alpha {alpha} is not in (0, 1)")
    if not 0 <= lags < n:
        raise ValueError(f"lags {lags} is not in [0, {n})")
    if reps < 2:
        raise ValueError(f"reps {reps} is below 2")

    means = d.mean(axis=1)
    centered = d - means[:, None]
    errors = _lrv_root(centered, lags)
    if np.any(errors == 0.0):
        raise ValueError("a trial's difference from the benchmark has no spread")
    z = means / errors
    # Process bootstrap replicates in cache-sized chunks to bound memory on large grids.
    rng = random.Random(seed)
    chunk = max(1, min(reps, _CHUNK_ELEMENTS // (m * n)))  # pragma: no mutate, equivalent: memory
    dev = np.empty((reps, m))
    for start in range(0, reps, chunk):
        end = min(reps, start + chunk)
        idx = circular_batch(n, block, end - start, rng)
        sample = centered[:, idx]
        s_dev = sample.mean(axis=2)
        sample -= s_dev[:, :, None]
        s_errors = np.maximum(_lrv_root(sample, lags), 1e-300)
        dev[start:end] = (s_dev / s_errors).T
    return _step_down(z, dev, alpha)


def _step_down(z: np.ndarray, dev: np.ndarray, alpha: float) -> list[int]:
    """Romano and Wolf's steps: reject, then test the rest again, until none more is rejected.

    Args:
        z: Each trial's studentized statistic.
        dev: Each bootstrap sample's studentized deviation of each trial, shape ``(reps, m)``.
        alpha: The family-wise error rate.

    Returns:
        The rejected trials, in order.
    """
    active = set(range(len(z)))
    rejected: list[int] = []
    q_idx = math.ceil((1 - alpha) * len(dev)) - 1
    for _ in range(len(z)):
        if not active:
            break
        cols = sorted(active)
        maxima = dev[:, cols].max(axis=1)
        critical = float(np.partition(maxima, q_idx)[q_idx])
        newly = [k for k in cols if z[k] > critical]
        if not newly:
            break
        rejected.extend(newly)
        active -= set(newly)
    return sorted(rejected)
