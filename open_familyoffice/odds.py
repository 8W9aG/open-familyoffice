"""Implied probabilities from decimal betting odds by Shin's method (#746).

Every betting strategy and RQ6 (#33) imports :func:`probabilities` as the single source of
truth (``docs/literature/shin-betting-odds.md``). By default it removes the bookmaker's margin
with Shin's (1993) insider-trading model, inverted as in Jullien & Salanié (1994) and
Štrumbelj (2014). Basic proportional normalisation is also provided for comparison.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

METHODS = ("shin", "basic")
TOLERANCE = 1e-12  # convergence tolerance on Shin's insider share z
MAX_ITER = 1000  # upper bound on fixed-point iterations for 3+ outcomes


def _shin_z(pi: Sequence[float], beta: float) -> float:
    """Solve for Shin's insider share ``z`` from inverse odds ``pi`` with booksum ``beta``.

    Uses monotone bisection on ``[0, 1)`` for 3+ outcomes. Direct fixed-point iteration
    oscillates when the overround is small, such as Pinnacle closing odds (#742).

    Args:
        pi: Inverse decimal odds ``1 / o_i``, at least 2.
        beta: Their sum (the booksum), at least 1.

    Returns:
        The insider share ``z`` in ``[0, 1)``.

    Raises:
        RuntimeError: Bisection did not reach :data:`TOLERANCE` within :data:`MAX_ITER` steps.
    """
    if beta == 1.0:
        return 0.0
    n = len(pi)
    if n == 2:
        diff = pi[0] - pi[1]
        return (beta - 1.0) * (diff * diff - beta) / (beta * (diff * diff - 1.0))
    # f(z) = sum_i sqrt(z^2 + 4(1-z)q_i^2/beta) - 2 - (n - 2)z strictly decreases on [0, 1).
    lo, hi = 0.0, 1.0
    for _ in range(MAX_ITER):
        mid = 0.5 * (lo + hi)
        root_sum = sum(math.sqrt(mid * mid + 4.0 * (1.0 - mid) * q * q / beta) for q in pi)
        gap = root_sum - 2.0 - (n - 2) * mid
        if abs(gap) <= TOLERANCE or hi - lo <= TOLERANCE:
            return mid
        if gap > 0.0:
            lo = mid
        else:
            hi = mid
    raise RuntimeError("Shin fixed-point iteration did not converge")


def probabilities(odds: Sequence[float], method: str = "shin") -> tuple[tuple[float, ...], float]:
    """Turn a market's decimal odds into implied probabilities and Shin's ``z`` (#746).

    Args:
        odds: Decimal odds for each mutually exclusive outcome, at least 2, each above 1.
        method: ``"shin"`` (default) or ``"basic"`` proportional normalisation.

    Returns:
        ``(probs, z)`` where ``probs`` sums to 1 and ``z`` is Shin's insider share
        (``0.0`` for ``"basic"`` or a booksum of 1).

    Raises:
        ValueError: Fewer than 2 outcomes, any odds non-finite or ``<= 1``, unknown
            ``method``, or booksum below 1 under Shin's method.

    Examples:
        >>> probs, z = probabilities((1.80, 3.75, 4.33))
        >>> tuple(round(p, 3) for p in probs), round(z, 3)
        ((0.535, 0.25, 0.215), 0.027)
    """
    if method not in METHODS:
        raise ValueError(f"method {method!r}: one of {', '.join(METHODS)}")
    if len(odds) < 2:
        raise ValueError(f"{len(odds)} outcome(s): need at least 2")
    if any(not math.isfinite(o) or o <= 1.0 for o in odds):
        raise ValueError(f"every odds value must be finite and above 1: {list(odds)}")
    pi = [1.0 / o for o in odds]
    beta = sum(pi)
    if method == "basic":
        return tuple(q / beta for q in pi), 0.0
    if beta < 1.0:
        raise ValueError(f"booksum {beta:.6f} is below 1: Shin's method needs non-negative margin")
    z = _shin_z(pi, beta)
    probs = tuple(
        (math.sqrt(z * z + 4.0 * (1.0 - z) * q * q / beta) - z) / (2.0 * (1.0 - z)) for q in pi
    )
    return probs, z
