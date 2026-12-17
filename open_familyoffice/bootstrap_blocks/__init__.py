"""A circular block bootstrap's draws, kept as their blocks' starts (#1748).

:func:`bootstrap.circular` draws one sample's indices. Here the same ``randrange`` calls give
each block's first index, for many draws at once. :func:`rows` and :func:`circular_batch`
give the indices from them. Several statistics of the same periods can share one set of starts.
"""

from __future__ import annotations

import math
import random
from collections.abc import Iterator

import numpy as np


def block_starts(n: int, block: int, count: int, rng: random.Random) -> np.ndarray:
    """The first index of each block of ``count`` draws of :func:`circular` (#1748).

    It calls ``rng.randrange(n)`` in the same order as ``count`` calls of :func:`circular`. So
    :func:`rows` gives the same indices from it, and the starts take ``block`` times less
    memory than the indices.

    Args:
        n: The number of periods, at least 1.
        block: The block length, from 1 to n.
        count: How many draws, at least 1.
        rng: The random source.

    Returns:
        An integer array of shape ``(count, ceil(n / block))``.

    Raises:
        ValueError: ``n`` is below 1, ``block`` is outside ``[1, n]``, or ``count`` is below 1.
    """
    if n < 1 or not 1 <= block <= n:
        raise ValueError(f"n {n} and block {block}: need n ≥ 1 and 1 ≤ block ≤ n")
    if count < 1:
        raise ValueError(f"count {count}: need count ≥ 1")
    blocks = math.ceil(n / block)
    total = count * blocks
    return np.fromiter((rng.randrange(n) for _ in range(total)), dtype=np.intp,
                       count=total).reshape(count, blocks)  # fmt: skip


def _indices(starts: np.ndarray, n: int, block: int) -> np.ndarray:
    """The indices of draws from their blocks' starts: ``block`` consecutive ones, modulo n.

    Args:
        starts: The starts, of shape ``(count, blocks)`` (:func:`block_starts`).
        n: The number of periods.
        block: The block length.

    Returns:
        An integer array of shape ``(count, n)``.
    """
    count, blocks = starts.shape
    offsets = np.arange(block, dtype=np.intp)
    return ((starts[:, :, None] + offsets) % n).reshape(count, blocks * block)[:, :n]


def rows(starts: np.ndarray, n: int, block: int) -> Iterator[list[int]]:
    """Each draw's indices, as :func:`circular` gives them, from :func:`block_starts`.

    Args:
        starts: The starts.
        n: The number of periods.
        block: The block length.

    Yields:
        The indices of one draw, as a list.
    """
    for row in starts:
        yield _indices(row[None, :], n, block)[0].tolist()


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
    return _indices(block_starts(n, block, count, rng), n, block)


def bootstrap_starts(n: int, block: int, reps: int = 1000, seed: int = 0) -> np.ndarray:
    """The draws of ``metrics.bootstrap_se``, as their blocks' starts, to share between statistics.

    Args:
        n: The number of periods, at least 1.
        block: The block length, from 1 to n.
        reps: The number of draws, at least 1.
        seed: The random seed.

    Returns:
        The starts (:func:`block_starts`).
    """
    return block_starts(n, block, reps, random.Random(seed))
