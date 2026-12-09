"""The pure measures of the paper on the strategy ``crypto-dollar-rising-half`` (#2344).

``scripts/dollar_rising_half_study.py`` runs the harness and gives these functions the rule's
targets and the runs' daily returns. Each function reads plain lists and mappings, so the
tests can check it on small series.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import Any

Weights = dict[str, float]
Policy = Callable[[datetime, dict[str, float]], dict[str, float]]


def plan_of(targets: Mapping[str, Mapping[str, float]]) -> list[dict[str, Any]]:
    """Split each of the rule's targets into its full-size book and its size.

    The rule holds its coins in equal shares, at a size of 1 or of a half. So the size is the
    sum of the weights, and the full-size book is the weights over that sum.

    Args:
        targets: The rule's weights at each decision, keyed by the decision's ISO time.

    Returns:
        One ``{"at", "full", "size"}`` row for each decision, in time order.

    Raises:
        ValueError: A decision holds nothing, so it has no full-size book.
    """
    out = []
    for at in sorted(targets):
        weights = targets[at]
        size = math.fsum(weights.values())
        if size <= 0:
            raise ValueError(f"the decision at {at} holds nothing")
        out.append({"at": at, "full": {k: v / size for k, v in weights.items()}, "size": size})
    return out


def sized(plan: Sequence[Mapping[str, Any]], sizes: Sequence[float]) -> dict[str, Weights]:
    """The full-size book of each decision at another size.

    Args:
        plan: The decisions (:func:`plan_of`).
        sizes: One size for each decision, in the same order.

    Returns:
        The weights at each decision, keyed by its ISO time.
    """
    return {row["at"]: {k: v * s for k, v in row["full"].items()}
            for row, s in zip(plan, sizes, strict=True)}  # fmt: skip


def gate_sizes(rose: Sequence[bool], low: float, high: float = 1.0) -> list[float]:
    """The size of each decision under a dollar gate.

    Args:
        rose: For each decision, whether the dollar rose over the window.
        low: The size after the dollar rose.
        high: The size after it did not rise.

    Returns:
        The sizes.
    """
    return [low if r else high for r in rose]


def fixed(weights: Mapping[str, Weights]) -> Policy:
    """A policy that sets the given weights at their times and holds the drift between them.

    Args:
        weights: The weights at each decision, keyed by its ISO time.

    Returns:
        The policy. At a time with no weights, it returns the drifted weights, so it holds.
    """

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The weights set for ``now``, or the drifted weights.

        Args:
            now: The time.
            drifted: The weights drifted to it.

        Returns:
            The target weights.
        """
        return dict(weights.get(now.isoformat(), drifted))

    return policy


def segments(times: Sequence[str], starts: Sequence[str]) -> list[tuple[int, int]]:
    """The daily returns that each decision governs, as index ranges.

    A run's return ``i`` covers the period from the market's time ``i`` to its time ``i + 1``.
    So a decision at the market's time ``j`` governs the returns from ``j`` to the next
    decision's index.

    Args:
        times: The market's ISO times, one more than the run's returns.
        starts: The decisions' ISO times, in order. Each one is in ``times``.

    Returns:
        (start, stop) for each decision. The last one stops at the run's last return.
    """
    index = {t: i for i, t in enumerate(times)}
    first = [index[s] for s in starts]
    return list(zip(first, [*first[1:], len(times) - 1], strict=True))


def compound(returns: Sequence[float]) -> float:
    """The compound return of the daily returns.

    Args:
        returns: The daily returns.

    Returns:
        The product of (1 + r), less 1.
    """
    return math.prod(1.0 + r for r in returns) - 1.0


def period_returns(returns: Sequence[float], spans: Sequence[tuple[int, int]]) -> list[float]:
    """The compound return of each span of daily returns.

    Args:
        returns: The daily returns.
        spans: (start, stop) index ranges (:func:`segments`).

    Returns:
        One compound return for each span.
    """
    return [compound(returns[a:b]) for a, b in spans]


def split(values: Sequence[float], rose: Sequence[bool]) -> dict[str, float]:
    """The mean of the values after a rise and after no rise, and Welch's t on the gap.

    Args:
        values: One value for each quarter.
        rose: For each quarter, whether the dollar rose before it.

    Returns:
        The counts, means and medians of each group, the gap of the means (no rise less
        rise), and Welch's t. The t
        is 0 when either group has fewer than two values.
    """
    up = [v for v, r in zip(values, rose, strict=True) if r]
    down = [v for v, r in zip(values, rose, strict=True) if not r]
    gap = statistics.fmean(down) - statistics.fmean(up)
    t = 0.0
    if len(up) > 1 and len(down) > 1:
        se = math.sqrt(statistics.variance(up) / len(up) + statistics.variance(down) / len(down))
        t = gap / se if se > 0 else 0.0
    return {"n_rose": len(up), "n_fell": len(down), "mean_rose": statistics.fmean(up),
            "mean_fell": statistics.fmean(down), "median_rose": statistics.median(up),
            "median_fell": statistics.median(down), "gap": gap, "welch_t": t}  # fmt: skip


def shuffles(rose: Sequence[bool], draws: int, seed: int) -> list[list[bool]]:
    """Random orders of the gate's states, each with the same count of rises.

    Args:
        rose: The gate's states.
        draws: How many orders to draw.
        seed: The seed of the draws.

    Returns:
        The orders.
    """
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        order = list(rose)
        rng.shuffle(order)
        out.append(order)
    return out


def permutation_p(values: Sequence[float], rose: Sequence[bool], orders: Sequence[Sequence[bool]]
                  ) -> float:  # fmt: skip
    """The share of random orders whose gap is at least the observed gap: a one-sided p-value.

    Args:
        values: One value for each quarter.
        rose: The gate's states.
        orders: Random orders of the states (:func:`shuffles`).

    Returns:
        The share, with the observed order counted once among the draws.
    """
    observed = split(values, rose)["gap"]
    hits = sum(split(values, o)["gap"] >= observed for o in orders)
    return (hits + 1) / (len(orders) + 1)


def rank_share(observed: float, draws: Sequence[float]) -> dict[str, float]:
    """Where an observed value sits among draws.

    Args:
        observed: The value.
        draws: The draws.

    Returns:
        The share of draws at or above the value, and the draws' 5%, 50% and 95% points.
    """
    ranked = sorted(draws)

    def point(q: float) -> float:
        """The draws' ``q`` point, by the nearest rank below.

        Args:
            q: The share, from 0 to 1.

        Returns:
            The value.
        """
        return ranked[min(len(ranked) - 1, int(q * len(ranked)))]

    return {"share_at_or_above": sum(d >= observed for d in draws) / len(draws),
            "p05": point(0.05), "p50": point(0.5), "p95": point(0.95)}  # fmt: skip


def rolled(rose: Sequence[bool]) -> list[list[bool]]:
    """Each circular shift of the gate's states by 1 to n − 1 quarters.

    A shift keeps the runs of rises and falls, which a random order breaks. So it tests the
    gate against gates with the same persistence.

    Args:
        rose: The gate's states.

    Returns:
        The n − 1 shifted orders.
    """
    n = len(rose)
    return [[rose[(i - k) % n] for i in range(n)] for k in range(1, n)]


def jackknife(values: Sequence[float], rose: Sequence[bool], labels: Sequence[str]
              ) -> dict[str, Any]:  # fmt: skip
    """The gap between the gate's two states with each quarter left out in turn.

    Args:
        values: One value for each quarter.
        rose: The gate's states.
        labels: Each quarter's name.

    Returns:
        The smallest and largest gap, each with the quarter whose removal gave it.
    """
    gaps = []
    for i in range(len(values)):
        keep = [j for j in range(len(values)) if j != i]
        gaps.append((split([values[j] for j in keep], [rose[j] for j in keep])["gap"], labels[i]))
    low, high = min(gaps), max(gaps)
    return {"low": low[0], "low_without": low[1], "high": high[0], "high_without": high[1]}
