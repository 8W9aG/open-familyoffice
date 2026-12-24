"""Exposure-matched benchmarks, in-market figures, and the pool-candidate verdict (#837, #1535).

A strategy that holds cash part of the time trails a fully invested book, whatever its timing
(Moreira & Muir, #822). This module gives three tools for partial-exposure runs:

- **Scaled buy and hold (#837):** holds the same tickers as buy and hold, in drifted proportions,
  scaled to the strategy's mean gross exposure.
- **Block-shuffled exposure-matched null (#1535):** holds the asset on random periods. Keeps
  the exact in-market count, run lengths, and gross exposure.
- **In-market figures (#1535):** reports return and Sharpe over bills on in-market periods,
  paired with the benchmark. Also adds a pool-candidate verdict for shared pools (#1427).
"""

from __future__ import annotations

import math
import operator
import random
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import TYPE_CHECKING

import numpy as np

from open_familyoffice.costs.cash import TOLERANCE
from open_familyoffice.evaluation.benchmarks import Policy, buy_and_hold, listed
from open_familyoffice.evaluation.evaluation import Check, Estimate
from open_familyoffice.evaluation.stats.metrics import (
    capital_efficiency,
    long_run_variance,
    mean_gross,
    psr,
    sharpe,
    sharpe_ratio,
)
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.site.labels import FLAT

if TYPE_CHECKING:  # the harness imports stress, which imports this module
    from open_familyoffice.evaluation.harness import Market, Run, Settings

METRIC = "excess over exposure-matched buy and hold"
REPS = 1000  # random exposure-matched paths drawn for the null (#1535)
LAGS = 5  # maximum Newey-West lags for in-market mean standard errors
YEAR_SECONDS = 365.25 * 86_400  # seconds in a Julian year, for annualising
NULL_PCT = "exposure null percentile"
NULL_P = "exposure null p-value"
IN_PERIODS = "in-market periods"
IN_RETURN = "in-market return"
IN_BENCH_RETURN = "in-market benchmark return"
IN_EXCESS = "in-market excess over benchmark"
IN_SHARPE = "in-market sharpe"
IN_BENCH_SHARPE = "in-market benchmark sharpe"
IN_SHARPE_DIFF = "in-market sharpe diff"
IN_PSR = "in-market psr"
POOL_CHECK = "pool candidate"
POOL_NULL_ALPHA = 0.05  # maximum exposure-matched null p-value for a pool candidate (#1535)
POOL_PSR_LEVEL = 0.95  # minimum in-market PSR against 0 for a pool candidate (#1535)
SECTION = "in_market"  # key for the in-market summary in a recorded backtest JSON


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


def _mean_se(values: Sequence[float]) -> Estimate:
    """Sample mean with Newey-West standard error when 2 or more observations exist.

    Args:
        values: Non-empty sequence of numeric observations.

    Returns:
        An :class:`Estimate` with mean and optional standard error.
    """
    mean = statistics.fmean(values)
    if len(values) < 2:
        return Estimate(mean)
    lags = min(LAGS, len(values) - 1)
    se = math.sqrt(max(long_run_variance(values, lags), 0.0) / len(values))
    return Estimate(mean, se)


def _paired_sharpe_diff(ours: Sequence[float], theirs: Sequence[float]) -> Estimate | None:
    """Paired Sharpe ratio difference with Memmel (2003) asymptotic standard error.

    Args:
        ours: Strategy excess returns on in-market periods.
        theirs: Benchmark excess returns on the same in-market periods.

    Returns:
        ``Estimate(sr_ours - sr_theirs, se)``, or None when either series has no spread.
    """
    sr1, sr2 = sharpe_ratio(ours), sharpe_ratio(theirs)
    if sr1 is None or sr2 is None:
        return None
    rho = statistics.correlation(ours, theirs)
    var = (2.0 * (1.0 - rho) + 0.5 * (sr1 * sr1 + sr2 * sr2 - 2.0 * sr1 * sr2 * rho * rho)) / len(
        ours
    )
    return Estimate(sr1 - sr2, math.sqrt(max(var, 0.0)))


def in_market(
    returns: Sequence[float],
    benchmark: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float] = (),
) -> dict[str, Estimate]:
    """Return and Sharpe ratio over bills strictly on in-market periods (#1535).

    Compares the strategy with ``benchmark`` on the exact same in-market periods using
    paired differences and standard errors.

    Args:
        returns: Strategy period returns.
        benchmark: Benchmark period returns on the same times.
        exposures: Strategy gross exposure in each period.
        bills: Per-period bill returns, or empty for zero.

    Returns:
        Metrics keyed by :data:`IN_PERIODS`, :data:`IN_RETURN`, :data:`IN_BENCH_RETURN`,
        :data:`IN_EXCESS`, and (when 2+ non-flat periods exist) :data:`IN_SHARPE`,
        :data:`IN_PSR`, :data:`IN_BENCH_SHARPE`, and :data:`IN_SHARPE_DIFF`. Empty when
        no period has positive exposure.
    """
    bill_arr = _validate_series(returns, benchmark, exposures, bills)
    active = [i for i, g in enumerate(exposures) if g > 0]
    if not active:
        return {}
    # Filter to periods where the strategy held a position and form paired excess returns.
    strat_ex = [returns[i] - bill_arr[i] for i in active]
    bench_ex = [benchmark[i] - bill_arr[i] for i in active]
    diff = [returns[i] - benchmark[i] for i in active]
    out: dict[str, Estimate] = {
        IN_PERIODS: Estimate(float(len(active))),
        IN_RETURN: _mean_se(strat_ex),
        IN_BENCH_RETURN: _mean_se(bench_ex),
        IN_EXCESS: _mean_se(diff),
    }
    strat_spread = len(strat_ex) >= 2 and max(strat_ex) - min(strat_ex) > FLAT
    bench_spread = len(bench_ex) >= 2 and max(bench_ex) - min(bench_ex) > FLAT
    if strat_spread:
        out[IN_SHARPE] = sharpe(strat_ex)
        out[IN_PSR] = Estimate(psr(strat_ex))
    if bench_spread:
        out[IN_BENCH_SHARPE] = sharpe(bench_ex)
        if strat_spread and (paired := _paired_sharpe_diff(strat_ex, bench_ex)) is not None:
            out[IN_SHARPE_DIFF] = paired
    return out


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


def pool_candidate(oracle_caught: bool, metrics: Mapping[str, Estimate]) -> Check:
    """Separate pool-candidate verdict for shared-pool use (#1535, option a).

    Leaves the standalone verdict and ``verdict.MIN_EXPOSURE`` unchanged. Passes when the
    look-ahead oracle was caught and the exposure-matched null p-value is at most
    :data:`POOL_NULL_ALPHA`. Also requires positive in-market excess over bills and
    in-market PSR of at least :data:`POOL_PSR_LEVEL`.

    Args:
        oracle_caught: Whether the harness caught its planted look-ahead oracle.
        metrics: Evaluation metrics containing the in-market and null estimates.

    Returns:
        A :class:`Check` named :data:`POOL_CHECK`.
    """
    if not oracle_caught:
        return Check(POOL_CHECK, False, "planted look-ahead oracle was not caught")
    needed = (IN_PERIODS, IN_RETURN, IN_PSR, NULL_P)
    missing = [k for k in needed if k not in metrics]
    if missing:
        detail = ", ".join(missing)
        return Check(POOL_CHECK, False, f"not enough in-market data to judge (missing {detail})")
    # Judge timing against the exposure-matched null and edge over bills on in-market periods.
    n = int(metrics[IN_PERIODS].value)
    ret, in_psr, pval = metrics[IN_RETURN].value, metrics[IN_PSR].value, metrics[NULL_P].value
    passed = pval <= POOL_NULL_ALPHA and ret > 0 and in_psr >= POOL_PSR_LEVEL
    status = "qualifies for the shared pool" if passed else "does not qualify for the shared pool"
    reason = (
        f"{status} ({n:,} in-market periods, null p={pval:.3f} vs {POOL_NULL_ALPHA:.2f}, "
        f"in-market return {ret:+.3%}, in-market PSR {in_psr:.3f} vs {POOL_PSR_LEVEL:.2f})"
    )
    return Check(POOL_CHECK, passed, reason)


def report(
    run: Run,
    m: Market,
    settings: Settings,
    horizon: str | None = None,
    benchmark: Run | None = None,
    *,
    excess: bool = True,
) -> dict[str, Estimate]:
    """Exposure-matched benchmark, block-shuffled null, and in-market figures (#837, #1535).

    Args:
        run: The strategy's or the portfolio's run.
        m: Its market.
        settings: The cost model, the capital, the tax regime, and the random seed.
        horizon: Rebalance cadence for scaled buy and hold, or None for every bar.
        benchmark: Primary benchmark run for paired in-market figures and the null, or None.
        excess: Whether to add the excess over scaled buy and hold. It is after tax, so the
            simulate phase leaves it out (False), and the judge phase adds it from
            :func:`matched_run` (#3196).

    Returns:
        Scaled buy-and-hold excess, exposure-matched null percentile and p-value, and
        in-market return/Sharpe estimates. Empty when ``m`` has no tickers or ``run`` has
        no held periods.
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
    paired_returns = benchmark.returns if benchmark is not None else bh_returns
    if (
        null := exposure_null(run.returns, bh_returns, exposures, run.bills, seed=settings.seed)
    ) is not None:
        out[NULL_PCT] = Estimate(null[0])
        out[NULL_P] = Estimate(null[1])
    return out | in_market(run.returns, paired_returns, exposures, run.bills)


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
