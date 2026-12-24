"""Correlation with the pool in a crash: part S4 of the pool score (#594).

The pool score (``docs/soundness.md`` §6, S2) uses the covariance over all periods. So a
strategy that is uncorrelated on average can score well, and still fall with the pool when
the pool falls. This module measures that, on return series already on the same times:

- :func:`pool`: the pool's return, with the inverse-volatility weights of S2.
- :func:`crash_correlation`: the correlation on the pool's worst periods.
- :func:`report`: the correlation over all periods, in a crash and in each market
  condition. It also gives the change in the pool's CVaR when the strategy joins. Each has
  an error from a paired stationary bootstrap (S6).

The metrics are reported beside the score, and break its ties. They change no verdict.
"""

from __future__ import annotations

import contextlib
import functools
import random
import statistics
from collections.abc import Callable, Mapping, Sequence

from open_familyoffice.evaluation import conditions
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.bootstrap import stationary
from open_familyoffice.evaluation.stats.metrics import cvar, exceedances

SHARE = 0.05  # the pool's worst share of periods: a crash, as for M10's CVaR at 5%
MIN_PERIODS = 3  # the fewest periods that a correlation here is computed on
Q = 0.1  # the bootstrap's chance of a new block: a mean block of 10 periods

Labels = Sequence[int | None]


def weights(series: Sequence[Sequence[float]]) -> list[float]:
    """The inverse-volatility weights of S2: each series' 1/σ, scaled to sum to 1.

    Args:
        series: Each member's returns, at least 2 each.

    Returns:
        One weight for each series, in its order.

    Raises:
        ValueError: A series has no spread.
    """
    spreads = [statistics.stdev(s) for s in series]
    if not all(spreads):
        raise ValueError("a series has no spread, so it has no inverse-volatility weight")
    inverse = [1 / s for s in spreads]
    total = sum(inverse)
    return [v / total for v in inverse]


def pool(series: Sequence[Sequence[float]]) -> list[float]:
    """The pool's return in each period: its members' returns at :func:`weights`.

    A series with no spread has no weight, so :func:`weights` refuses it.

    Args:
        series: Each member's returns, on the same periods.

    Returns:
        The weighted sum in each period.
    """
    ws = weights(series)
    # pragma: no mutate, equivalent: report checks the lengths, and ws has one per series
    rows = zip(*series, strict=True)  # pragma: no mutate
    return [sum(w * r for w, r in zip(ws, row, strict=True)) for row in rows]  # pragma: no mutate


def crash_correlation(strategy: Sequence[float], pool_returns: Sequence[float],
                      share: float = SHARE) -> float:  # fmt: skip
    """The correlation of the strategy with the pool on the pool's worst periods.

    Args:
        strategy: The strategy's returns.
        pool_returns: The pool's returns, on the same periods.
        share: The pool's worst share of periods, in (0, 1).

    Returns:
        The correlation on the worst ⌈share·n⌉ periods of the pool.

    Raises:
        ValueError: Fewer than :data:`MIN_PERIODS` periods are in the crash, or a series
            has no spread on them.
    """
    count = exceedances(len(pool_returns), share)
    if count < MIN_PERIODS:
        raise ValueError(f"{count} periods in the crash: need at least {MIN_PERIODS}")
    worst = sorted(range(len(pool_returns)), key=pool_returns.__getitem__)[:count]
    return statistics.correlation([strategy[i] for i in worst], [pool_returns[i] for i in worst])


def _in_condition(strategy: Sequence[float], pool_returns: Sequence[float], labels: Labels,
                  j: int) -> float:  # fmt: skip
    """The correlation of the strategy with the pool in condition ``j``.

    Args:
        strategy: The strategy's returns.
        pool_returns: The pool's returns.
        labels: Each period's condition, or None.
        j: The condition.

    Returns:
        The correlation on the periods in condition ``j``.

    Raises:
        ValueError: Fewer than :data:`MIN_PERIODS` periods are in it.
    """
    found = [i for i, label in enumerate(labels) if label == j]
    if len(found) < MIN_PERIODS:
        raise ValueError(f"{len(found)} periods in condition {j}: need {MIN_PERIODS}")
    return statistics.correlation([strategy[i] for i in found], [pool_returns[i] for i in found])


def _parts(strategy: Sequence[float], members: Sequence[Sequence[float]],
           labelled: Mapping[str, Labels]) -> dict[str, float]:  # fmt: skip
    """Each metric of :func:`report` on one sample, leaving out those with no value.

    A series with no spread gives the pool no weights, and :func:`weights` refuses it.

    Args:
        strategy: The strategy's returns.
        members: Each pool member's returns.
        labelled: Each model's condition labels, by its name.

    Returns:
        The metrics by name.
    """
    base = pool(members)
    joined = pool([*members, strategy])
    found: dict[str, Callable[[], float]] = {
        "pool correlation": lambda: statistics.correlation(strategy, base),
        "pool crash correlation": lambda: crash_correlation(strategy, base),
        "pool CVaR change": lambda: cvar(joined, SHARE) - cvar(base, SHARE),
    }
    for name, labels in labelled.items():
        for j in range(conditions.STATES):
            key = f"pool correlation, {name} condition {j + 1} of {conditions.STATES}"
            found[key] = functools.partial(_in_condition, strategy, base, labels, j)
    out = {}
    for key, compute in found.items():
        with contextlib.suppress(ValueError):  # too few periods, or no spread on them
            out[key] = compute()
    return out


def report(strategy: Sequence[float], members: Sequence[Sequence[float]],
           labelled: Mapping[str, Labels] | None = None, *, reps: int = 1000, q: float = Q,
           seed: int = 0) -> dict[str, Estimate]:  # fmt: skip
    """The strategy against the pool: S4's metrics, with bootstrap errors.

    - ``pool correlation``: over all periods.
    - ``pool crash correlation``: on the worst 5% of periods of the pool without the
      strategy.
    - ``pool correlation, <model> condition j of k``: in each market condition, from
      ``stress.condition_labels``.
    - ``pool CVaR change``: the CVaR at 5% (M10) of the pool with the strategy at its
      inverse-volatility weight, minus the pool's without it. A loss is negative, so a
      negative change means that the strategy makes the pool's worst periods worse.

    Each draw of the stationary bootstrap takes the same periods for the strategy, every
    member and the labels. It recomputes the weights and each metric. A draw where a metric
    has no value, such as a series with no spread, is left out of that metric's error.

    Args:
        strategy: The strategy's returns.
        members: Each pool member's returns, on the strategy's periods.
        labelled: Each model's condition label for each period, by the model's name.
        reps: The number of bootstrap draws. With fewer than 2 values, a metric has no
            error.
        q: The bootstrap's chance of a new block, in (0, 1].
        seed: The random seed.

    Returns:
        Each metric that has a value on the whole sample, with its bootstrap error.

    Raises:
        ValueError: The pool has no members, the series' lengths differ, or a series has
            no spread.
    """
    if not members:
        raise ValueError("the pool has no members")
    labelled = labelled or {}
    n = len(strategy)
    if any(len(s) != n for s in [*members, *labelled.values()]):
        raise ValueError(f"every series must have the strategy's {n} periods")
    point = _parts(strategy, members, labelled)
    draws: dict[str, list[float]] = {key: [] for key in point}
    rng = random.Random(seed)
    for _ in range(reps):
        idx = stationary(n, q, rng)
        with contextlib.suppress(ValueError):  # a series with no spread in this draw
            sample = _parts([strategy[i] for i in idx], [[s[i] for i in idx] for s in members],
                            {k: [v[i] for i in idx] for k, v in labelled.items()})  # fmt: skip
            for key, value in sample.items():
                draws.get(key, []).append(value)
    return {key: Estimate(value, statistics.stdev(draws[key]) if len(draws[key]) > 1 else None)
            for key, value in point.items()}  # fmt: skip
