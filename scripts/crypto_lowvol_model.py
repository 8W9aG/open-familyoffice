"""The pure measures of the paper on the strategy ``crypto-low-volatility-monthly`` (#2422).

``scripts/crypto_lowvol_experiments.py`` runs the harness and gives these functions its
closes, volumes and daily returns. Each function reads plain mappings and lists, so the tests
can check it on small series.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import Any

Policy = Callable[[datetime, dict[str, float]], dict[str, float]]
Measure = Callable[[Sequence[float]], float | None]  # a coin's score from its trailing closes
Series = Mapping[datetime, float]  # one coin's closes or volumes, by time


def trailing(series: Series, times: Sequence[datetime], now: datetime, window: int) -> list[float]:
    """The coin's last ``window`` + 1 values before ``now``, oldest first.

    A daily bar is stamped at its start, so the bar of ``now`` is not known at ``now``.

    Args:
        series: The coin's values by time.
        times: The coin's own times, in order.
        now: The time of the decision.
        window: The number of changes that the measure reads.

    Returns:
        The values, or an empty list when the coin has fewer than ``window`` + 1 values.
    """
    stop = _upto(times, now)
    if stop < window + 1:
        return []
    return [series[t] for t in times[stop - window - 1 : stop]]


def _upto(times: Sequence[datetime], now: datetime) -> int:
    """The number of times before ``now``.

    Args:
        times: The times, in order.
        now: The time.

    Returns:
        The count.
    """
    lo, hi = 0, len(times)
    while lo < hi:
        mid = (lo + hi) // 2
        if times[mid] < now:
            lo = mid + 1
        else:
            hi = mid
    return lo


def volatility(levels: Sequence[float]) -> float:
    """The sample standard deviation of the simple changes, as the harness's ``volatility``.

    Args:
        levels: The closes, oldest first, at least three.

    Returns:
        The standard deviation, with the count less 1 as the divisor.
    """
    return statistics.stdev(b / a for a, b in zip(levels[:-1], levels[1:], strict=True))


def scores(closes: Mapping[str, Series], now: datetime, window: int,
           volumes: Mapping[str, Series] | None = None,
           measure: Measure = volatility) -> dict[str, float]:  # fmt: skip
    """Each rankable coin's trailing measure, or its mean dollar volume.

    A coin is rankable at ``now`` when it has a close at ``now`` and ``window`` + 1 closes up to
    it, as in the rule. ``measure`` must also give a value for those closes.

    Args:
        closes: Each coin's closes by time.
        now: The time of the decision.
        window: The trailing window, in daily changes.
        volumes: Each coin's volumes by time, to score by mean dollar volume over the closes
            of the window. None scores by ``measure``.
        measure: The score of a coin's ``window`` + 1 closes, or None when it has none.
            The default is :func:`volatility`.

    Returns:
        The score of each rankable coin.
    """
    out = {}
    for coin, series in closes.items():
        if now not in series:
            continue
        times = sorted(series)
        levels = trailing(series, times, now, window)
        if not levels:
            continue
        if volumes is None:
            value = measure(levels)
            if value is not None:
                out[coin] = value
        else:
            vol = volumes.get(coin, {})
            picked = times[_upto(times, now) - window - 1 : _upto(times, now)]
            out[coin] = statistics.fmean(series[t] * vol.get(t, 0.0) for t in picked)
    return out


def choose(score: Mapping[str, float], top: int, *, lowest: bool = True) -> list[str]:
    """The ``top`` coins with the lowest (or highest) score, or every coin when there are fewer.

    Ties go to the coin whose name sorts first.

    Args:
        score: Each rankable coin's score.
        top: The number to hold.
        lowest: Take the lowest scores, as the rule does, or the highest.

    Returns:
        The coins, in the order chosen.
    """
    sign = 1 if lowest else -1
    return sorted(score, key=lambda c: (sign * score[c], c))[:top]


def ranked_policy(closes: Mapping[str, Series], window: int, top: int, *, lowest: bool = True,
                  volumes: Mapping[str, Series] | None = None,
                  measure: Measure = volatility) -> Policy:  # fmt: skip
    """Equal shares of the ``top`` coins by score, long only, set afresh at each call.

    Args:
        closes: Each coin's closes by time.
        window: The trailing window, in daily changes.
        top: The number to hold.
        lowest: Hold the lowest scores, or the highest.
        volumes: Score by mean dollar volume instead of ``measure`` (:func:`scores`).
        measure: The score of a coin's trailing closes (:func:`scores`).

    Returns:
        The policy. It holds bills when no coin is rankable.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The equal shares at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        held = choose(scores(closes, now, window, volumes, measure), top, lowest=lowest)
        return dict.fromkeys(held, 1 / len(held)) if held else {}

    return policy


def random_policy(closes: Mapping[str, Series], window: int, top: int,
                  rng: random.Random, measure: Measure = volatility) -> Policy:  # fmt: skip
    """Equal shares of ``top`` coins drawn at random from the rankable ones at each call.

    When ``top`` or fewer coins are rankable, it holds them all, as the rule does. So it differs
    from the rule only in the months in which the rule chooses.

    Args:
        closes: Each coin's closes by time.
        window: The trailing window, in daily changes.
        top: The number to hold.
        rng: The draws.
        measure: The rule's measure, which sets which coins are rankable (:func:`scores`).

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The random book at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        pool = sorted(scores(closes, now, window, measure=measure))
        held = pool if len(pool) <= top else rng.sample(pool, top)
        return dict.fromkeys(held, 1 / len(held)) if held else {}

    return policy


def fixed_policy(coins: Sequence[str], closes: Mapping[str, Series]) -> Policy:
    """Equal shares of the given coins that have a close at each call.

    Args:
        coins: The coins.
        closes: Each coin's closes by time.

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The equal shares at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        held = [c for c in coins if now in closes[c]]
        return dict.fromkeys(held, 1 / len(held)) if held else {}

    return policy


def months(times: Sequence[str]) -> list[tuple[str, int]]:
    """Each calendar month's label and the index of its first time.

    Args:
        times: The run's times, as ISO strings, in order.

    Returns:
        ``(YYYY-MM, index)`` for each month.
    """
    out: list[tuple[str, int]] = []
    for i, t in enumerate(times):
        if not out or out[-1][0] != t[:7]:
            out.append((t[:7], i))
    return out


def holdings(times: Sequence[str], held: Sequence[Mapping[str, float]]) -> list[dict[str, Any]]:
    """The coins that the run held over each month's first period.

    Args:
        times: The run's times, as ISO strings.
        held: The weights held over each period.

    Returns:
        One row a month: its label and the coins, sorted.
    """
    return [{"month": label, "coins": sorted(c for c, w in held[i].items() if w)}
            for label, i in months(times)]  # fmt: skip


def counts(rows: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """The number of months in which each coin was held.

    Args:
        rows: The months (:func:`holdings`).

    Returns:
        Each coin's count, the most held first.
    """
    out: dict[str, int] = {}
    for row in rows:
        for coin in row["coins"]:
            out[coin] = out.get(coin, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))


def overlap(a: Sequence[Mapping[str, Any]], b: Sequence[Mapping[str, Any]]) -> float:
    """The mean share of one book's coins that the other book also holds, month by month.

    Args:
        a: One run's months (:func:`holdings`).
        b: The other's, on the same months.

    Returns:
        The mean of |A ∩ B| / |A| over the months in which A holds a coin.
    """
    shares = [len(set(x["coins"]) & set(y["coins"])) / len(x["coins"])
              for x, y in zip(a, b, strict=True) if x["coins"]]  # fmt: skip
    return statistics.fmean(shares)


def monthly_returns(times: Sequence[str], returns: Sequence[float]) -> list[tuple[str, float]]:
    """The compounded return of each calendar month.

    Args:
        times: The run's times, as ISO strings.
        returns: Its return over each period.

    Returns:
        ``(YYYY-MM, return)`` for each month.
    """
    out: dict[str, float] = {}
    for t, r in zip(times, returns, strict=True):
        out[t[:7]] = (1 + out.get(t[:7], 0.0)) * (1 + r) - 1
    return list(out.items())


def mean_t(xs: Sequence[float]) -> dict[str, float]:
    """The mean, its t-statistic with the plain standard error, and the count.

    Args:
        xs: The values, at least two.

    Returns:
        ``mean``, ``t`` and ``n``.
    """
    sd = statistics.stdev(xs)
    return {"mean": statistics.fmean(xs), "t": statistics.fmean(xs) / (sd / math.sqrt(len(xs))),
            "n": len(xs)}  # fmt: skip


def percentile(value: float, draws: Sequence[float]) -> float:
    """The share of the draws at or below ``value``.

    Args:
        value: The measured value.
        draws: The null's values.

    Returns:
        The share, from 0 to 1.
    """
    return sum(d <= value for d in draws) / len(draws)


def window_slice(times: Sequence[str], start: str, end: str) -> slice:
    """The periods from ``start`` to ``end``, both dates included.

    Args:
        times: The run's times, as ISO strings.
        start: The first date, ``YYYY-MM-DD``.
        end: The last date, ``YYYY-MM-DD``.

    Returns:
        The slice of the periods.
    """
    idx = [i for i, t in enumerate(times) if start <= t[:10] <= end]
    return slice(idx[0], idx[-1] + 1) if idx else slice(0, 0)
