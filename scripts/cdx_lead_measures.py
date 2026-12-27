"""The measures of the paper on whether the CDX high yield index leads credit funds (#4598).

``scripts/cdx_lead_study.py`` reads the data and calls these functions. Each session of a fund is
an array of 391 prices, one for each minute. The first is at the open at 9:30 in New York, and
the last at the close at 16:00. The index has an array of the same shape. So a move over any
window is the ratio of two entries, and a minute with no price is NaN.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from scipy import stats

Array = np.ndarray

MINUTES = 390  # the minutes of a full session, so an array has one more entry
OPEN = 9 * 60 + 30  # the session's open, in minutes after midnight in New York
SLOTS = (60, 120, 180, 240, 300)  # the signal times, in minutes after the open: 10:30 to 14:30
WINDOW = 60  # the length of the signal's window and of the outcome's, in minutes
TRADES = 3  # the last trades of the index whose median is its price
STALE = 60.0  # the age in minutes of the oldest of those trades, at most
LAGS = 5  # the lags of the daily regressions' Newey-West errors
BP = 1e4  # basis points in a return of 1
POWER = 0.80  # the power of the smallest slope that a test can be said to find


@dataclass(frozen=True)
class Fit:
    """One regression's slope on the signal, for a signal of one standard deviation.

    Attributes:
        slope: The slope, in basis points of the outcome's return.
        error: Its standard error.
        freedom: The degrees of freedom of its t-statistic.
        count: The observations.
    """

    slope: float
    error: float
    freedom: int
    count: int

    @property
    def t(self) -> float:
        """The slope's t-statistic."""
        return self.slope / self.error

    @property
    def p(self) -> float:
        """Its two-sided p-value."""
        return float(2 * stats.t.sf(abs(self.t), self.freedom))

    def line(self) -> dict[str, float]:
        """The fit as a line of the results, with a 95% interval."""
        half = float(stats.t.ppf(0.975, self.freedom)) * self.error
        return {"slope": self.slope, "error": self.error, "low": self.slope - half,
                "high": self.slope + half, "t": self.t, "p": self.p,
                "count": self.count}  # fmt: skip


def session(bars: Mapping[int, tuple[float, float]]) -> Array:
    """A fund's price at each minute of one session.

    Args:
        bars: Each minute bar's (open, close), by its start in minutes after the session's open.

    Returns:
        The last close at each minute. The first entry is the first bar's open. A minute with no
        bar keeps the price before. Each minute after the last bar, as on a half day, is NaN.
    """
    out = np.full(MINUTES + 1, np.nan)
    if not bars:
        return out
    last = max(bars)
    price = bars[min(bars)][0]
    out[0] = price
    for minute in range(last + 1):
        price = bars[minute][1] if minute in bars else price
        out[minute + 1] = price
    return out


def index_prices(at: Sequence[float], quotes: Sequence[float], trades: int = TRADES,
                 stale: float = STALE) -> Array:  # fmt: skip
    """The index's price at each minute of one session, from its trades.

    Args:
        at: Each trade's time, in minutes after the session's open, oldest first. A trade before
            the open has a negative time.
        quotes: Each trade's price.
        trades: The last trades whose median is the price.
        stale: The most minutes that the oldest of them may be old.

    Returns:
        The price at each minute, from the trades agreed by then. NaN with too few of them.
    """
    times, values = np.asarray(at, float), np.asarray(quotes, float)
    out = np.full(MINUTES + 1, np.nan)
    for minute, n in enumerate(np.searchsorted(times, np.arange(MINUTES + 1), side="right")):
        if n >= trades and minute - times[n - trades] <= stale:
            out[minute] = np.median(values[n - trades : n])
    return out


def sampled(prices: Array, last: Array) -> Array:
    """A fund's price as it would look if it traded only when the index did.

    Args:
        prices: The fund's prices, sessions by minutes.
        last: At each minute, the time of the index's last trade, in minutes after the open.

    Returns:
        The fund's price at that trade, on a line between the prices at the minutes around it.
        NaN before the index's first trade of the session.
    """
    known = last >= 0
    at = np.where(known, last, 0.0)
    before, after = np.floor(at).astype(int), np.ceil(at).astype(int)
    first = np.take_along_axis(prices, before, axis=1)
    second = np.take_along_axis(prices, after, axis=1)
    return np.where(known, first + (at - before) * (second - first), np.nan)


def move(prices: Array, start: int, end: int) -> Array:
    """Each session's log move between two minutes, in basis points.

    Args:
        prices: The prices, sessions by minutes.
        start: The first minute.
        end: The last minute.

    Returns:
        One move a session. NaN when a price is missing, or when ``end`` is after the close.
    """
    if end > MINUTES:
        return np.full(len(prices), np.nan)
    return BP * np.log(prices[:, end] / prices[:, start])


def hourly(lead: Array, target: Array, delay: int, others: Sequence[Array] = ()) -> Array:
    """The hourly test's observations: what one market did, and what another did after it.

    Args:
        lead: The leading market's prices, sessions by minutes.
        target: The other market's prices, for the same sessions.
        delay: The minutes from the end of the signal's window to the start of the outcome's.
        others: More markets whose moves are controls.

    Returns:
        An array of sessions by :data:`SLOTS` by columns. The columns are the signal, the
        outcome, and then the controls: the moves of the target and of each other market in the
        signal's window, and in the delay when there is one.
    """
    slots = []
    for t in SLOTS:
        columns = [move(lead, t - WINDOW, t), move(target, t + delay, t + delay + WINDOW)]
        for market in (target, *others):
            columns.append(move(market, t - WINDOW, t))
            if delay:
                columns.append(move(market, t, t + delay))
        slots.append(np.stack(columns, axis=1))
    return np.stack(slots, axis=1)


def whole(table: Array) -> tuple[Array, Array]:
    """The rows with no missing value, and the session of each.

    Args:
        table: Sessions by slots by columns.

    Returns:
        (rows by columns, each row's session number).
    """
    groups = np.repeat(np.arange(table.shape[0]), table.shape[1])
    rows = table.reshape(-1, table.shape[2])
    keep = np.isfinite(rows).all(axis=1)
    return rows[keep], groups[keep]


def _solve(rows: Array) -> tuple[Array, Array, float]:
    """Regress the outcome on the signal and the controls.

    Args:
        rows: The observations: the signal, the outcome, then the controls.

    Returns:
        (the part of the signal that the controls don't explain, over its sum of squares; the
        residuals; the slope), for a signal of one standard deviation.
    """
    signal = rows[:, 0] / rows[:, 0].std(ddof=1)
    controls = np.column_stack([np.ones(len(rows)), rows[:, 2:]])
    both = np.column_stack([signal, rows[:, 1]])
    left = both - controls @ np.linalg.lstsq(controls, both, rcond=None)[0]
    weight = left[:, 0] / (left[:, 0] @ left[:, 0])
    slope = float(weight @ left[:, 1])
    return weight, left[:, 1] - slope * left[:, 0], slope


def clustered(rows: Array, groups: Array) -> Fit:
    """The slope on the signal, with errors clustered by session.

    Args:
        rows: The observations: the signal, the outcome, then the controls.
        groups: Each observation's session.

    Returns:
        The fit. Its error has the usual correction for a finite number of sessions.
    """
    weight, residual, slope = _solve(rows)
    names, member = np.unique(groups, return_inverse=True)
    sums = np.bincount(member, weights=weight * residual)
    n, k, g = len(rows), rows.shape[1], len(names)
    scale = g / (g - 1) * (n - 1) / (n - k)
    return Fit(slope, math.sqrt(scale * float(sums @ sums)), g - 1, n)


def newey_west(rows: Array, lags: int = LAGS) -> Fit:
    """The slope on the signal, with Newey-West errors.

    Args:
        rows: The observations in time order: the signal, the outcome, then the controls.
        lags: The lags, with Bartlett's weights.

    Returns:
        The fit.
    """
    weight, residual, slope = _solve(rows)
    score = weight * residual
    total = float(score @ score)
    for lag in range(1, lags + 1):
        total += 2 * (1 - lag / (lags + 1)) * float(score[lag:] @ score[:-lag])
    n, k = len(rows), rows.shape[1]
    return Fit(slope, math.sqrt(total * n / (n - k)), n - k, n)


def fit(table: Array) -> Fit:
    """The slope on the signal: clustered for hourly observations, Newey-West for daily ones.

    Args:
        table: Sessions by slots by columns. A daily table has one slot.

    Returns:
        The fit.
    """
    rows, groups = whole(table)
    return newey_west(rows) if table.shape[1] == 1 else clustered(rows, groups)


def sign_rule(table: Array, cost: float) -> dict[str, float]:
    """What a trade earns that holds the target in the direction of the signal.

    Args:
        table: Sessions by slots by columns.
        cost: The cost of one trade, in and out, in basis points.

    Returns:
        The mean gross and net return a trade in basis points, the t-statistic of the gross mean
        over sessions, its 95% interval (``low`` and ``high``), the share of trades that gained,
        and ``even``. That is the slope at which the trades would pay their cost: ``cost`` over
        the mean size of a traded signal, in standard deviations.
    """
    rows, groups = whole(table)
    scale = rows[:, 0].std(ddof=1)
    side = np.sign(rows[:, 0])
    rows, groups, side = rows[side != 0], groups[side != 0], side[side != 0]
    gains = side * rows[:, 1]
    mean = float(gains.mean())
    sums = np.bincount(groups, weights=gains - mean)
    error = math.sqrt(sums @ sums) / len(gains)
    half = float(stats.norm.ppf(0.975)) * error
    size = float(np.abs(rows[:, 0]).mean() / scale)
    return {"gross": mean, "net": mean - cost, "t": mean / error,
            "low": mean - half, "high": mean + half,
            "won": float((gains > 0).mean()), "trades": len(gains),
            "even": cost / size}  # fmt: skip


def shuffled(table: Array, draws: int, seed: int) -> tuple[Array, Array]:
    """The slopes and errors when each session's outcomes come from another session.

    The signal keeps its own controls, so the errors keep the cost of their overlap.

    Args:
        table: Sessions by slots by columns.
        draws: The number of random orders.
        seed: The seed.

    Returns:
        (the slopes, their errors), one for each order.
    """
    generator = np.random.default_rng(seed)
    slopes, errors = np.empty(draws), np.empty(draws)
    for k in range(draws):
        mixed = table.copy()
        mixed[:, :, 1] = table[generator.permutation(len(table)), :, 1]
        found = fit(mixed)
        slopes[k], errors[k] = found.slope, found.error
    return slopes, errors


def power(slopes: Array, errors: Array, true: float, level: float, freedom: int) -> float:
    """How often a test finds a slope that is there.

    To add a slope to the outcome moves its estimate by as much, and leaves its error alone. So
    one set of orders gives the power at each slope.

    Args:
        slopes: The slopes of the orders with no relation (:func:`shuffled`).
        errors: Their errors.
        true: The slope to add.
        level: The two-sided level of the test.
        freedom: The degrees of freedom.

    Returns:
        The share of the orders that reject a slope of zero.
    """
    bound = float(stats.t.isf(level / 2, freedom))
    return float((np.abs(slopes + true) > bound * errors).mean())


def smallest(slopes: Array, errors: Array, level: float, freedom: int) -> float:
    """The smallest positive slope that a test finds with a power of :data:`POWER`.

    Args:
        slopes: The slopes of the orders with no relation (:func:`shuffled`).
        errors: Their errors.
        level: The two-sided level of the test.
        freedom: The degrees of freedom.

    Returns:
        The slope, to a thousandth of a basis point.
    """
    low, high = 0.0, float(20 * errors.max())
    while high - low > 1e-3:
        middle = (low + high) / 2
        if power(slopes, errors, middle, level, freedom) < POWER:
            low = middle
        else:
            high = middle
    return high


def own_power(found: Fit, true: float, level: float) -> float:
    """How often a test with this fit's own error finds a slope that is there.

    :func:`shuffled` breaks the tie between the two markets' volatile days, so its errors can be
    too small. This uses the error of the real data, and takes the estimate as normal around the
    slope.

    Args:
        found: The test's fit.
        true: The slope.
        level: The two-sided level of the test.

    Returns:
        The probability that the test rejects a slope of zero.
    """
    bound = float(stats.t.isf(level / 2, found.freedom))
    size = true / found.error
    return float(stats.norm.sf(bound - size) + stats.norm.cdf(-bound - size))


def own_smallest(found: Fit, level: float) -> float:
    """The smallest slope that :func:`own_power` finds with a power of :data:`POWER`.

    Args:
        found: The test's fit.
        level: The two-sided level of the test.

    Returns:
        The slope. It leaves out the chance to reject on the wrong side, which is under 0.001.
    """
    bound = float(stats.t.isf(level / 2, found.freedom))
    return (bound + float(stats.norm.isf(1 - POWER))) * found.error


def lag_curve(lead: Array, target: Array, step: int, reach: int) -> list[dict[str, float]]:
    """The correlation of two markets' short moves, at each lag between them.

    Args:
        lead: One market's prices, sessions by minutes.
        target: The other's, for the same sessions.
        step: The length of a move, and of a step of the lag, in minutes.
        reach: The largest lag, in minutes.

    Returns:
        One row a lag: ``lag``, the minutes by which the target's move comes after the lead's;
        ``r``, the correlation; ``count``, the pairs; and ``error``, its standard error when the
        true value is zero, from the sums of each session.
    """
    first = BP * np.diff(np.log(lead[:, ::step]), axis=1)
    second = BP * np.diff(np.log(target[:, ::step]), axis=1)
    out = []
    for shift in range(-reach // step, reach // step + 1):
        width = first.shape[1] - abs(shift)
        a = first[:, max(0, -shift) :][:, :width]
        b = second[:, max(0, shift) :][:, :width]
        keep = np.isfinite(a) & np.isfinite(b)
        x = np.where(keep, a - a[keep].mean(), 0.0)
        y = np.where(keep, b - b[keep].mean(), 0.0)
        scale = math.sqrt(float((x * x).sum() * (y * y).sum()))
        sums = (x * y).sum(axis=1)
        out.append({"lag": shift * step, "r": float(sums.sum()) / scale,
                    "error": math.sqrt(float(sums @ sums)) / scale,
                    "count": int(keep.sum())})  # fmt: skip
    return out


def _products(lead: Array, target: Array, step: int) -> tuple[Array, Array]:
    """Each session's co-movement at the same time, and with the target one step first.

    Args:
        lead: One market's prices, sessions by minutes.
        target: The other's.
        step: The length of a move, in minutes.

    Returns:
        (the sums of the products of moves at the same time, those with the target first).
    """
    first = np.diff(np.log(lead[:, ::step]), axis=1)
    second = np.diff(np.log(target[:, ::step]), axis=1)
    return np.nansum(first * second, axis=1), np.nansum(first[:, 1:] * second[:, :-1], axis=1)


def early_share(lead: Array, control: Array, target: Array, step: int, draws: int,
                seed: int) -> dict[str, float]:  # fmt: skip
    """How much of a target's common movement comes one step early, against a control.

    Args:
        lead: The index's prices, sessions by minutes.
        control: The target's own prices at the index's trades (:func:`sampled`).
        target: The target's prices.
        step: The length of a move, in minutes.
        draws: The bootstrap's draws of whole sessions.
        seed: Its seed.

    Returns:
        ``share``, the co-movement with the target one step first over that at the same time;
        ``control``, the same for the control; and ``low`` and ``high``, the 95% interval of
        ``share`` less ``control``.
    """
    sums = np.column_stack([*_products(lead, target, step), *_products(control, target, step)])
    picks = np.random.default_rng(seed).integers(0, len(sums), (draws, len(sums)))
    drawn = np.array([sums[pick].sum(axis=0) for pick in picks])
    gaps = drawn[:, 1] / drawn[:, 0] - drawn[:, 3] / drawn[:, 2]
    same, early, own, own_early = sums.sum(axis=0)
    low, high = np.quantile(gaps, [0.025, 0.975])
    return {"share": float(early / same), "control": float(own_early / own),
            "low": float(low), "high": float(high)}  # fmt: skip
