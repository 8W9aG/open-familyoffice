"""Causal matrix-profile tools: novelty, a gate on it, and analog forecasts (#3782).

The left matrix profile gives each window of a series the distance to its nearest earlier
window (Yeh et al., 2016). Read at the end of the window, it uses past data only.
STUMPY's ``stump`` gives it for one series. ``mstump``, its form for several series, gives
only the profile that also looks forward. So this module has its own code for several
features. ``scripts/matrix_profile_stumpy.py`` checks it against ``stump``.

- :func:`distances` yields, at each row t, the distance of the window that ends at t from
  each earlier window. Each feature's squared distance is divided by the feature's variance
  over the rows up to t. So the scale is causal, and a window's level still counts.
- :func:`novelty` is the smallest distance, and :func:`past_rank` its rank among its own
  past values. A gate closes where the rank is above :data:`CLOSED`.
- :func:`analogs` scores the forward returns of the nearest windows as a forecast, against
  forecasts that use every past return.
"""

from __future__ import annotations

import math
from collections.abc import Iterator, Sequence
from typing import Any

import numpy as np

WINDOW = 21  # m, the rows in a window: a month of trading days
FIRST = 252  # the rows before the first novelty, and the novelties before the first rank
CLOSED = 0.90  # a gate closes above this rank
NEIGHBOURS = 50  # k, the analogs in a forecast
HORIZONS = (1, 5, 21)  # the forecasts' horizons, in days
SEED = 3782
FLOOR = 5e-4  # the smallest volatility a day whose log a feature takes
MODELS = (
    "analog",
    "random",
    "past",
    "scaled",
    "analog scaled",
)  # the forecasts that :func:`analogs` scores


def distances(x: np.ndarray, m: int = WINDOW) -> Iterator[tuple[int, np.ndarray]]:
    """The distance of each window from every earlier window, one row at a time.

    The squared distances of a row come from those of the row before, as in STUMPY's
    ``stumpi``. Each one gains the newest pair of points and loses the oldest.

    Args:
        x: The features, one row per time and one column per feature.
        m: The window, in rows.

    Yields:
        The row t, from ``m - 1``, and the distances of the window that ends at t from the
        windows that end at rows ``m - 1`` to t.
    """
    n, _ = x.shape
    if n < m:
        return
    counts = np.arange(1, n + 1)[:, None]
    # The variance over rows 0 to t. The first row's value is taken off to keep precision.
    y = x - x[0]
    variance = np.cumsum(y**2, axis=0) / counts - (np.cumsum(y, axis=0) / counts) ** 2
    raw = np.zeros((n, x.shape[1]))  # row j: the pair of windows that end at t and at j
    for t in range(n):
        gained = (x[: t + 1] - x[t]) ** 2
        raw[1 : t + 1] = raw[:t].copy()
        raw[0] = 0.0
        raw[: t + 1] += gained
        if t >= m:
            raw[m : t + 1] -= (x[: t + 1 - m] - x[t - m]) ** 2
        if t >= m - 1:
            scale = np.where(variance[t] > 0, variance[t], np.inf)
            yield t, np.sqrt(np.maximum((raw[m - 1 : t + 1] / scale).sum(axis=1), 0.0))


def novelty(x: np.ndarray, m: int = WINDOW, first: int = FIRST) -> np.ndarray:
    """The left matrix profile, read at each window's end.

    Args:
        x: The features, one row per time and one column per feature.
        m: The window, in rows. A match ends at least ``m`` rows before, so it doesn't
            overlap the window.
        first: The rows before the first value.

    Returns:
        One distance per row, NaN before row ``first``.
    """
    out = np.full(len(x), np.nan)
    for t, d in distances(x, m):
        if t >= first and len(d) > m:
            out[t] = d[:-m].min()
    return out


def past_rank(values: np.ndarray, first: int = FIRST) -> np.ndarray:
    """Each value's rank among the values before it: the share of them that are lower.

    Args:
        values: The values, NaN where there is none.
        first: The past values that a rank needs.

    Returns:
        One rank per value, from 0 to 1, NaN where fewer than ``first`` came before.
    """
    out = np.full(len(values), np.nan)
    past: list[float] = []
    for i, v in enumerate(values):
        if math.isnan(v):
            continue
        if len(past) >= first:
            out[i] = np.searchsorted(past, v, side="left") / len(past)
        past.insert(int(np.searchsorted(past, v)), float(v))
    return out


def closed(rank: float) -> float | None:
    """The gate's state for a rank.

    Args:
        rank: The rank, or NaN.

    Returns:
        1.0 where the gate is closed, 0.0 where it is open, and None with no rank.
    """
    return None if math.isnan(rank) else float(rank > CLOSED)


def flags(states: Sequence[float | None]) -> list[bool]:
    """Whether the gate is open at each time.

    Args:
        states: The states of :func:`closed`.

    Returns:
        One flag per time. The gate is open before the first rank.
    """
    return [s is None or s == 0.0 for s in states]


def volatility(returns: np.ndarray, m: int = WINDOW) -> np.ndarray:
    """The volatility of the last ``m`` returns, about zero, at least :data:`FLOOR`.

    Args:
        returns: The returns, one per period.
        m: The periods.

    Returns:
        One volatility per period, over the returns that there are for the first ones.
    """
    total = np.cumsum(np.concatenate([[0.0], returns**2]))
    ends = np.arange(1, len(returns) + 1)
    starts = np.maximum(ends - m, 0)
    mean = np.maximum((total[ends] - total[starts]) / (ends - starts), 0.0)
    return np.maximum(np.sqrt(mean), FLOOR)


def own_state(returns: np.ndarray) -> np.ndarray:
    """A strategy's own state after each period: its log volatility and its drawdown.

    Args:
        returns: Its returns, one per period.

    Returns:
        One row per period: the log of :func:`volatility`, and the fall from the peak of
        wealth as a negative share.
    """
    wealth = np.cumprod(1 + returns)
    peak = np.maximum(np.maximum.accumulate(wealth), 1.0)
    return np.column_stack([np.log(volatility(returns)), wealth / peak - 1])


def crps(sample: np.ndarray, y: float) -> float:
    """The fair CRPS of a sample as a forecast of ``y``.

    The fair form divides the sample's spread by k(k - 1), not by k squared. So a small sample
    from the right distribution scores as well, on average, as a large one.

    Args:
        sample: The forecast's values, at least 2.
        y: What came.

    Returns:
        The score, where lower is better.
    """
    s = np.sort(sample)
    k = len(s)
    pairs = 2.0 * float(((2 * np.arange(k) - k + 1) * s).sum())  # the sum of |a - b|
    return float(np.abs(s - y).mean()) - pairs / (2 * k * (k - 1))


def brier(ups: float, k: int, up: bool) -> float:
    """The fair Brier score of a forecast that ``ups`` of ``k`` values are up.

    Args:
        ups: The values above zero.
        k: The values, at least 2.
        up: Whether the return was above zero.

    Returns:
        The squared error of the share, less its expected excess from having k values only.
    """
    p = ups / k
    return (p - float(up)) ** 2 - p * (1 - p) / (k - 1)


class Past:
    """Every past value of a forward return, whose fair CRPS grows with each value added."""

    def __init__(self, size: int) -> None:
        """Start with no value.

        Args:
            size: The most values it will hold.
        """
        self.values = np.empty(size)
        self.k = 0
        self.pairs = 0.0  # the sum of |a - b| over ordered pairs
        self.ups = 0

    def add(self, value: float) -> None:
        """Add a value.

        Args:
            value: The value.
        """
        self.pairs += 2.0 * float(np.abs(self.values[: self.k] - value).sum())
        self.values[self.k] = value
        self.k += 1
        self.ups += value > 0

    def crps(self, y: float) -> float:
        """The fair CRPS of the values as a forecast.

        Args:
            y: What came.

        Returns:
            The score.
        """
        spread = self.pairs / (2 * self.k * (self.k - 1))
        return float(np.abs(self.values[: self.k] - y).mean()) - spread


def analogs(closes: np.ndarray, h: int, k: int = NEIGHBOURS, m: int = WINDOW,
            first: int = 2 * FIRST) -> dict[str, Any]:  # long-function: one walk  # fmt: skip
    """The analog forecast's scores at one horizon, with those of its baselines.

    At day t, the forecast is the ``k`` forward returns that followed the nearest windows.
    A window counts when its forward return was known at t, and when it doesn't overlap the
    window that ends at t. The baselines use the same windows:

    - **random**: k of them, drawn at random.
    - **past**: all of them.
    - **scaled**: all of them, each divided by its own volatility and multiplied by today's.

    **analog scaled** is the analog forecast with its returns rescaled in the same way. Set
    against **scaled**, it differs only in which windows it takes.

    Args:
        closes: The closes, one per day.
        h: The horizon, in days.
        k: The neighbours.
        m: The window, in days.
        first: The days before the first forecast.

    Returns:
        The days scored (``days``, as indices of ``closes``), and each model's ``crps`` and
        ``brier`` by day.
    """
    logs = np.log(closes)
    returns = np.diff(logs)
    vol = volatility(returns)
    x = np.column_stack([returns, np.log(vol)])
    n = len(returns)  # row i is day i + 1
    ahead = logs[1 + h :] - logs[1 : len(logs) - h]  # the return over h days after row i
    rng = np.random.default_rng(SEED)
    past, scaled = Past(n), Past(n)
    days: list[int] = []
    out: dict[str, dict[str, list[float]]] = {
        s: {name: [] for name in MODELS} for s in ("crps", "brier")
    }
    gap = max(h, m)
    for t, d in distances(x, m):
        j = t - gap  # the newest window whose forward return is known at t
        if j < m - 1:
            continue
        past.add(ahead[j])
        scaled.add(ahead[j] / vol[j])
        if t < first or t + h >= n:
            continue
        usable = d[: j - m + 2]
        near = np.argpartition(usable, k)[:k] + m - 1
        drawn = rng.choice(len(usable), k, replace=False) + m - 1
        y, up = float(ahead[t]), bool(ahead[t] > 0)
        days.append(t + 1)
        for name, rows in (("analog", near), ("random", drawn)):
            out["crps"][name].append(crps(ahead[rows], y))
            out["brier"][name].append(brier(int((ahead[rows] > 0).sum()), k, up))
        out["crps"]["analog scaled"].append(crps(ahead[near] / vol[near] * vol[t], y))
        out["brier"]["analog scaled"].append(out["brier"]["analog"][-1])
        out["crps"]["past"].append(past.crps(y))
        out["crps"]["scaled"].append(vol[t] * scaled.crps(y / vol[t]))
        for name in ("past", "scaled"):  # a rescaled return keeps its sign
            out["brier"][name].append(brier(past.ups, past.k, up))
    return {"days": days, **out}


def block_means(values: np.ndarray, draws: int, block: int, seed: int = SEED) -> np.ndarray:
    """The means of moving-block bootstrap samples of the rows.

    Args:
        values: One row per date, one column per series.
        draws: The samples.
        block: The rows in a block.
        seed: The random seed.

    Returns:
        One row of column means per draw.
    """
    n = len(values)
    block = min(block, n)
    sums = np.vstack([np.zeros(values.shape[1]), np.cumsum(values, axis=0)])
    blocks = (sums[block:] - sums[:-block]) / block  # the mean of each block
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, len(blocks), size=(draws, math.ceil(n / block)))
    means: np.ndarray = blocks[picks].mean(axis=1)
    return means


def skill(model: np.ndarray, base: np.ndarray, draws: int = 2000,
          block: int = 63) -> dict[str, float]:  # fmt: skip
    """The share by which a forecast's mean score is below a baseline's, with its interval.

    Args:
        model: The forecast's score on each date.
        base: The baseline's.
        draws: The bootstrap samples.
        block: The dates in a block, a quarter of trading days.

    Returns:
        The ``skill``, and the ``low`` and ``high`` ends of its 95% interval. Above 0, the
        forecast is better.
    """
    means = block_means(np.column_stack([model, base]), draws, block)
    drawn = 1 - means[:, 0] / means[:, 1]
    low, high = np.quantile(drawn, [0.025, 0.975])
    return {"skill": 1 - float(model.mean() / base.mean()), "low": float(low), "high": float(high)}
