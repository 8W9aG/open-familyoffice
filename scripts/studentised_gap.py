"""Ledoit and Wolf's (2008) studentised test of two Sharpe ratios, fast enough for daily series.

``open_familyoffice.evaluation.stats.sharpe_test.bootstrap_test`` is the project's test. It is
pure Python, and a study that makes many comparisons on thousands of days would wait hours for
it. :func:`p_value` is the same test with the same draws. It sums each block from running
totals, so its time grows with the number of blocks and not with the number of days.
``tests/test_studentised_gap.py`` checks that the two agree.

A study that gives a percentile interval on the difference of two Sharpe ratios gives this
p-value beside it (#4022).
"""

from __future__ import annotations

import random
from collections.abc import Sequence

import numpy as np

from open_familyoffice.evaluation.stats.sharpe_test import KERNELS, MIN_PERIODS, bandwidth, gradient

REPS, SEED = 4999, 0  # the bootstrap samples, as in sharpe_test.bootstrap_test, and their seed


def _moments(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The two means and the two uncentred second moments of the observed series.

    Args:
        a: The first series.
        b: The second series.

    Returns:
        (μ₁, μ₂, γ₁, γ₂).
    """
    return np.array([a.mean(), b.mean(), (a * a).mean(), (b * b).mean()])


def _delta(m: np.ndarray) -> np.ndarray:
    """The difference of the two Sharpe ratios, a period, from the moments in the last axis.

    Args:
        m: The moments (μ₁, μ₂, γ₁, γ₂), one set in each row.

    Returns:
        One difference for each row.
    """
    mu1, mu2, g1, g2 = np.moveaxis(m, -1, 0)
    return mu1 / np.sqrt(g1 - mu1**2) - mu2 / np.sqrt(g2 - mu2**2)


def hac_error(a: np.ndarray, b: np.ndarray) -> float:
    """The standard error of the observed difference, as ``sharpe_test.hac_test`` gives it.

    Args:
        a: The first series.
        b: The second series.

    Returns:
        The error, from the Parzen kernel with Andrews' bandwidth.
    """
    n, m = len(a), _moments(a, b)
    y = np.column_stack([a, b, a * a, b * b]) - m
    weight, constant = KERNELS["parzen"]
    width = bandwidth(y.tolist(), constant)
    psi = y.T @ y / n
    for j in range(1, min(int(width), n - 1) + 1):
        lagged = weight(j / width) * (y[j:].T @ y[:-j]) / n
        psi += lagged + lagged.T
    grad = np.array(gradient(tuple(m.tolist())))
    return float(np.sqrt(max(grad @ psi @ grad * n / (n - 4), 0.0) / n))


def p_value(first: Sequence[float] | np.ndarray, second: Sequence[float] | np.ndarray,
            block: int, *, reps: int = REPS, seed: int = SEED) -> float:  # fmt: skip
    """The two-sided p-value that two series of excess returns have the same Sharpe ratio.

    Args:
        first: One series of returns over the bills.
        second: The other, on the same periods.
        block: The length of the circular blocks, in periods.
        reps: The bootstrap samples.
        seed: The seed of the draws.

    Returns:
        The p-value of ``sharpe_test.bootstrap_test`` with the same block, samples and seed.

    Raises:
        ValueError: The series differ in length, are shorter than one block or than
            ``sharpe_test.MIN_PERIODS``, or one of them doesn't vary.

    Examples:
        >>> p_value([0.01, -0.02, 0.03] * 4, [0.01, -0.02, 0.03] * 4, 2)  # one series twice
        1.0
    """
    a, b = np.asarray(first, dtype=float), np.asarray(second, dtype=float)
    n = len(a)
    if len(b) != n or n < max(MIN_PERIODS, block):
        raise ValueError(f"{n} and {len(b)} periods in blocks of {block}: too few, or not paired")
    if not a.std() or not b.std():
        raise ValueError("a series doesn't vary, so its Sharpe ratio is undefined")
    if np.array_equal(a, b):
        return 1.0  # no difference, and no error to divide it by
    observed = float(_delta(_moments(a, b)))
    d = abs(observed) / hac_error(a, b)
    # A running total over the series twice gives the sum of any block, also a wrapped one.
    values = np.column_stack([a, b, a * a, b * b])
    total = np.vstack([np.zeros(4), np.cumsum(np.vstack([values, values]), axis=0)])
    whole, rest = divmod(n, block)
    draws = whole + (rest > 0)
    rng = random.Random(seed)
    starts = np.array([[rng.randrange(n) for _ in range(draws)] for _ in range(reps)])
    sums = total[starts[:, :whole] + block] - total[starts[:, :whole]]
    moments = sums.sum(axis=1)
    if rest:
        moments = moments + total[starts[:, -1] + rest] - total[starts[:, -1]]
    moments = moments / n
    spread = np.minimum(moments[:, 2] - moments[:, 0] ** 2, moments[:, 3] - moments[:, 1] ** 2)
    flat = spread <= 0  # a sample with no spread gives no statistic: count it against
    moments[flat] = _moments(a, b)
    grad = np.array([gradient(tuple(m)) for m in moments.tolist()])
    # Each block's sum of ∇·y, over the root of the block, is ∇·ζ: the paper's §3.2.2.
    zeta = np.einsum("rbk,rk->rb", sums - block * moments[:, None, :], grad) / block**0.5
    error = np.sqrt((zeta**2).mean(axis=1) / n)
    flat |= error == 0
    error[flat] = 1.0
    above = flat | (np.abs(_delta(moments) - observed) / error >= d)
    return float((1 + above.sum()) / (reps + 1))
