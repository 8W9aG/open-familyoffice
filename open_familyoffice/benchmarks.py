"""The passive benchmarks a strategy is judged against, and one period's return (#261).

Buy and hold and 1/N run on the strategy's own times and costs (``harness.benchmark_runs``).
The inverse-volatility benchmark is the stress report's (``stress.py``). Each is a policy: the
target weights at a time, given the weights drifted to it.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Sequence
from datetime import datetime
from itertools import pairwise
from typing import TYPE_CHECKING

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

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The inverse-volatility weights at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        past = [t for t in m.times if t <= now][-window - 1 :]
        # Only a ticker with a close at each time of the window has a volatility (#854).
        ready = [k for k in tickers if all(t in m.closes[k] for t in past)]
        if len(past) < 3 or not ready:  # fewer than 2 past returns: no volatility yet
            return dict.fromkeys(tickers, 1 / len(tickers))
        sigma = {k: statistics.stdev(_period(m, k, a, b) for a, b in pairwise(past))
                 for k in ready}  # fmt: skip
        if flat := [k for k in ready if sigma[k] == 0]:
            return dict.fromkeys(flat, 1 / len(flat))
        return {k: 1 / sigma[k] / sum(1 / v for v in sigma.values()) for k in ready}

    return policy
