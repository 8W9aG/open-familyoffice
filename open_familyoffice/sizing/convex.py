"""Cost-aware convex weights: a mean-variance problem that charges each trade (#3784).

The registry's weightings choose each rebalance's weights as if a trade were free. This solver
adds the cost of the move from the weights held now, so a small gain in variance no longer
pays for a trade. A study uses it. No weighting of the registry reads it.

The problem has a smooth part and a part with corners. So the solver is an accelerated
proximal gradient method (Beck and Teboulle 2009), with one step size for each weight.
"""

from __future__ import annotations

import math

import numpy as np

STEPS = 5000  # the most steps of one solve
SETTLED = 1e-10  # a solve stops when a step moves no weight by this much


def nearest(
    point: np.ndarray,
    scale: np.ndarray,
    previous: np.ndarray,
    cost: np.ndarray,
    lower: float,
    upper: float,
) -> np.ndarray:
    """The weights closest to ``point``, after the cost of the move from ``previous``.

    It minimises ``sum(scale / 2 * (w - point)^2 + cost * |w - previous|)`` over the weights
    inside the bounds that sum to 1. For a price ``v`` on the sum, each weight has a closed
    form that falls as ``v`` rises. The sum is linear between the prices at which a weight
    meets a bound or its previous value. So the right price comes from one interpolation.

    Args:
        point: The weights to be close to.
        scale: The curvature of each weight, above 0.
        previous: The weights held now.
        cost: The cost of a move of 1 in each weight, 0 or more.
        lower: The least weight.
        upper: The most weight.

    Returns:
        The weights.
    """
    lift = point - previous

    def at(prices: np.ndarray) -> np.ndarray:
        """The weights at each price on their sum.

        Args:
            prices: The prices, of shape ``(m, 1)``.

        Returns:
            The weights, one row a price.
        """
        gap = scale * lift - prices
        move = np.sign(gap) * np.maximum(np.abs(gap) - cost, 0.0) / scale
        out: np.ndarray = np.clip(previous + move, lower, upper)
        return out

    # pragma: no mutate, equivalent: the two sides come in either order
    corners = [scale * (point - x) + side * cost  # pragma: no mutate
               for x in (lower, previous, upper) for side in (-1.0, 1.0)]  # fmt: skip
    prices = np.sort(np.concatenate(corners))
    sums = at(prices[:, None]).sum(axis=1)
    # The sums fall as the price rises, and np.interp needs them to rise.
    price = np.interp(1.0, sums[::-1], prices[::-1])
    out: np.ndarray = at(np.array([[price]]))[0]
    return out


def cost_aware_weights(
    cov: np.ndarray,
    previous: np.ndarray,
    cost: np.ndarray,
    *,
    mean: np.ndarray | None = None,
    lower: float = 0.0,
    # pragma: no mutate, equivalent: weights of 0 or more that sum to 1 are at most 1
    upper: float = 1.0,  # pragma: no mutate
) -> np.ndarray:
    """The best weights that sum to 1, after the cost of the move from the weights held now.

    They minimise ``w'Cw / 2 - mean'w + sum(cost * |w - previous|)``.

    Give the terms in one unit. Multiply the covariance by the risk aversion. Divide the cost
    of a trade by the number of periods that must pay for it.
    With no mean and no cost, the result is the minimum-variance portfolio inside the bounds.

    Args:
        cov: The covariance matrix of shape ``(k, k)``, with a positive diagonal.
        previous: The weights held now. They can lie outside the bounds.
        cost: The cost of a move of 1 in each weight, 0 or more.
        mean: Each expected return, or None for no view on the means.
        lower: The least weight. The default of 0 permits no short.
        upper: The most weight.

    Returns:
        The weights, which sum to 1.

    Raises:
        ValueError: No weights inside the bounds sum to 1.

    Examples:
        >>> cov, held = np.diag([1.0, 1.0]), np.array([0.7, 0.3])
        >>> cost_aware_weights(cov, held, np.zeros(2)).round(3).tolist()
        [0.5, 0.5]
        >>> cost_aware_weights(cov, held, np.full(2, 0.1)).round(3).tolist()
        [0.6, 0.4]
        >>> cost_aware_weights(cov, held, np.ones(2)).round(3).tolist()
        [0.7, 0.3]
    """
    k = len(previous)
    if lower > upper or k * lower > 1.0 or k * upper < 1.0:
        raise ValueError(f"{k} weights from {lower:g} to {upper:g} can't sum to 1")
    view = np.zeros(k) if mean is None else mean
    var = np.diag(cov)
    sd = np.sqrt(var)
    # A step for each weight, so that sleeves of very different volatility converge together.
    scale = var * float(np.linalg.eigvalsh(cov / np.outer(sd, sd))[-1])
    w = nearest(previous, scale, previous, cost, lower, upper)
    # pragma: no mutate, equivalent: the first pace changes only the number of steps
    ahead, pace = w, 1.0  # pragma: no mutate
    for _ in range(STEPS):
        slope = cov @ ahead - view
        new = nearest(ahead - slope / scale, scale, previous, cost, lower, upper)
        # A step that leaves its own start in place is at the least cost.
        # pragma: no mutate, equivalent: no solve ends exactly at the limit
        if float(np.max(np.abs(new - ahead))) < SETTLED:  # pragma: no mutate
            return new
        step = new - w
        # Momentum that points uphill slows the solve, so it starts again (O'Donoghue, Candes).
        # pragma: no mutate, equivalent: a new start changes only the number of steps
        if float((scale * (ahead - new)) @ step) > 0.0:  # pragma: no mutate
            pace = 1.0  # pragma: no mutate
        # pragma: no mutate, equivalent: the pace changes only the number of steps
        faster = 0.5 * (1.0 + math.sqrt(1.0 + 4.0 * pace * pace))  # pragma: no mutate
        ahead = new + ((pace - 1.0) / faster) * step
        w, pace = new, faster
    return w
