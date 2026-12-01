"""The block bootstraps that the metrics and the tests share (#8, #11).

Each function draws the indices of one bootstrap sample of ``n`` periods. So paired
series, such as a strategy's and its benchmark's returns, are resampled together.

- :func:`circular` joins blocks of a fixed length, wrapping round at the end.
- :func:`stationary` joins blocks of random length, geometric with mean 1/q (Politis &
  Romano 1994), which Hansen's SPA test uses.
- :func:`alternative_paths` resamples circular blocks in vectorized NumPy to report drawdown
  and ruin over alternative histories (#445).
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

BLOCK = 5  # default circular block length, matching StepM (verdict.Case.block)
REPS = 1000  # default alternative paths drawn for drawdown and ruin
RUIN = 0.5  # default drawdown fraction counted as ruin (50% of peak capital)


@dataclass(frozen=True)
class Paths:
    """Drawdown and ruin over circular-block-bootstrapped return paths (#445).

    Attributes:
        median_drawdown: Median maximum drawdown over the bootstrapped paths.
        worst_drawdown: 95th-percentile (5% worst) maximum drawdown over the paths.
        below_start: Share of paths that end below starting wealth.
        ruin: Share of paths whose maximum drawdown exceeds ``ruin_level``.
        ruin_level: The drawdown fraction counted as ruin, in (0, 1).
    """

    median_drawdown: float
    worst_drawdown: float
    below_start: float
    ruin: float
    ruin_level: float


def circular(n: int, block: int, rng: random.Random) -> list[int]:
    """The indices of one circular block bootstrap sample of ``n`` periods.

    Args:
        n: The number of periods, at least 1.
        block: The block length, from 1 to n.
        rng: The random source.

    Returns:
        ``n`` indices. Within a block they are consecutive, modulo n.

    Raises:
        ValueError: ``n`` is below 1, or ``block`` is not between 1 and n.
    """
    message = f"n {n} and block {block}: need n ≥ 1 and 1 ≤ block ≤ n"
    if n < 1:
        raise ValueError(message)
    if not 1 <= block <= n:
        raise ValueError(message)
    idx: list[int] = []
    while len(idx) < n:
        start = rng.randrange(n)
        idx.extend((start + k) % n for k in range(block))
    return idx[:n]


def circular_batch(n: int, block: int, count: int, rng: random.Random) -> np.ndarray:
    """Draw ``count`` circular block bootstrap index rows matching :func:`circular`.

    Uses the same ``rng.randrange(n)`` call sequence as repeated calls to :func:`circular`,
    returning an integer array of shape ``(count, n)``.

    Args:
        n: The number of periods, at least 1.
        block: The block length, from 1 to n.
        count: How many index rows to draw, at least 1.
        rng: The random source.

    Returns:
        Array of shape ``(count, n)`` holding period indices modulo ``n``.

    Raises:
        ValueError: ``n`` is below 1, ``block`` is outside ``[1, n]``, or ``count`` is below 1.
    """
    if n < 1 or not 1 <= block <= n:
        raise ValueError(f"n {n} and block {block}: need n ≥ 1 and 1 ≤ block ≤ n")
    if count < 1:
        raise ValueError(f"count {count}: need count ≥ 1")
    blocks = math.ceil(n / block)
    total = count * blocks
    # Consume the exact same randrange sequence as calling circular() count times.
    starts = np.fromiter(
        (rng.randrange(n) for _ in range(total)), dtype=np.intp, count=total
    ).reshape(count, blocks, 1)
    offsets = np.arange(block, dtype=np.intp)
    return ((starts + offsets) % n).reshape(count, blocks * block)[:, :n]


def stationary(n: int, q: float, rng: random.Random) -> list[int]:
    """The indices of one stationary bootstrap sample of ``n`` periods.

    Each next index follows the last one, modulo n, with probability 1 − q, and is drawn
    afresh with probability q. So blocks are geometric with mean length 1/q.

    Args:
        n: The number of periods, at least 1.
        q: The chance of a new block, in (0, 1].
        rng: The random source.

    Returns:
        ``n`` indices.

    Raises:
        ValueError: ``n`` is below 1, or ``q`` is not in (0, 1].
    """
    if n < 1 or not 0 < q <= 1:
        raise ValueError(f"n {n} and q {q}: need n ≥ 1 and 0 < q ≤ 1")
    randrange, rand = rng.randrange, rng.random
    cur = randrange(n)
    idx = [cur] * n
    # Walk forward with wraparound unless a new geometric block starts with probability q.
    for i in range(1, n):
        if rand() < q:
            cur = randrange(n)
        else:
            cur += 1
            if cur == n:
                cur = 0
        idx[i] = cur
    return idx


def alternative_paths(
    values: Sequence[float],
    *,
    block: int | None = None,
    reps: int = REPS,
    seed: int = 0,
    ruin: float = RUIN,
) -> Paths:
    """Drawdown and ruin across circular-block-bootstrapped return paths (#445).

    Uses the circular block scheme of :func:`circular` with StepM's default block length
    (:data:`BLOCK`), evaluated across all ``reps`` paths in vectorized NumPy.

    Args:
        values: Period returns, at least 2.
        block: Circular block length, from 1 to ``len(values)``. Defaults to
            ``min(BLOCK, len(values))``.
        reps: Number of bootstrapped paths, at least 2.
        seed: Random seed for reproducibility.
        ruin: Maximum drawdown fraction counted as ruin, in (0, 1).

    Returns:
        Summary drawdown and ruin statistics across the bootstrapped paths.

    Raises:
        ValueError: ``len(values) < 2``, ``block`` is outside ``[1, len(values)]``,
            ``reps < 2``, or ``ruin`` is outside ``(0, 1)``.
    """
    n = len(values)
    used = min(BLOCK, n) if block is None else block
    if n < 2 or not 1 <= used <= n or reps < 2:
        raise ValueError(
            f"n {n}, block {used} and reps {reps}: need n ≥ 2, 1 ≤ block ≤ n, reps ≥ 2"
        )
    if not 0 < ruin < 1:
        raise ValueError(f"ruin {ruin} is not in (0, 1)")
    arr = np.asarray(values)
    blocks = math.ceil(n / used)
    # Draw block starts uniformly with wraparound modulo n, matching circular().
    starts = np.random.default_rng(seed).integers(0, n, size=(reps, blocks, 1))
    offsets = np.arange(used)
    idx = ((starts + offsets) % n).reshape(reps, blocks * used)[:, :n]
    wealth = np.cumprod(1.0 + arr[idx], axis=1)
    peak = np.maximum(1.0, np.maximum.accumulate(wealth, axis=1))
    drawdowns = np.max(1.0 - wealth / peak, axis=1)
    return Paths(
        median_drawdown=float(np.quantile(drawdowns, 0.5)),
        worst_drawdown=float(np.quantile(drawdowns, 0.95)),
        below_start=float(np.mean(wealth[:, -1] < 1.0)),
        ruin=float(np.mean(drawdowns > ruin)),
        ruin_level=ruin,
    )
