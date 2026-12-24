"""A strategy's beta: against its benchmark and the market factor, in up and down markets (#593).

This is part S3 of the pool score (``docs/soundness.md`` §6, #591). Each beta is an OLS
slope with a Newey–West error (:func:`regression`), on excess returns over the run's bills.

- **Against the benchmark:** the strategy's own, buy-and-hold of its universe. It is the
  verdict's β̂ (``verdict.alphas``), here with its error.
- **Against the market:** the French library's market factor, :data:`MARKET`, the same for
  every strategy, so that their betas compare. Its daily values are compounded over each
  period (:func:`market_returns`).
- **Down and up:** the down-market and up-market betas of M6 (:func:`split`), with the kink
  at a market excess return of 0. A beta near 0 overall can hide a fall with the market in
  a crash.

The betas are reported. They change no verdict.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Sequence
from datetime import datetime
from itertools import pairwise
from typing import TYPE_CHECKING

import numpy as np

from open_familyoffice.data.markets.actions import basis
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.units import Source

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Records, Run

MARKET = Source("french-library", "ff3.Mkt-RF")  # the market's excess return, each day
LAGS = 5  # the Newey–West lags at most, as the verdict's case uses


def regression(y: Sequence[float], columns: Sequence[Sequence[float]],
               lags: int) -> list[Estimate]:  # fmt: skip
    """OLS of ``y`` on an intercept and some columns, with Newey–West (Bartlett) errors.

    The error is a sandwich. Its middle sums the cross-products of each period's
    regressors times its residual, at each lag. Lag l has the Bartlett weight
    1 − l/(lags + 1). The sums have divisor n, with no small-sample correction.

    Args:
        y: The returns.
        columns: The regressors, each as long as ``y``.
        lags: The lags, from 0 to n − 1.

    Returns:
        The intercept's estimate, then each column's.

    Raises:
        ValueError: A column's length differs from ``y``'s, or there are no more periods
            than coefficients.
    """
    n, k = len(y), len(columns) + 1
    if any(len(c) != n for c in columns):
        raise ValueError(f"a column's length differs from the returns' {n}")
    if n <= k:
        raise ValueError(f"{n} period(s): {k} coefficients need more")
    x = np.column_stack([np.ones(n), *[np.asarray(c, dtype=float) for c in columns]])
    target = np.asarray(y, dtype=float)
    bread = np.linalg.pinv(x.T @ x)
    coef = bread @ x.T @ target
    scores = x * (target - x @ coef)[:, None]  # each period's x_t e_t
    meat = scores.T @ scores
    for lag in range(1, lags + 1):
        weight = 1 - lag / (lags + 1)
        cross = scores[lag:].T @ scores[:-lag]
        meat += weight * (cross + cross.T)
    errors = np.sqrt(np.maximum(np.diag(bread @ meat @ bread), 0.0))
    return [Estimate(float(c), float(e)) for c, e in zip(coef, errors, strict=True)]


def beta(y: Sequence[float], market: Sequence[float], lags: int) -> Estimate:
    """The slope of ``y`` on ``market``, with its Newey–West error.

    Args:
        y: The excess returns.
        market: The market's excess returns, on the same periods.
        lags: The Newey–West lags.

    Returns:
        The beta.
    """
    return regression(y, [market], lags)[1]


def split(y: Sequence[float], market: Sequence[float], lags: int) -> tuple[Estimate, Estimate]:
    """The down-market and up-market betas, from one regression with a kink at 0.

    It fits $r = \\alpha + \\beta_d \\min(m, 0) + \\beta_u \\max(m, 0)$.

    Args:
        y: The excess returns.
        market: The market's excess returns, on the same periods.
        lags: The Newey–West lags.

    Returns:
        The down beta, then the up beta.
    """
    down = [min(m, 0.0) for m in market]
    up = [max(m, 0.0) for m in market]
    fit = regression(y, [down, up], lags)
    return fit[1], fit[2]


def compounded(records: Records, source: Source, at: datetime,
               times: Sequence[datetime]) -> list[float | None]:  # fmt: skip
    """A daily factor's return over each period, compounded from its days.

    The factor is read as known at ``at``, through its dataset's back-fill delay. A period
    takes the days after its start, up to and including its end. Compounding a factor's
    daily returns is close to, not exactly, its return over the period.

    Args:
        records: Each series' stored lines, the factor's among them.
        source: The factor, such as :data:`MARKET`.
        at: When the evaluation is made.
        times: The run's times, from the first start to the last end.

    Returns:
        One return per period, or None for a period with no factor day.
    """
    bars = basis(records.get(source, ()), at, BACKFILL.get(source.dataset))
    days = sorted((datetime.fromisoformat(b.time), b.values["value"]) for b in bars
                  if "value" in b.values)  # fmt: skip
    stamps, values = [t for t, _ in days], [v for _, v in days]
    out: list[float | None] = []
    for start, end in pairwise(times):  # each period's days, found by bisection (#1842)
        inside = values[bisect_right(stamps, start) : bisect_right(stamps, end)]
        growth = float(np.prod([1 + v for v in inside])) if inside else None
        out.append(None if growth is None else growth - 1)
    return out


def market_returns(records: Records, at: datetime,
                   times: Sequence[datetime]) -> list[float | None]:  # fmt: skip
    """The market factor's excess return over each period (:func:`compounded`).

    Args:
        records: Each series' stored lines, the factor's among them.
        at: When the evaluation is made.
        times: The run's times, from the first start to the last end.

    Returns:
        One return per period, or None for a period with no factor day.
    """
    return compounded(records, MARKET, at, times)


def report(run: Run, benchmark: Run, times: Sequence[datetime], records: Records,
           at: datetime) -> dict[str, Estimate]:  # fmt: skip
    """The run's betas, as metrics: against its benchmark, and against the market factor.

    Returns are taken over the run's bills when it has them (#461), and raw otherwise.

    Args:
        run: The strategy's run.
        benchmark: Its benchmark's run, buy-and-hold, on the same times.
        times: The run's times, from the first start to the last end.
        records: Each series' stored lines, the market factor's among them.
        at: When the evaluation is made.

    Returns:
        "beta, benchmark". With the factor known on enough periods, also "beta, market"
        and "beta, market periods", the count used. "beta, market down" and "beta, market
        up" need 2 periods or more on each side of 0. Too few periods give no beta.
    """
    bills = run.bills or (0.0,) * len(run.returns)
    y = [r - b for r, b in zip(run.returns, bills, strict=True)]
    out: dict[str, Estimate] = {}
    if len(y) > 2:
        # A benchmark of another length is refused here, or else by :func:`regression`.
        b = [r - c for r, c in zip(benchmark.returns, bills, strict=True)]  # pragma: no mutate
        out["beta, benchmark"] = beta(y, b, min(LAGS, len(y) - 1))
    pairs = [(r, m) for r, m in zip(y, market_returns(records, at, times), strict=True)
             if m is not None]  # fmt: skip
    if len(pairs) > 3:
        ys, ms = [p[0] for p in pairs], [p[1] for p in pairs]
        lags = min(LAGS, len(pairs) - 1)
        out |= {"beta, market": beta(ys, ms, lags), "beta, market periods": Estimate(len(pairs))}
        # A side with fewer than 2 periods has no slope, only a column of zeros.
        if sum(m < 0 for m in ms) >= 2 and sum(m > 0 for m in ms) >= 2:
            down, up = split(ys, ms, lags)
            out |= {"beta, market down": down, "beta, market up": up}
    return out
