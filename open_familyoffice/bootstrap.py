"""The block bootstraps that the metrics and the tests share (#8, #11).

Each function draws the indices of one bootstrap sample of ``n`` periods. So paired
series, such as a strategy's and its benchmark's returns, are resampled together.

- :func:`circular` joins blocks of a fixed length, wrapping round at the end.
- :func:`stationary` joins blocks of random length, geometric with mean 1/q (Politis &
  Romano 1994), which Hansen's SPA test uses.
"""

from __future__ import annotations

import random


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
    idx = [rng.randrange(n)]
    while len(idx) < n:
        idx.append(rng.randrange(n) if rng.random() < q else (idx[-1] + 1) % n)
    return idx
