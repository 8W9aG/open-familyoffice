"""The pure measures of the paper on ``buy-write-pre-fomc-high-vix`` (#4213).

``scripts/buy_write_fomc_study.py`` reads the stored series and calls these. A return here is an
excess over bills on one day, in basis points. An event is a day with a scheduled FOMC statement.
"""

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

import numpy as np

BP = 1e4
YEAR = 365.25
NEED = 6.18  # (z_0.95 + z_0.80)^2: the years at a ratio of 1 (papers/paper-trading-length)


def excess(closes: Mapping[str, float], rates: Mapping[str, float]) -> dict[str, float]:
    """Each day's return over bills, in basis points.

    Args:
        closes: The closes by day, as ``YYYY-MM-DD``.
        rates: The three-month bill rate by day, in percent a year.

    Returns:
        The excess by day, from the second close on. The bill accrues on calendar days over 360,
        at the last rate on or before the day before.

    Examples:
        >>> excess({"2020-01-02": 100.0, "2020-01-03": 101.0}, {"2020-01-02": 3.6})
        {'2020-01-03': 99.0}
    """
    days, known = sorted(closes), sorted(rates)
    out = {}
    for before, day in zip(days, days[1:], strict=False):
        rate = rates[known[bisect.bisect_right(known, before) - 1]]
        gap = (date.fromisoformat(day) - date.fromisoformat(before)).days
        out[day] = round(BP * (closes[day] / closes[before] - 1 - rate / 100 / 360 * gap), 6)
    return out


class Vix:
    """The VIX's closes, read some trading days before an event's eve.

    Attributes:
        days: The days, in order.
        values: The closes.
    """

    def __init__(self, closes: Mapping[str, float]) -> None:
        """Keep the closes in order.

        Args:
            closes: The closes by day.
        """
        self.days = sorted(closes)
        self.values = np.array([closes[d] for d in self.days])

    def at(self, day: str, lag: int) -> int:
        """The index of the close that is ``lag`` trading days before the eve of ``day``.

        Args:
            day: The event's day.
            lag: 0 for the eve's own close.
        """
        return bisect.bisect_left(self.days, day) - 1 - lag

    def high(self, day: str, lag: int, window: int) -> bool:
        """Whether the close is above the mean of the last ``window`` closes, itself included.

        Args:
            day: The event's day.
            lag: The trading days before the eve.
            window: The closes in the mean.

        Raises:
            ValueError: The closes start too late for the window.
        """
        i = self.at(day, lag)
        if i < window - 1:
            raise ValueError(f"{day}: fewer than {window} closes before it")
        return bool(self.values[i] > self.values[i - window + 1 : i + 1].mean())

    def rise(self, day: str, span: int = 6) -> float:
        """The rise over the ``span`` trading days that end on the eve, as Hu et al. measure it.

        Args:
            day: The event's day.
            span: The trading days.
        """
        i = self.at(day, 0)
        return float(self.values[i] - self.values[i - span])


def summary(values: Sequence[float]) -> dict[str, float]:
    """The count, mean, standard error, spread, median and share above zero of some returns.

    Args:
        values: The returns, at least two.
    """
    sd = statistics.stdev(values)
    return {"n": len(values), "mean": statistics.fmean(values), "se": sd / math.sqrt(len(values)),
            "sd": sd, "median": statistics.median(values),
            "positive": sum(v > 0 for v in values),
            "ratio": statistics.fmean(values) / sd}  # fmt: skip


def gap(high: Sequence[float], low: Sequence[float]) -> dict[str, float]:
    """The difference of two means, with Welch's standard error and t-statistic.

    Args:
        high: The returns of the first group.
        low: The returns of the second.
    """
    a, b = summary(high), summary(low)
    se = math.hypot(a["se"], b["se"])
    return {"gap": a["mean"] - b["mean"], "se": se, "t": (a["mean"] - b["mean"]) / se}


def relabelled(high: Sequence[float], low: Sequence[float], draws: int, seed: int) -> float:
    """The one-sided p-value of the gap when the labels are drawn again at random.

    The statistic is Welch's t and not the gap, because the two groups have unlike variances.

    Args:
        high: The returns of the first group.
        low: The returns of the second.
        draws: The random labellings.
        seed: Their seed.

    Returns:
        The share of labellings, the real one included, whose t is at least the real one.
    """
    pool, n = np.array([*high, *low]), len(high)
    rng = np.random.default_rng(seed)
    mixed = rng.permuted(np.tile(pool, (draws, 1)), axis=1)
    a, b = mixed[:, :n], mixed[:, n:]
    error = np.sqrt(a.var(axis=1, ddof=1) / n + b.var(axis=1, ddof=1) / b.shape[1])
    t = (a.mean(axis=1) - b.mean(axis=1)) / error
    return float((1 + (t >= gap(high, low)["t"] - 1e-12).sum()) / (draws + 1))


def ratio_gap(high: Sequence[float], low: Sequence[float], draws: int,
              seed: int) -> dict[str, float]:  # fmt: skip
    """The difference of the two groups' ratios of mean to spread, with a bootstrap interval.

    Args:
        high: The returns of the first group.
        low: The returns of the second.
        draws: The bootstrap's draws, from each group alone.
        seed: Their seed.
    """
    rng = np.random.default_rng(seed)

    def ratios(values: Sequence[float]) -> np.ndarray:
        """One ratio for each draw.

        Args:
            values: The group's returns.
        """
        got = rng.choice(np.array(values), (draws, len(values)))
        return got.mean(axis=1) / got.std(axis=1, ddof=1)

    drawn = ratios(high) - ratios(low)
    lo, hi = np.quantile(drawn, [0.025, 0.975])
    return {"gap": summary(high)["ratio"] - summary(low)["ratio"], "lo": float(lo),
            "hi": float(hi)}  # fmt: skip


def power(effect: float, se: float) -> float:
    """The chance that a one-sided 5% test finds an effect, when its estimate is normal.

    Args:
        effect: The true effect.
        se: The estimate's standard error.
    """
    normal = statistics.NormalDist()
    return 1 - normal.cdf(normal.inv_cdf(0.95) - effect / se)


def slope(y: Sequence[float], x: Sequence[float]) -> float:
    """The slope of a least-squares line with an intercept.

    Args:
        y: The left side.
        x: The right side.
    """
    return float(np.cov(y, x)[0, 1] / np.var(x, ddof=1))


def without_best(values: Sequence[float], count: int) -> list[float]:
    """The returns with the ``count`` largest left out.

    Args:
        values: The returns.
        count: How many to leave out.
    """
    return sorted(values)[: len(values) - count]


def years_needed(values: Sequence[float], a_year: float) -> dict[str, float]:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        values: The returns of the events, net of both sides' costs.
        a_year: The events a year.

    Returns:
        The yearly ratio of the events, the years at that ratio, and the years at half of it.
    """
    ratio = summary(values)["ratio"] * math.sqrt(a_year)
    return {"ratio": ratio, "years": NEED / ratio**2, "years_at_half": 4 * NEED / ratio**2}


def years_for_gap(high: Mapping[str, Any], low: Mapping[str, Any], span: float) -> float:
    """The years that the same test needs to find the gap between the two groups.

    Args:
        high: The first group's :func:`summary`.
        low: The second group's.
        span: The years that the two summaries cover.
    """
    a_year = high["sd"] ** 2 / (high["n"] / span) + low["sd"] ** 2 / (low["n"] / span)
    return NEED * a_year / (high["mean"] - low["mean"]) ** 2
