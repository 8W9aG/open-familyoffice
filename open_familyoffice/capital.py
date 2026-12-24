"""Capital use against the pool: gross exposure, its peak, and the overlap (#595).

This is part S5 of the pool score (``docs/soundness.md`` §6, #591). The harness records no
margin, so a run's capital use is its gross exposure (:func:`gross`). That is each
period's sum of the absolute weights it held, as a share of capital. A pool's use is its strategies'
weighted sum (:func:`pool_use`), before any trades net out.

- **The overlap** (:func:`overlap`) asks whether a strategy needs capital when the others
  do. It is the rise in the pool's peak use when the strategy joins, over the strategy's
  own weighted peak. It is 0 when the strategy uses capital only while the others don't.
  It is 1 when the two peak together.
- **The return on capital** (:func:`return_on_capital`) is the mean return over the mean
  gross exposure, ``metrics.capital_efficiency``.

The weights are an argument, so that the score (#596) can pass the pool's own.

A shared pool (#1427) also reports each strategy's mean capital used. It also reports the
share of periods in which the pool scaled the requests down (:func:`pool_report`).
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Mapping, Sequence
from functools import partial
from typing import TYPE_CHECKING, Any

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.metrics import (
    bootstrap_se,
    bootstrap_starts,
    capital_efficiency,
)
from open_familyoffice.portfolio_weights import scaled_down
from open_familyoffice.weightings import SHARED_POOL

if TYPE_CHECKING:  # the harness imports the portfolio module, which imports this one
    from open_familyoffice.evaluation.harness import Run

BLOCK = 5  # the bootstrap's block length at most, as the verdict's case uses
CAPITAL_USED = "capital used "  # then a strategy's id: its mean capital in a shared pool
SCALED_DOWN = "pool scaled down"  # the share of periods in which a shared pool scaled down


def gross(run: Run) -> list[float]:
    """Each period's gross exposure: the sum of the absolute weights held over it.

    Args:
        run: The run.

    Returns:
        One share of capital per period. A short counts by its size.
    """
    return [sum(abs(w) for w in held.values()) for held in run.held]


def pool_use(uses: Mapping[str, Sequence[float]], weights: Mapping[str, float]) -> list[float]:
    """The pool's capital use: each period's weighted sum of its strategies' uses.

    Args:
        uses: Each strategy's gross exposure, on the same times, by its id.
        weights: Each strategy's weight in the pool, by its id.

    Returns:
        One share of capital per period.

    Raises:
        ValueError: The uses differ in length, or a strategy has no weight.
    """
    if len({len(u) for u in uses.values()}) > 1:
        raise ValueError("the strategies' uses are on different times")
    missing = sorted(set(uses) - set(weights))
    if missing:
        raise ValueError(f"no weight for {', '.join(missing)}")
    n = len(next(iter(uses.values()), ()))
    return [sum(weights[s] * u[t] for s, u in uses.items()) for t in range(n)]


def overlap(strategy: Sequence[float], others: Sequence[float], weight: float) -> float:
    """How far a strategy's capital use peaks with the rest of the pool's.

    It is (peak(others + w·g) − peak(others)) / (w·peak(g)). Both pools take the others at
    the same weights, those of the pool with the strategy. Each use is at least 0, so the
    rise in the peak is between 0 and the strategy's own weighted peak.

    Args:
        strategy: The strategy's gross exposure, g.
        others: The rest of the pool's use, on the same times (:func:`pool_use`).
        weight: The strategy's weight in the pool, w, above 0.

    Returns:
        The overlap, from 0 to 1.

    Raises:
        ValueError: The two differ in length, the weight is not above 0, or the strategy
            never holds a position.
    """
    if len(strategy) != len(others) or not strategy:
        raise ValueError(f"{len(strategy)} periods of the strategy against {len(others)}")
    if weight <= 0:
        raise ValueError(f"the weight is {weight}, not above 0")
    own = weight * max(strategy)
    if own <= 0:
        raise ValueError("the strategy never holds a position, so it has no overlap")
    # The lengths are checked above, so ``strict`` can't fail here.
    joined = max(o + weight * g for o, g in zip(others, strategy, strict=True))  # pragma: no mutate
    return (joined - max(others)) / own


def return_on_capital(returns: Sequence[float], use: Sequence[float]) -> float:
    """The mean return per unit of gross exposure, both as shares of capital.

    Args:
        returns: The run's returns.
        use: Its gross exposure, on the same periods.

    Returns:
        The return on capital, per period. ``metrics.capital_efficiency`` raises ValueError
        when the two differ in length or the strategy never holds a position.
    """
    return capital_efficiency(returns, use)


def _peak(total: Sequence[float], idx: list[int]) -> float:
    """The pool's peak use over some drawn periods.

    Args:
        total: The pool's use.
        idx: The drawn periods.

    Returns:
        The peak.
    """
    return max(total[i] for i in idx)


def _drawn_overlap(g: Sequence[float], rest: Sequence[float], w: float, idx: list[int]) -> float:
    """A strategy's overlap over some drawn periods, or 0 when it holds nothing in them.

    Args:
        g: The strategy's use.
        rest: The others' use.
        w: The strategy's weight.
        idx: The drawn periods.

    Returns:
        The overlap.
    """
    drawn = [g[i] for i in idx]
    return overlap(drawn, [rest[i] for i in idx], w) if max(drawn) > 0 else 0.0


def _drawn_return(g: Sequence[float], r: Sequence[float], idx: list[int]) -> float:
    """A strategy's return on capital over some drawn periods, or 0 when it holds nothing.

    Args:
        g: The strategy's use.
        r: Its returns.
        idx: The drawn periods.

    Returns:
        The return on capital.
    """
    drawn = [g[i] for i in idx]
    return return_on_capital([r[i] for i in idx], drawn) if sum(drawn) > 0 else 0.0


def report(alone: Mapping[str, Run], weights: Mapping[str, float],
           reps: int = 1000, seed: int = 0) -> dict[str, Estimate]:  # fmt: skip
    """A pool's capital use, and each strategy's overlap and return on capital.

    The errors come from a circular block bootstrap of the periods. Each draw takes the
    same periods for every strategy, so the overlap keeps the timing within each block.

    Args:
        alone: Each strategy's run alone, on the pool's times, by its id.
        weights: Each strategy's weight, by its id.
        reps: The bootstrap's draws.
        seed: The bootstrap's seed.

    Returns:
        "capital peak", then "capital overlap <id>" and "return on capital <id>" for each
        strategy that holds a position. The errors need 2 periods or more. A draw in which
        a strategy holds nothing counts as 0 for both of its metrics.
    """
    uses = {s: gross(run) for s, run in alone.items()}
    total = pool_use(uses, weights)
    n = len(total)
    # An error needs 2 periods or more, so the floor of 1 only keeps n = 1 from failing.
    block = max(1, min(BLOCK, n))  # pragma: no mutate, equivalent
    # Every statistic takes the same draws, so they are drawn once (#1748).
    starts = bootstrap_starts(n, block, reps, seed) if n >= 2 else None

    def error(statistic: Callable[[list[int]], float]) -> float:
        """A statistic's bootstrap error, or 0 with fewer than 2 periods.

        Args:
            statistic: The statistic of the drawn periods.

        Returns:
            The error.
        """
        return bootstrap_se(statistic, n, block, reps, seed, starts) if n >= 2 else 0.0

    out = {"capital peak": Estimate(max(total, default=0.0), error(partial(_peak, total)))}
    for s, run in sorted(alone.items()):
        g, w = uses[s], weights[s]
        if w <= 0 or max(g, default=0.0) <= 0:
            continue
        # pool_use checked the lengths, so ``strict`` can't fail here.
        rest = [t - w * u for t, u in zip(total, g, strict=True)]  # pragma: no mutate
        out[f"capital overlap {s}"] = Estimate(
            overlap(g, rest, w), error(partial(_drawn_overlap, g, rest, w))
        )
        out[f"return on capital {s}"] = Estimate(
            return_on_capital(run.returns, g), error(partial(_drawn_return, g, run.returns))
        )
    return out  # fmt: skip


def pool_report(path: Mapping[str, Sequence[float]], demands: Mapping[str, Sequence[float]],
                cap: float | None) -> dict[str, Estimate]:  # fmt: skip
    """A shared pool's capital use: each strategy's mean capital, and how often it scaled down.

    Args:
        path: Each strategy's weight in each period, by its id (``portfolios.in_force``).
        demands: Each strategy's demand in each period, on the same periods, by its id.
        cap: The most capital that one strategy can take, or None for no cap.

    Returns:
        "capital used <id>" for each strategy: the mean of its weight times its demand, as
        a share of capital. And "pool scaled down": the share of periods in which the
        requests asked for more than the pool holds. Both are 0 with no periods.

    Examples:
        >>> r = pool_report({"a": [1.0, 0.5], "b": [0.0, 0.5]}, {"a": [0.5, 1.0], "b": [0.0, 1.0]},
        ...                 None)
        >>> r["capital used a"].value, r["capital used b"].value, r["pool scaled down"].value
        (0.5, 0.25, 0.5)
    """
    n = len(next(iter(path.values()), ()))
    out = {f"{CAPITAL_USED}{sid}": Estimate(statistics.fmean(
        [w * d for w, d in zip(ws, demands[sid], strict=True)]) if n else 0.0)
        for sid, ws in sorted(path.items())}  # fmt: skip
    scaled = [scaled_down({sid: ds[k] for sid, ds in demands.items()}, cap) for k in range(n)]
    out[SCALED_DOWN] = Estimate(statistics.fmean(scaled) if n else 0.0)
    return out


def used_by(unit: Any, metrics: Mapping[str, float]) -> dict[str, float] | None:
    """A shared pool's capital used by each strategy, from its recorded metrics (#1427).

    Args:
        unit: A strategy or a portfolio.
        metrics: Its recorded backtest's metrics, by name.

    Returns:
        Each held strategy's mean capital used, by its id, for a portfolio that weighs by the
        shared pool, or None for any other unit. A strategy with no number is left out.
    """
    if getattr(unit, "weighting", None) != SHARED_POOL:
        return None
    names = {h.strategy: f"{CAPITAL_USED}{h.strategy}" for h in unit.holdings}
    return {sid: metrics[name] for sid, name in names.items() if name in metrics}
