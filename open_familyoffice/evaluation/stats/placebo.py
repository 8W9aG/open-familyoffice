"""Empirical placebo maximum Sharpe ratio for a regenerable parameter search (#485).

Jaffray Woodriff controls data mining by repeating a search on random targets with the same
distribution (``docs/literature/hedge-fund-market-wizards.md``). Here each regenerated variant's
excess returns over the bill rate are centred to zero mean and multiplied by shared Rademacher
block sign flips. Shared flips keep the cross-variant correlation matrix and local
autocorrelation while removing the signal. That gives an empirical baseline beside DSR's
analytic expected maximum (:func:`metrics.expected_max`).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from open_familyoffice.evaluation.evaluation import WARNING, Check, Estimate
from open_familyoffice.evaluation.stats.metrics import expected_max

REPS = 200  # placebo replicates drawn per searched evaluation
BLOCK = 5  # block length for shared sign flips, matching StepM (bootstrap.BLOCK)
DISAGREE_SIGMAS = 2.0  # spread multiples beyond which placebo and DSR expected max disagree


@dataclass(frozen=True)
class Placebo:
    """Empirical expected maximum Sharpe ratio from running a search on noise (#485).

    Attributes:
        mean: Mean best placebo Sharpe ratio across replicates, per period.
        spread: Sample standard deviation of the best placebo Sharpe ratio across replicates.
        expected_max: DSR's analytic expected maximum SR₀ for the same trials, per period.
        trials: Number of variants in the search.
        reps: Number of placebo replicates drawn.
    """

    mean: float
    spread: float
    expected_max: float
    trials: int
    reps: int


def run(
    runs: Sequence[Sequence[float]],
    variance: float,
    *,
    bills: Sequence[float] | None = None,
    reps: int = REPS,
    block: int = BLOCK,
    seed: int = 0,
) -> Placebo:
    """Compute the empirical placebo maximum Sharpe ratio across ``runs`` (#485).

    Because every sign flip satisfies ``s² == 1``, each variant's sum of squared centred
    excess returns stays fixed across replicates. One matrix product computes every
    replicate's mean and exact sample Sharpe ratio in vectorized NumPy.

    Args:
        runs: Each searched variant's period returns, at least 2 variants of equal length ≥ 2.
        variance: Sample variance of the variants' Sharpe ratios, for DSR's ``expected_max``.
        bills: Optional period bill returns of the same length, subtracted before centring.
        reps: Number of placebo draws, at least 2.
        block: Block length for shared sign flips, at least 1.
        seed: Random seed for reproducible draws.

    Returns:
        The placebo mean, spread, and DSR's analytic expected maximum.

    Raises:
        ValueError: Fewer than 2 variants, uneven or short series, bad ``bills`` length,
            ``reps < 2``, ``block < 1``, or negative ``variance``.
    """
    if len(runs) < 2:
        raise ValueError(f"{len(runs)} variant(s): placebo search needs at least 2")
    lengths = {len(r) for r in runs}
    if len(lengths) != 1 or next(iter(lengths)) < 2:
        raise ValueError("placebo search needs equal-length return series of at least 2 periods")
    if reps < 2:
        raise ValueError(f"reps {reps}: placebo search needs at least 2 draws")
    if block < 1:
        raise ValueError(f"block {block}: block length must be at least 1")

    mat = np.asarray(runs, dtype=float)
    periods = mat.shape[1]
    if bills:
        bill = np.asarray(bills, dtype=float)
        if bill.shape != (periods,):
            raise ValueError(f"bills length {bill.shape} does not match {periods} periods")
        mat = mat - bill

    # Remove each variant's mean so every placebo variant has zero true Sharpe ratio.
    centered = mat - mat.mean(axis=1, keepdims=True)
    # Rademacher sign flips satisfy s^2 == 1, so each variant's sum of squares stays fixed.
    sum_sq = np.einsum("ij,ij->i", centered, centered)

    span = min(block, periods)
    n_blocks = math.ceil(periods / span)
    rng = np.random.default_rng(seed)
    # Share each block's sign flip across variants to keep their cross-sectional correlations.
    block_signs = rng.choice((-1.0, 1.0), size=(reps, n_blocks))
    signs = np.repeat(block_signs, span, axis=1)[:, :periods]

    means = (signs @ centered.T) / periods
    var = np.maximum(sum_sq - periods * (means * means), 0.0) / (periods - 1)
    sd = np.sqrt(var)
    sharpes = np.divide(means, sd, out=np.zeros_like(means), where=sd > 0.0)
    bests = sharpes.max(axis=1)

    analytic = expected_max(len(runs), variance)
    return Placebo(float(bests.mean()), float(bests.std(ddof=1)), analytic, len(runs), reps)


def report(
    runs: Sequence[Sequence[float]],
    variance: float,
    *,
    bills: Sequence[float] | None = None,
    reps: int = REPS,
    block: int = BLOCK,
    seed: int = 0,
) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Report the placebo maximum beside DSR's expected maximum as non-gating diagnostics (#485).

    Args:
        runs: Each searched variant's period returns.
        variance: Sample variance of the variants' Sharpe ratios.
        bills: Optional period bill returns.
        reps: Number of placebo draws.
        block: Block length for shared sign flips.
        seed: Random seed.

    Returns:
        Metrics (``placebo max sharpe`` and ``dsr expected max``) and one non-gating check.
    """
    result = run(runs, variance, bills=bills, reps=reps, block=block, seed=seed)
    gap = abs(result.mean - result.expected_max)
    disagrees = gap > DISAGREE_SIGMAS * result.spread
    reason = (
        f"{WARNING} (#485): placebo max Sharpe {result.mean:.3f} ± {result.spread:.3f} "
        f"against DSR expected max {result.expected_max:.3f} over {result.trials} trials "
        f"({result.reps} draws)"
    )
    if disagrees:
        reason += ": the two disagree, so DSR's trial count may misstate the correlated search"
    metrics = {
        "placebo max sharpe": Estimate(result.mean, result.spread),
        "dsr expected max": Estimate(result.expected_max),
    }
    return metrics, (Check("placebo search", not disagrees, reason),)
