"""The pure steps of the causal filter study (#3787): forecasts, losses and benchmark rules.

The design was posted on #3787 before any result. ``scripts/causal_filters_study.py`` reads the
data and runs these steps. Each array has one row a day. A value "for" day t reads only the
days before t.

- :func:`rolling_beta`: the fixed-window OLS that the filters are compared with.
- :func:`kalman_path`: the filter with its memory chosen from :data:`MEMORIES` as it goes.
- :func:`shrunk_betas`: each day's window betas, shrunk toward their mean across the stocks.
- :func:`beta_weights`: betting against beta (Frazzini & Pedersen, 2014).
- :func:`pair_weights`: a pair's spread, entered at :data:`ENTRY` and left at 0.
- :func:`net`: a portfolio's daily return after costs.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from open_familyoffice.filters import kalman, shrinkage

WINDOW = 252  # the fixed window that the tests compare with, in days
WINDOWS = (63, 126, 252, 504)  # the fixed windows that the paper reports
MEMORIES = (252, 21, 63, 126, 504, 1008)  # the filter's choices; the first is the default
BURN = 504  # the days that a series needs before any model of it is scored
ENTRY = 2.0  # the spread's standard deviations at which a pair is entered
COST = 0.0002  # the cost of each dollar traded
BORROW = 0.0025 / 252  # the cost of a dollar sold short, a day
GROSS = 1.5  # the most that a volatility-managed fund holds
MONTH = 22  # the fixed window of the variance, in days


def _lagged_sum(values: np.ndarray, window: int) -> np.ndarray:
    """The sum of the ``window`` rows before each row, NaN where there are fewer.

    Args:
        values: One row a day.
        window: The rows.

    Returns:
        The sums, in the shape of ``values``.
    """
    total = np.vstack([np.zeros((1, values.shape[1])), np.cumsum(values, axis=0)])
    out = np.full(values.shape, np.nan)
    out[window:] = total[window:-1] - total[:-window][: len(values) - window]
    return out


def rolling_beta(y: np.ndarray, x: np.ndarray, window: int) -> dict[str, np.ndarray]:
    """OLS of each ``y`` on its ``x`` and a constant, over the ``window`` days before each day.

    Args:
        y: T by N, NaN before a series starts.
        x: T by N.
        window: The days.

    Returns:
        T by N arrays: the "slope", the "intercept", the slope's variance ("error") and the
        residuals' variance ("noise"). A day with a NaN in its window has NaN.
    """
    gap = _lagged_sum((~np.isfinite(y + x)).astype(float), window)
    a, b = np.where(np.isfinite(y + x), y, 0.0), np.where(np.isfinite(y + x), x, 0.0)
    my, mx = _lagged_sum(a, window) / window, _lagged_sum(b, window) / window
    sxx = _lagged_sum(b * b, window) - window * mx * mx
    sxy = _lagged_sum(a * b, window) - window * mx * my
    syy = _lagged_sum(a * a, window) - window * my * my
    ok = gap == 0
    slope = np.divide(sxy, sxx, out=np.full(y.shape, np.nan), where=ok)
    noise = (syy - slope * sxy) / (window - 2)
    return {"slope": slope, "intercept": my - slope * mx, "error": noise / sxx, "noise": noise}


def kalman_path(y: np.ndarray, x: np.ndarray, prior: float,
                drift_intercept: bool) -> tuple[kalman.Path, np.ndarray]:  # fmt: skip
    """The filter of ``y`` on a constant and ``x``, its memory chosen by past likelihood.

    Args:
        y: T by N.
        x: T by N, centred by the caller when its level is far from 0.
        prior: The slope's prior mean. The prior weighs as much as one observation.
        drift_intercept: Whether the constant drifts too, as a spread's mean does.

    Returns:
        The filter's outputs, and the place in :data:`MEMORIES` of each day's choice. The mean
        square of ``x`` is read over each series' first :data:`WINDOW` days, before any day
        that is scored.
    """
    n = y.shape[1]
    moment = np.ones((n, 2))
    for j in range(n):
        seen = x[np.isfinite(y[:, j] + x[:, j]), j][:WINDOW]
        moment[j, 1] = (seen**2).mean()
    starts = []
    for memory in MEMORIES:
        drifts = np.array([[kalman.drift(memory, m) for m in row] for row in moment])
        drifts[:, 0] *= drift_intercept
        starts.append(kalman.Kalman(np.tile([0.0, prior], (n, 1)), 1 / moment, drifts))
    return kalman.select(y, np.dstack([np.ones(x.shape), x]), starts)


def shrunk_betas(slope: np.ndarray, error: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each day's betas, shrunk toward their mean across the stocks.

    Args:
        slope: T by N.
        error: Each beta's sampling variance, T by N.

    Returns:
        The shrunk betas, and each day's mean weight on a stock's own beta.
    """
    out, weight = np.full(slope.shape, np.nan), np.full(len(slope), np.nan)
    for t in range(len(slope)):
        ok = np.isfinite(slope[t]) & (error[t] > 0)
        if ok.sum() > 1:
            pool = shrinkage.shrink(slope[t, ok], error[t, ok])
            out[t, ok], weight[t] = pool.shrunk, pool.weights.mean()
    return out, weight


def ready(y: np.ndarray) -> np.ndarray:
    """Whether a series has a value on a day and on at least :data:`BURN` days before it.

    Args:
        y: T by N.

    Returns:
        T by N booleans.
    """
    seen = np.isfinite(y)
    return np.asarray(seen & (np.cumsum(seen, axis=0) > BURN))


def ready_before(y: np.ndarray) -> np.ndarray:
    """Whether a series was :func:`ready` on the day before each day, which its close shows.

    Args:
        y: T by N.

    Returns:
        T by N booleans. The first day has none.
    """
    return np.vstack([np.zeros((1, y.shape[1]), dtype=bool), ready(y)[:-1]])


def beta_weights(beta: np.ndarray, use: np.ndarray, rebalance: np.ndarray) -> np.ndarray:
    """Betting against beta: long the low betas and short the high ones, each leg at a beta of 1.

    A stock's weight in its leg is its rank's distance from the mean rank. Each leg is divided
    by its own beta, floored at 0.1. The weights hold until the next rebalance.

    Args:
        beta: T by N, each day's betas from the days before it.
        use: T by N: the stocks that each day may hold.
        rebalance: The days whose return is the first with new weights.

    Returns:
        T by N weights, 0 before the first rebalance.
    """
    weights = np.zeros(beta.shape)
    now = np.zeros(beta.shape[1])
    for t in range(len(beta)):
        if rebalance[t] and use[t].sum() > 1:
            pick = np.flatnonzero(use[t])
            rank = np.argsort(np.argsort(beta[t, pick])).astype(float)
            z = rank.mean() - rank  # positive for a low beta
            now = np.zeros(beta.shape[1])
            for leg, sign in ((z > 0, 1.0), (z < 0, -1.0)):
                part = np.abs(z[leg]) / np.abs(z[leg]).sum()
                now[pick[leg]] = sign * part / max(0.1, float(part @ beta[t, pick[leg]]))
        weights[t] = now
    return weights


def pair_weights(z: np.ndarray, hedge: np.ndarray) -> np.ndarray:
    """A pair's positions: against the spread from :data:`ENTRY` until it crosses 0.

    Args:
        z: Each day's spread at the close, in standard deviations, or NaN.
        hedge: The hedge ratio that the spread used.

    Returns:
        T by 2: the weights held over the day after each close, the first leg then the second.
        Their absolute values sum to 1. The hedge ratio stays as it was at the entry.
    """
    out, side, held = np.zeros((len(z), 2)), 0, 0.0
    for t in range(len(z)):
        if side and not z[t] * side < 0:  # a NaN closes the position too
            side = 0
        if not side and abs(z[t]) > ENTRY:
            side, held = -int(np.sign(z[t])), hedge[t]
        out[t] = np.array([side, -side * held]) / (1 + abs(held))
    return out


def surprise(y: np.ndarray, path: kalman.Path) -> np.ndarray:
    """How far each value is from the filter's forecast, in the forecast's standard deviations.

    Args:
        y: T by N.
        path: The filter's outputs.

    Returns:
        T by N.
    """
    return np.asarray((y - path.forecast) / np.sqrt(path.scale * path.noise))


def residual(y: np.ndarray, x: np.ndarray, fit: dict[str, np.ndarray]) -> np.ndarray:
    """How far each value is from the window's line, in the residuals' standard deviations.

    Args:
        y: T by N.
        x: T by N.
        fit: The window's fit (:func:`rolling_beta`).

    Returns:
        T by N.
    """
    return np.asarray((y - fit["intercept"] - fit["slope"] * x) / np.sqrt(fit["noise"]))


def net(weights: np.ndarray, returns: np.ndarray, cost: float = COST,
        borrow: float = BORROW) -> np.ndarray:  # fmt: skip
    """A portfolio's daily return after the cost of its trades and its shorts.

    Args:
        weights: T by N: the weights held over each day.
        returns: T by N: each day's return over bills. A NaN counts as 0.
        cost: The cost of each dollar traded.
        borrow: The cost of each dollar short, a day.

    Returns:
        Each day's return. The trades of a day are charged to it.
    """
    traded = np.abs(np.diff(weights, axis=0, prepend=np.zeros((1, weights.shape[1])))).sum(axis=1)
    short = -np.minimum(weights, 0).sum(axis=1)
    return (weights * np.nan_to_num(returns)).sum(axis=1) - cost * traded - borrow * short


def variance_weights(forecast: np.ndarray, past: np.ndarray) -> np.ndarray:
    """A volatility-managed fund's weights: its mean past variance over its forecast.

    Args:
        forecast: T by N: each day's variance forecast, made the day before.
        past: T by N: the mean of all the variances before each day.

    Returns:
        T by N weights from 0 to :data:`GROSS`. A fund with no forecast has 0.
    """
    ratio = np.divide(past, forecast, out=np.zeros(past.shape), where=np.isfinite(forecast))
    return np.minimum(GROSS, np.nan_to_num(ratio))


def goal_forecasts(rows: Sequence[tuple[str, str, str, str, float]],
                   least: int, fixed: float | None = None) -> dict[str, list]:  # fmt: skip
    """Forecast each match's goal difference from the season's table, raw and shrunk.

    A team's rating is its mean goal difference a match this season. The forecast is the home
    team's rating less the away team's, plus the division's mean home goal difference so far.
    The shrunk ratings move toward 0, the mean of any table.

    Args:
        rows: One division's matches in date order: season, date, home, away and the home
            team's goal difference.
        least: The matches that both teams need this season.
        fixed: Matches of a fixed prior weight, in place of the estimated one, or None.

    Returns:
        Lists with one value a match forecast: "date", "played" (the fewer of the two teams'
        matches), "raw" and "shrunk" (each forecast's squared error) and "prior" (the matches
        that the shrinkage is worth, or None when it moves every team to 0).
    """
    out: dict[str, list] = {k: [] for k in ("date", "played", "raw", "shrunk", "prior")}
    table: dict[str, list[float]] = {}
    season, seen, i = "", [], 0
    while i < len(rows):
        if rows[i][0] != season:
            season, table = rows[i][0], {}
        day = [r for r in rows[i : i + 60] if r[:2] == rows[i][:2]]
        i += len(day)
        if len(seen) > BURN and table:
            home_edge, noise = float(np.mean(seen)), float(np.var(seen))
            names = list(table)
            raw = {k: float(np.mean(v)) for k, v in table.items()}
            pool = shrinkage.shrink([raw[k] for k in names],
                                    [noise / len(table[k]) for k in names], mean=0.0)  # fmt: skip
            shrunk = dict(zip(names, pool.shrunk.tolist(), strict=True))
            if fixed is not None:
                shrunk = {k: raw[k] * len(v) / (len(v) + fixed) for k, v in table.items()}
            for _, date, home, away, goals in day:
                played = min(len(table.get(home, [])), len(table.get(away, [])))
                if played < least:
                    continue
                out["date"].append(date)
                out["played"].append(played)
                out["prior"].append(noise / pool.spread if pool.spread > 0 else None)
                for name, rating in (("raw", raw), ("shrunk", shrunk)):
                    error = goals - home_edge - rating[home] + rating[away]
                    out[name].append(error * error)
        for _, _, home, away, goals in day:
            table.setdefault(home, []).append(goals)
            table.setdefault(away, []).append(-goals)
            seen.append(goals)
    return out
