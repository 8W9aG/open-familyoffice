"""Overfitting signals: PBO by CSCV, and the sensitivity profile of a parameter grid (#11).

Both read the trials that the ledger keeps (#7). PBO takes the matrix of their returns on
shared times (``Ledger.matrix``). The profile takes each parameter set's metric. Neither
has a calibrated level yet (``docs/soundness.md``, O5 and O7). So each is reported beside
DSR, not as a pass or fail on its own.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from itertools import combinations

from open_familyoffice.metrics import sharpe_ratio
from open_familyoffice.splits import blocks


@dataclass(frozen=True)
class Pbo:
    """The probability of backtest overfitting, and what it rests on.

    Attributes:
        pbo: The share of splits in which the trial best in sample ranks at or below the
            median out of sample.
        logits: Each split's λ = ln(ω̄/(1 − ω̄)), where ω̄ is that trial's relative rank.
        blocks: S, the number of blocks the times were cut into.
    """

    pbo: float
    logits: tuple[float, ...]
    blocks: int


def _score(rows: Sequence[Sequence[float]], times: list[int], trial: int) -> float:
    """A trial's Sharpe ratio on the given times, or −∞ where it has none.

    Args:
        rows: The returns, one row per trial.
        times: The indices of the times to use.
        trial: The trial's row.

    Returns:
        The Sharpe ratio. A trial with no ratio ranks lowest.
    """
    sr = sharpe_ratio([rows[trial][t] for t in times])
    return -math.inf if sr is None else sr


def _relative_rank(scores: list[float], trial: int) -> float:
    """``trial``'s rank among ``scores``, from 1 (lowest), ties averaged, over N + 1.

    Args:
        scores: Each trial's score.
        trial: The trial whose rank is wanted.

    Returns:
        ω̄, strictly between 0 and 1.
    """
    x = scores[trial]
    below = sum(s < x for s in scores)
    ties = sum(s == x for s in scores)
    return (below + (ties + 1) / 2) / (len(scores) + 1)


def pbo(
    rows: Sequence[Sequence[float]],
    s: int = 16,
    metric: Callable[[Sequence[Sequence[float]], list[int], int], float] = _score,
) -> Pbo:
    """PBO by combinatorially symmetric cross-validation (Bailey et al., 2017).

    The times are cut into ``s`` contiguous blocks. Each of the C(s, s/2) splits takes half
    the blocks as in-sample and the rest as out-of-sample. In each, the trial best in sample
    is ranked out of sample.

    Args:
        rows: The trials' returns on shared times, one row per trial (``Ledger.matrix``).
            At least 2 trials, and at least ``s`` times.
        s: The number of blocks, even and at least 2. The paper's default is 16, which
            gives 12,870 splits.
        metric: A trial's score on some times. The default is the Sharpe ratio.

    Returns:
        The PBO, the logits and S.

    Raises:
        ValueError: There are fewer than 2 trials, or the rows differ in length. Or ``s``
            is odd or below 2, or there are fewer times than blocks.
    """
    if len(rows) < 2:
        raise ValueError(f"{len(rows)} trial(s): PBO needs at least 2")
    t = len(rows[0])
    if any(len(r) != t for r in rows):
        raise ValueError("the trials' rows differ in length: use the shared times")
    if s < 2 or s % 2:
        raise ValueError(f"s {s} is not an even number of at least 2")
    parts = blocks(t, s)
    trials = range(len(rows))
    logits = []
    for chosen in combinations(range(s), s // 2):
        inside = [i for p in chosen for i in parts[p]]
        outside = [i for p in range(s) if p not in chosen for i in parts[p]]
        best = max(trials, key=lambda n: metric(rows, inside, n))
        w = _relative_rank([metric(rows, outside, n) for n in trials], best)
        logits.append(math.log(w / (1 - w)))
    return Pbo(sum(x <= 0 for x in logits) / len(logits), tuple(logits), s)


@dataclass(frozen=True)
class Profile:
    """A parameter grid's sensitivity profile (Pardo, 2008), with no null behind it.

    Attributes:
        beats: The share of parameter sets whose metric beats the baseline.
        mean: The metric's mean over the grid.
        sd: Its standard deviation over the grid.
        best: The best set's metric.
        best_z: How many standard deviations the best set lies above the mean. A large
            value with a low ``best_neighbours`` marks a peak, not a plateau.
        best_neighbours: The mean of the best set and its neighbours on the grid.
    """

    beats: float
    mean: float
    sd: float
    best: float
    best_z: float
    best_neighbours: float


def sensitivity(grid: dict[tuple[float, ...], float], baseline: float) -> Profile:
    """The sensitivity profile of a metric over a grid of parameter sets.

    A set's neighbours are the sets that differ from it in one parameter, by one step of
    that parameter's values on the grid.

    Args:
        grid: Each parameter set, as a tuple of values in a fixed order, and its metric.
            At least 2 sets, all with the same number of parameters.
        baseline: The metric to beat, such as buy-and-hold's.

    Returns:
        The profile.

    Raises:
        ValueError: There are fewer than 2 sets, or the sets differ in length. Or every
            set has the same metric, so the profile has no spread.
    """
    if len(grid) < 2:
        raise ValueError(f"{len(grid)} parameter set(s): a profile needs at least 2")
    keys = list(grid)
    if len({len(k) for k in keys}) != 1:
        raise ValueError("the parameter sets differ in length")
    values = list(grid.values())
    mean, sd = statistics.fmean(values), statistics.stdev(values)
    if sd == 0:
        raise ValueError("every parameter set has the same metric: no spread to profile")
    best_key = max(keys, key=grid.__getitem__)
    # Each parameter's grid values, in order, to find a set's neighbours one step away.
    axes = [sorted({k[d] for k in keys}) for d in range(len(best_key))]
    near = [best_key]
    for d, axis in enumerate(axes):
        at = axis.index(best_key[d])
        for j in (at - 1, at + 1):
            if 0 <= j < len(axis):
                key = best_key[:d] + (axis[j],) + best_key[d + 1 :]
                if key in grid:
                    near.append(key)
    return Profile(
        beats=sum(v > baseline for v in values) / len(values),
        mean=mean,
        sd=sd,
        best=grid[best_key],
        best_z=(grid[best_key] - mean) / sd,
        best_neighbours=statistics.fmean(grid[k] for k in near),
    )
