"""A buy-and-hold benchmark at the strategy's average gross exposure (#837).

A strategy that holds cash part of the time trails a fully invested book, whatever its timing
(Moreira & Muir, #822). This benchmark holds the same tickers as buy and hold, in the same
drifted proportions, scaled to the strategy's mean gross exposure. The remainder earns the
bill rate, or borrows at the venue's margin rate when exposure exceeds 1. It is a reported
number only until the maintainer decides whether the verdict gates on it.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.benchmarks import Policy, listed
from open_familyoffice.cash import TOLERANCE
from open_familyoffice.evaluation import Estimate
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.verdict import mean_gross

if TYPE_CHECKING:  # the harness imports stress, which imports this module
    from open_familyoffice.harness import Market, Run, Settings

METRIC = "excess over exposure-matched buy and hold"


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


def report(run: Run, m: Market, settings: Settings,
           horizon: str | None = None) -> dict[str, Estimate]:  # fmt: skip
    """The run's excess over exposure-matched buy and hold, reported but not judged (#837).

    Args:
        run: The strategy's or the portfolio's run.
        m: Its market.
        settings: The cost model, the capital and the tax regime.
        horizon: Rebalance cadence for target exposure (``schedule.HORIZONS``), or None for
            every bar. Hourly runs cap resizing at daily, matching :func:`fxcarry.resized`.

    Returns:
        ``{METRIC: Estimate(...)}`` after costs and tax. Empty when ``m`` has no tickers or
        ``run`` has no held periods.
    """
    from open_familyoffice.harness import _excess, simulate  # a cycle

    tickers = sorted(m.closes)
    if not tickers or not run.held:
        return {}
    exposure = mean_gross(run.held)
    every = DAILY if horizon == HOURLY else horizon
    policy = exposure_matched(tickers, exposure, m)
    held = simulate(m, policy, settings.venue, settings.capital, every)
    return {METRIC: Estimate(_excess(run, held, settings))}
