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
import statistics
from collections.abc import Sequence
from dataclasses import dataclass

from open_familyoffice.bootstrap import circular, stationary
from open_familyoffice.metrics import long_run_variance


def _differences(rows: Sequence[Sequence[float]], benchmark: Sequence[float]) -> list[list[float]]:
    """Each trial's per-period difference from the benchmark.

    Args:
        rows: Each trial's performance, one row per trial, on the benchmark's periods.
        benchmark: The benchmark's performance.

    Returns:
        One row of differences per trial.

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
    return [[r[t] - benchmark[t] for t in range(n)] for r in rows]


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
    n, root = len(benchmark), math.sqrt(len(benchmark))
    if reps < 2:
        raise ValueError(f"reps {reps} is below 2")
    means = [statistics.fmean(row) for row in d]
    rng = random.Random(seed)
    samples = [stationary(n, q, rng) for _ in range(reps)]
    boot = [[statistics.fmean(row[i] for i in idx) for row in d] for idx in samples]
    # ω̂ₖ: the bootstrap spread of √n·d̄ₖ around √n·d̄ₖ.
    omega = [math.sqrt(statistics.fmean((root * (b[k] - means[k])) ** 2 for b in boot))
             for k in range(len(d))]  # fmt: skip
    if any(w == 0 for w in omega):
        raise ValueError("a trial's difference from the benchmark has no spread")
    t = [root * means[k] / omega[k] for k in range(len(d))]
    statistic = max(0.0, *t)
    mu = recentred(means, t, n)
    # The statistic is at least 0, so a bootstrap maximum below 0 never counts: no floor.
    stars = [max(root * (b[k] - means[k] + mu[k]) / omega[k] for k in range(len(d)))
             for b in boot]  # fmt: skip
    return Spa(statistic, sum(s > statistic for s in stars) / reps, len(d))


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
    n = len(benchmark)
    if not 0 < alpha < 1:
        raise ValueError(f"alpha {alpha} is not in (0, 1)")
    if not 0 <= lags < n:
        raise ValueError(f"lags {lags} is not in [0, {n})")
    if reps < 2:
        raise ValueError(f"reps {reps} is below 2")

    means, errors = [statistics.fmean(row) for row in d], [_se(row, lags) for row in d]
    if any(e == 0 for e in errors):
        raise ValueError("a trial's difference from the benchmark has no spread")
    z = [means[k] / errors[k] for k in range(len(d))]
    rng = random.Random(seed)
    dev = []  # each bootstrap sample's studentized deviation of each trial
    for _ in range(reps):
        idx = circular(n, block, rng)
        sample = [[row[i] for i in idx] for row in d]
        dev.append([(statistics.fmean(sample[k]) - means[k]) / max(_se(sample[k], lags), 1e-300)
                    for k in range(len(d))])  # fmt: skip
    return _step_down(z, dev, alpha)


def _se(values: list[float], lags: int) -> float:
    """The Newey–West standard error of the mean of ``values``.

    Args:
        values: One trial's differences, or a bootstrap sample of them.
        lags: The Newey–West lags.

    Returns:
        The standard error.
    """
    return math.sqrt(max(long_run_variance(values, lags), 0.0) / len(values))


def _step_down(z: list[float], dev: list[list[float]], alpha: float) -> list[int]:
    """Romano and Wolf's steps: reject, then test the rest again, until none more is rejected.

    Args:
        z: Each trial's studentized statistic.
        dev: Each bootstrap sample's studentized deviation of each trial.
        alpha: The family-wise error rate.

    Returns:
        The rejected trials, in order.
    """
    active, rejected = set(range(len(z))), []
    while active:
        maxima = sorted(max(row[k] for k in active) for row in dev)
        critical = maxima[math.ceil((1 - alpha) * len(dev)) - 1]
        newly = sorted(k for k in active if z[k] > critical)
        if not newly:
            break
        rejected += newly
        active -= set(newly)
    return sorted(rejected)
