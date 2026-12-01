"""The passive benchmarks a strategy is judged against, and one period's return (#261).

Buy and hold and 1/N run on the strategy's own times and costs (``harness.benchmark_runs``).
The inverse-volatility benchmark is the stress report's (``stress.py``). Each is a policy: the
target weights at a time, given the weights drifted to it.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Callable, Sequence
from datetime import datetime
from itertools import pairwise
from typing import TYPE_CHECKING

import numpy as np

from open_familyoffice import paydates

if TYPE_CHECKING:
    from open_familyoffice.harness import Market

Policy = Callable[[datetime, dict[str, float]], dict[str, float]]  # (now, drifted) to targets


def _period(m: Market, ticker: str, start: datetime, end: datetime) -> float:
    """A ticker's total return from one shared time to the next.

    Args:
        m: The market.
        ticker: The ticker.
        start: The period's start.
        end: The period's end.

    Returns:
        (P_end + the dividends that went ex after start and by end) / P_start − 1.
    """
    paid = sum(d for t, d in m.dividends[ticker].items() if start < t <= end)
    return (m.closes[ticker][end] + paid) / m.closes[ticker][start] - 1


def listed(tickers: Sequence[str], m: Market | None, now: datetime) -> list[str]:
    """The tickers that have a close at ``now``: those that are listed then (#862).

    Args:
        tickers: The universe.
        m: The market, or None to take every ticker.
        now: The time.

    Returns:
        The tickers, or all of them when none has a close.
    """
    found = [t for t in tickers if m is None or now in m.closes[t]]
    return found or list(tickers)


def buy_and_hold(tickers: Sequence[str], m: Market | None = None) -> Policy:
    """Equal shares of every listed ticker at the start, then no trade: the weights drift.

    Args:
        tickers: The universe.
        m: The market, to share the start among the tickers listed then, or None.

    Returns:
        The policy.
    """

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The equal shares at the start, then the drifted weights.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        held = listed(tickers, m, now)
        return drifted or dict.fromkeys(held, 1 / len(held))

    return policy


def one_over_n(tickers: Sequence[str], m: Market | None = None) -> Policy:
    """Equal shares of every listed ticker, rebalanced at each time.

    Args:
        tickers: The universe.
        m: The market, to share each time among the tickers listed then, or None.

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Equal shares of the tickers listed at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        held = listed(tickers, m, now)
        return dict.fromkeys(held, 1 / len(held))

    return policy


def _rolling_volatility(
    tickers: Sequence[str], m: Market, window: int
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Precompute each ticker's period returns and full-window standard deviations (#998).

    Args:
        tickers: The universe.
        m: The market.
        window: The rolling window length.

    Returns:
        Per-ticker return arrays and full-window standard deviation arrays.
    """
    divs = paydates.by_bar(m.dividends, m.times)
    steps: dict[str, np.ndarray] = {}
    full_stds: dict[str, np.ndarray] = {}
    for k in tickers:
        closes = m.closes[k]
        arr = np.array(
            [
                (
                    closes[end]
                    + (sum(divs[end][k].values()) if end in divs and k in divs[end] else 0.0)
                )
                / closes[start]
                - 1
                if start in closes and end in closes
                else math.nan
                for start, end in pairwise(m.times)
            ]
        )
        steps[k] = arr
        # Vectorize full-window stds once so policy reads them in O(1); force exact 0 on flat runs.
        if 2 <= window <= len(arr):
            wins = np.lib.stride_tricks.sliding_window_view(arr, window)
            full_stds[k] = np.where(np.ptp(wins, axis=1) == 0.0, 0.0, np.std(wins, axis=1, ddof=1))
    return steps, full_stds


def inverse_volatility(tickers: Sequence[str], m: Market, window: int) -> Policy:
    """Weights in proportion to 1/σ, rebalanced at each time (#332).

    σ is the standard deviation of a ticker's last ``window`` period returns before ``now``,
    so the weights never read the period they hold. With fewer than 2 past returns, or with
    tickers whose σ is 0, the weights are equal among those tickers.

    Args:
        tickers: The universe.
        m: The market, whose closes give the past returns.
        window: The past periods that σ spans, at least 2.

    Returns:
        The policy.
    """
    steps, full_stds = _rolling_volatility(tickers, m, window)

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The inverse-volatility weights at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        hi = bisect.bisect_right(m.times, now) - 1
        lo = max(0, hi - window)
        if hi - lo < 2:  # fewer than 2 past returns: no volatility yet
            return dict.fromkeys(tickers, 1 / len(tickers))
        # Read precomputed stds for full windows, and compute directly during warm-up.
        sigma: dict[str, float] = {}
        full = hi - lo == window and bool(full_stds)
        for k in tickers:
            if full:
                s = float(full_stds[k][lo])
                if not math.isnan(s):
                    sigma[k] = s
            else:
                win = steps[k][lo:hi]
                if not np.isnan(win).any():
                    sigma[k] = 0.0 if float(np.ptp(win)) == 0.0 else float(np.std(win, ddof=1))
        if not sigma:  # no ticker has a close at every time of the window (#854)
            return dict.fromkeys(tickers, 1 / len(tickers))
        if flat := [k for k, v in sigma.items() if v == 0.0]:
            return dict.fromkeys(flat, 1 / len(flat))
        inv = sum(1 / v for v in sigma.values())
        return {k: 1 / v / inv for k, v in sigma.items()}

    return policy
