"""Exposure-matched benchmarks for runs that hold cash part of the time (#837, #1535).

A strategy that holds cash part of the time trails a fully invested book, whatever its timing
(Moreira & Muir, #822). This module gives two tools for partial-exposure runs:

- **Scaled buy and hold (#837):** holds the same tickers as buy and hold, in drifted proportions,
  scaled to the strategy's mean gross exposure.
- **Block-shuffled exposure-matched null (#1535):** holds the asset on random periods. Keeps
  the exact in-market count, run lengths, and gross exposure.

The in-market figures and the pool-candidate verdict are judging, in :mod:`in_market` (#4221).
"""

from __future__ import annotations

import math
import operator
import random
import statistics
from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING

import numpy as np

from open_familyoffice.costs.cash import TOLERANCE
from open_familyoffice.evaluation.benchmarks import Policy, buy_and_hold, listed
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.metrics import (
    capital_efficiency,
    mean_gross,
)
from open_familyoffice.schedule import DAILY, HOURLY

if TYPE_CHECKING:  # the harness imports stress, which imports this module
    from open_familyoffice.evaluation.harness import Market, Run, Settings

METRIC = "excess over exposure-matched buy and hold"
REPS = 1000  # random exposure-matched paths drawn for the null (#1535)
YEAR_SECONDS = 365.25 * 86_400  # seconds in a Julian year, for annualising
NULL_PCT = "exposure null percentile"
NULL_P = "exposure null p-value"


def exposure_matched(tickers: Sequence[str], exposure: float,
                     m: Market | None = None) -> Policy:  # fmt: skip
    """Buy-and-hold proportions scaled to ``exposure``, with the rest at the bill rate (#837).

    Starts with equal shares of every listed ticker summing to ``exposure``, matching
    :func:`benchmarks.buy_and_hold`. On each later act, it scales the drifted weights to sum
    to ``exposure``. Relative weights between tickers drift as in buy and hold, while total
    gross exposure stays at ``exposure``. Returns ``{}`` when ``exposure`` is 0.

    Args:
        tickers: The universe.
        exposure: Target gross exposure, finite and not below 0.
        m: The market, to share the start among the tickers listed then, or None.

    Returns:
        The policy.

    Raises:
        ValueError: ``exposure`` is negative or not finite.
    """
    if not math.isfinite(exposure) or exposure < 0:
        raise ValueError(f"exposure must be a finite number not below 0: {exposure}")

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The buy-and-hold proportions scaled to ``exposure`` at ``now``.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            Target weights summing to ``exposure``, or empty when ``exposure`` is 0.
        """
        if exposure == 0:
            return {}
        total = sum(drifted.values())
        if total <= 0:  # first act or empty book: share exposure equally among listed tickers
            held = listed(tickers, m, now)
            return dict.fromkeys(held, exposure / len(held))
        if abs(total - exposure) <= TOLERANCE:  # skip tiny float-drift fills
            return drifted
        scale = exposure / total  # keep buy-and-hold relative proportions at target exposure
        return {t: w * scale for t, w in drifted.items()}

    return policy


def _active_blocks(exposures: Sequence[float]) -> list[np.ndarray]:
    """Split ``exposures`` into contiguous positive-exposure runs (#1535).

    Args:
        exposures: Per-period gross exposures.

    Returns:
        List of 1-D numpy arrays, one per maximal contiguous active block.
    """
    blocks: list[np.ndarray] = []
    start: int | None = None
    for i, g in enumerate(exposures):
        if g > 0 and start is None:
            start = i
        elif g <= 0 and start is not None:
            blocks.append(np.asarray(exposures[start:i], dtype=float))
            start = None
    if start is not None:
        blocks.append(np.asarray(exposures[start:], dtype=float))
    return blocks


def _validate_series(
    returns: Sequence[float],
    benchmark: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float],
) -> tuple[float, ...]:
    """Validate matching lengths across series and return per-period bill returns.

    Args:
        returns: Strategy period returns.
        benchmark: Benchmark period returns.
        exposures: Per-period gross exposures.
        bills: Per-period bill returns, or empty for zero.

    Returns:
        Bill returns matching ``returns``, defaulting to zeros when ``bills`` is empty.

    Raises:
        ValueError: Any non-empty series has a different length from ``returns``.
    """
    n = len(returns)
    if len(benchmark) != n or len(exposures) != n:
        raise ValueError(
            f"series lengths differ: returns={n}, benchmark={len(benchmark)}, "
            f"exposures={len(exposures)}"
        )
    if bills and len(bills) != n:
        raise ValueError(f"bills length {len(bills)} differs from returns length {n}")
    return tuple(bills) if bills else (0.0,) * n


def _null_stats(obs: float, nulls: Sequence[float]) -> tuple[float, float]:
    """Empirical percentile and exact one-sided permutation p-value of ``obs`` in ``nulls``.

    Uses :data:`TOLERANCE` so float rounding ties count as ties rather than strict wins.

    Args:
        obs: Observed strategy statistic.
        nulls: Non-empty sequence of null draw statistics.

    Returns:
        ``(percentile, p_value)``, with half credit on ties for the percentile.
    """
    reps = len(nulls)
    less = sum(v < obs - TOLERANCE for v in nulls)
    ties = sum(abs(v - obs) <= TOLERANCE for v in nulls)
    ge = reps - less
    return (less + 0.5 * ties) / reps, (1 + ge) / (reps + 1)


def exposure_null(
    returns: Sequence[float],
    benchmark: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float] = (),
    *,
    reps: int = REPS,
    seed: int = 0,
) -> tuple[float, float] | None:
    """Block-shuffled exposure-matched null for asset strategies (#1535).

    Holds ``benchmark`` on random calendar periods. Keeps the exact in-market count, every
    active run length, and each active period's gross exposure. Idle periods earn the bill
    rate. Uses only the exposure pattern and calendar length.

    Args:
        returns: Strategy period returns.
        benchmark: Asset or benchmark period returns on the same times.
        exposures: Strategy gross exposure in each period.
        bills: Per-period bill returns, or empty for zero.
        reps: Number of random paths to draw, at least 1.
        seed: Random seed for reproducibility.

    Returns:
        ``(percentile, p_value)`` of the strategy's mean excess return over bills in the null
        distribution, or None when the strategy never enters the market.

    Raises:
        ValueError: ``reps`` is under 1 or series lengths differ.
    """
    if reps < 1:
        raise ValueError(f"reps must be at least 1: {reps}")
    bill_arr = _validate_series(returns, benchmark, exposures, bills)
    blocks = _active_blocks(exposures)
    if not blocks:
        return None
    n = len(returns)
    # Lengths are validated above, so strict is equivalent.
    rpairs = zip(returns, bill_arr, strict=True)  # pragma: no mutate
    bpairs = zip(benchmark, bill_arr, strict=True)  # pragma: no mutate
    obs = math.fsum(r - b for r, b in rpairs) / n
    bx = np.asarray([m - b for m, b in bpairs], dtype=float)
    n_idle = n - sum(len(blk) for blk in blocks)
    rng = random.Random(seed)
    nulls: list[float] = []
    if n_idle == 0:
        # Always in the market: test timing of exposure sizing by circular shifts.
        exp_arr = np.asarray(exposures, dtype=float)
        for _ in range(reps):
            shift = rng.randrange(n)
            nulls.append(float(np.dot(exp_arr, np.roll(bx, shift))) / n)
        return _null_stats(obs, nulls)
    # Stars-and-bars placement keeps non-adjacent active blocks and exact run lengths.
    a = len(blocks)
    free = n_idle - (a - 1)
    order = list(blocks)
    for _ in range(reps):
        rng.shuffle(order)
        cuts = sorted(rng.sample(range(free + a), a)) if free > 0 else list(range(a))
        total = 0.0
        used = 0
        for cut, blk in zip(cuts, order, strict=True):  # pragma: no mutate, equivalent: same len
            pos = cut + used
            size = len(blk)
            total += float(np.dot(blk, bx[pos : pos + size]))
            used += size
        nulls.append(total / n)
    return _null_stats(obs, nulls)


def capital_efficiency_metric(
    returns: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float],
    times: Sequence[str],
) -> dict[str, Estimate]:
    """Annualised excess return over bills per unit of mean gross exposure (#1057, #1535).

    Args:
        returns: Period returns.
        exposures: Per-period gross exposure.
        bills: Per-period bill returns, or empty for zero.
        times: ISO 8601 end timestamps of each period.

    Returns:
        ``{"capital efficiency": Estimate(...)}`` when exposure and span are positive,
        else empty.
    """
    if not exposures or len(times) < 2:
        return {}
    mean_exp = statistics.fmean(exposures)
    span = (datetime.fromisoformat(times[-1]) - datetime.fromisoformat(times[0])).total_seconds()
    if mean_exp <= 0 or span <= 0:
        return {}
    excess = list(map(operator.sub, returns, bills)) if bills else returns
    return {
        "capital efficiency": Estimate(
            capital_efficiency(excess, exposures) * len(returns) * YEAR_SECONDS / span
        )
    }


def report(
    run: Run,
    m: Market,
    settings: Settings,
    horizon: str | None = None,
    benchmark: Run | None = None,
    *,
    excess: bool = True,
) -> dict[str, Estimate]:
    """Exposure-matched benchmark and block-shuffled null (#837, #1535).

    Args:
        run: The strategy's or the portfolio's run.
        m: Its market.
        settings: The cost model, the capital, the tax regime, and the random seed.
        horizon: Rebalance cadence for scaled buy and hold, or None for every bar.
        benchmark: Primary benchmark run for the null, or None.
        excess: Whether to add the excess over scaled buy and hold. It is after tax, so the
            simulate phase leaves it out (False), and the judge phase adds it from
            :func:`matched_run` (#3196).

    Returns:
        Scaled buy-and-hold excess, and the exposure-matched null's percentile and p-value.
        Empty when ``m`` has no tickers or ``run`` has no held periods.
    """
    from open_familyoffice.evaluation.harness import _excess, simulate  # a cycle

    tickers = sorted(m.closes)
    if not tickers or not run.held:
        return {}
    out: dict[str, Estimate] = {}
    if excess:  # after tax: the judge phase adds it from matched_run instead (#3196)
        out[METRIC] = Estimate(_excess(run, _matched(tickers, run, m, settings, horizon), settings))
    exposures = [sum(abs(w) for w in h.values()) for h in run.held]
    risky_bench = benchmark is not None and any(h for h in benchmark.held)
    bh_returns = (
        benchmark.returns
        if risky_bench and benchmark is not None
        else simulate(m, buy_and_hold(tickers, m), settings.venue, settings.capital).returns
    )
    if (
        null := exposure_null(run.returns, bh_returns, exposures, run.bills, seed=settings.seed)
    ) is not None:
        out[NULL_PCT] = Estimate(null[0])
        out[NULL_P] = Estimate(null[1])
    return out


def matched_run(run: Run, m: Market, settings: Settings, horizon: str | None = None) -> Run | None:
    """Buy and hold scaled to the run's mean gross exposure, with no tax yet (#837, #3196).

    Args:
        run: The strategy's or the portfolio's run.
        m: Its market.
        settings: The cost model and the capital.
        horizon: Rebalance cadence, or None for every bar. An hourly run rebalances daily.

    Returns:
        The benchmark's run, or None when ``m`` has no tickers or ``run`` held nothing.
    """
    tickers = sorted(m.closes)
    if not tickers or not run.held:
        return None
    return _matched(tickers, run, m, settings, horizon)


def _matched(tickers: list[str], run: Run, m: Market, settings: Settings,
             horizon: str | None) -> Run:  # fmt: skip
    """Simulate buy and hold of ``tickers`` at ``run``'s mean gross exposure.

    Args:
        tickers: The market's tickers, sorted, at least one.
        run: The run, which held something.
        m: Its market.
        settings: The cost model and the capital.
        horizon: Rebalance cadence, or None for every bar. An hourly run rebalances daily.

    Returns:
        The benchmark's run.
    """
    from open_familyoffice.evaluation.harness import simulate  # a cycle

    every = DAILY if horizon == HOURLY else horizon
    policy = exposure_matched(tickers, mean_gross(run.held), m)
    return simulate(m, policy, settings.venue, settings.capital, every)
