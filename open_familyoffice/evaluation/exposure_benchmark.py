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
import statistics
from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.costs.cash import TOLERANCE
from open_familyoffice.evaluation.benchmarks import Policy, buy_and_hold, listed
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.exposure_null import (
    REPS as REPS,
)
from open_familyoffice.evaluation.exposure_null import (
    _is_constant,
    ticker_excess,
)
from open_familyoffice.evaluation.exposure_null import (
    _null_stats as _null_stats,
)
from open_familyoffice.evaluation.exposure_null import (
    exposure_null as exposure_null,
)
from open_familyoffice.evaluation.stats.metrics import (
    capital_efficiency,
    mean_gross,
)
from open_familyoffice.schedule import DAILY, HOURLY

if TYPE_CHECKING:  # the harness imports stress, which imports this module
    from open_familyoffice.evaluation.harness import Market, Run, Settings

METRIC = "excess over exposure-matched buy and hold"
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
    # Only constant-exposure runs read tx inside exposure_null.
    tx = None  # pragma: no mutate, equivalent: unused outside constant exposure
    if all(g > 0 for g in exposures) and _is_constant(exposures):  # pragma: no mutate
        tx = ticker_excess(m, run.held, run.bills)
    if (
        null := exposure_null(
            run.returns,
            bh_returns,
            exposures,
            run.bills,
            seed=settings.seed,
            weights=run.held,
            ticker_excess=tx,
        )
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
