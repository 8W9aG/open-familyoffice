"""The measures of the event study: the hedges, the returns around an event, and the tests (#3729).

Every function here is pure: it takes arrays and reads no file. The rules are the ones posted on
#3729 before any return was read. ``t`` is always an entry session, and every hedge at ``t`` is
fitted on the sessions before ``t``.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats.haircut import t_quantile, t_tail

WINDOW, LEAST = 252, 126  # the sessions of a hedge's fit, and the fewest that give one
LEVEL = 0.05  # 1 less the intervals' coverage
Array = np.ndarray


@dataclass(frozen=True)
class Panel:
    """Daily prices on one set of sessions: the stocks, then the market, then the sector funds.

    Prices are adjusted for splits and dividends, so a ratio of two is a total return. A session
    with no price is NaN. Each array has a row for a session and a column for a name.

    Attributes:
        names: The columns' tickers.
        days: The rows' sessions.
        open: The opens.
        close: The closes.
        high: The highs.
        low: The lows.
        volume: The volumes.
        market: The market's column. The stocks are the columns before it.
    """

    names: tuple[str, ...]
    days: tuple[date, ...]
    open: Array
    close: Array
    high: Array
    low: Array
    volume: Array
    market: int

    @classmethod
    def of(cls, names: Sequence[str], bars: Sequence[Mapping[str, Mapping[str, float]]],
           market: str, stocks: int) -> Panel:  # fmt: skip
        """A panel from each name's bars, on the market's sessions.

        Args:
            names: The names: the stocks, the market, then the sector funds.
            bars: Each name's values by date, YYYY-MM-DD.
            market: The market's name.
            stocks: How many of the names are stocks.

        Returns:
            The panel.
        """
        days = sorted(bars[stocks])
        shape = (len(days), len(names))
        got = {f: np.full(shape, np.nan) for f in ("Open", "Close", "High", "Low", "Volume")}
        for n, series in enumerate(bars):
            for t, day in enumerate(days):
                values = series.get(day)
                if not values or not values.get("Close") or not values.get("Open"):
                    continue
                factor = values.get("Adj Close", values["Close"]) / values["Close"]
                for field, array in got.items():
                    raw = values.get(field, math.nan)
                    array[t, n] = raw if field == "Volume" else raw * factor
        return cls(tuple(names), tuple(date.fromisoformat(d) for d in days), got["Open"],
                   got["Close"], got["High"], got["Low"], got["Volume"],
                   list(names).index(market))  # fmt: skip

    @property
    def stocks(self) -> range:
        """The stocks' columns.

        Returns:
            The columns before the market's.
        """
        return range(self.market)

    def returns(self) -> Array:
        """Each session's total return from the close before it.

        Returns:
            The returns. The first session has none.
        """
        out = np.full(self.close.shape, np.nan)
        out[1:] = self.close[1:] / self.close[:-1] - 1
        return out

    def held(self, sessions: int) -> Array:
        """The return from each session's open to the close of the last session held.

        Args:
            sessions: The sessions held, the entry's included.

        Returns:
            The returns, at the entry session. NaN where the prices end first.
        """
        out = np.full(self.close.shape, np.nan)
        last = len(self.days) - sessions + 1
        if last > 0:
            out[:last] = self.close[sessions - 1 :] / self.open[:last] - 1
        return out


def _past_sums(values: Array, window: int) -> Array:
    """The sum of each column over the ``window`` rows before each row.

    Args:
        values: The values, with no NaN.
        window: The number of rows.

    Returns:
        The sums. The first rows sum the rows there are.
    """
    total = np.vstack([np.zeros((1, values.shape[1])), np.cumsum(values, axis=0)])
    rows = np.arange(len(values))
    return np.asarray(total[rows] - total[np.maximum(rows - window, 0)])


def trailing(values: Array, window: int) -> tuple[Array, Array]:
    """The mean and the standard deviation of the ``window`` rows before each row.

    Args:
        values: The values, NaN where there is none.
        window: The number of rows.

    Returns:
        The means and the standard deviations. NaN unless every row of the window has a value.
    """
    known = np.isfinite(values)
    filled = np.where(known, values, 0.0)
    count = _past_sums(known.astype(float), window)
    with np.errstate(divide="ignore", invalid="ignore"):
        mean = np.where(count == window, _past_sums(filled, window) / window, np.nan)
        square = _past_sums(filled**2, window)
        variance = (square - window * mean**2) / (window - 1)
        sd = np.sqrt(np.where(variance > 0, variance, np.nan))
    return mean, sd


@dataclass(frozen=True)
class Hedges:
    """Each stock's hedge at each entry session, from the sessions before it.

    Attributes:
        constant: The fit's intercept.
        market: The weight on the market.
        sector: The weight on the sector fund.
        fund: The column of the sector fund, or -1 with no fit.
        risk: The standard deviation of the fit's daily residuals.
        alone: The stock's beta to the market, fitted alone.
        column: The market's column.
    """

    constant: Array
    market: Array
    sector: Array
    fund: Array
    risk: Array
    alone: Array
    column: int

    def unexplained(self, returns: Array) -> Array:
        """A return less its hedge's return, over the same period.

        Args:
            returns: The returns of every column, by entry session.

        Returns:
            The hedged returns. NaN with no fit. The intercept isn't taken off.
        """
        rows = np.arange(len(returns))[:, None]
        sector = returns[rows, np.maximum(self.fund, 0)]
        out = returns - self.market * returns[:, [self.column]] - self.sector * sector
        return np.where(self.fund >= 0, out, np.nan)


@dataclass(frozen=True)
class _Moments:
    """The trailing means and covariances that every fund's fit of the stocks shares."""

    own: Array  # the sessions where the stock and the market both have a return
    count: Array  # how many of them are in the window
    window: int
    mean_y: Array
    mean_m: Array
    cov_ym: Array
    var_y: Array
    var_m: Array

    @classmethod
    def of(cls, y: Array, m: Array, window: int) -> _Moments:
        """The moments of each column with the market, over the rows before each row.

        Args:
            y: The returns of every column.
            m: The market's returns, as wide as ``y``.
            window: The number of rows.

        Returns:
            The moments.
        """
        own = np.isfinite(y) & np.isfinite(m)
        count = _past_sums(own.astype(float), window)

        def mean(values: Array) -> Array:
            """The trailing mean of the values in ``own``.

            Args:
                values: The values.

            Returns:
                The means.
            """
            return np.asarray(_past_sums(np.where(own, values, 0.0), window) / count)

        my, mm = mean(y), mean(m)
        return cls(own, count, window, my, mm, mean(y * m) - my * mm,
                   mean(y * y) - my**2, mean(m * m) - mm**2)  # fmt: skip

    def fit(self, y: Array, m: Array, s: Array) -> tuple[Array, dict[str, Array]]:
        """The OLS fit of each column on the market and one fund.

        Args:
            y: The returns of every column.
            m: The market's returns, as wide as ``y``.
            s: The fund's returns, as wide as ``y``.

        Returns:
            The mean squared residual, NaN unless the fund has a return on every session in
            ``own``. Then the fit's constant, its two weights and its residual risk.
        """
        both = self.own & np.isfinite(s)
        whole = _past_sums(both.astype(float), self.window) == self.count

        def mean(values: Array) -> Array:
            """The trailing mean of the values in ``both``.

            Args:
                values: The values.

            Returns:
                The means.
            """
            return np.asarray(_past_sums(np.where(both, values, 0.0), self.window) / self.count)

        ms = mean(s)
        cov_ys, cov_ms = mean(y * s) - self.mean_y * ms, mean(m * s) - self.mean_m * ms
        var_s = mean(s * s) - ms**2
        det = self.var_m * var_s - cov_ms**2
        on_m = (self.cov_ym * var_s - cov_ys * cov_ms) / det
        on_s = (cov_ys * self.var_m - self.cov_ym * cov_ms) / det
        left = np.where(whole, self.var_y - on_m * self.cov_ym - on_s * cov_ys, np.nan)
        risk = np.sqrt(left * self.count / (self.count - 3))  # three coefficients are fitted
        constant = self.mean_y - on_m * self.mean_m - on_s * ms
        return left, {"constant": constant, "market": on_m, "sector": on_s, "risk": risk}


def hedges(panel: Panel, window: int = WINDOW, least: int = LEAST) -> Hedges:
    """Fit each stock on the market and on its best sector fund, over the sessions before each one.

    The fund is the one with the smallest residual sum of squares. Only a fund with a return on
    every session that the stock has one competes, so that the sums compare.

    Args:
        panel: The prices.
        window: The sessions of a fit.
        least: The fewest sessions with a return that give a fit.

    Returns:
        The hedges, with a row for a session and a column for each name.
    """
    y, column = panel.returns(), panel.market
    m = np.broadcast_to(y[:, [column]], y.shape)
    best, fund = np.full(y.shape, np.inf), np.full(y.shape, -1)
    out = {k: np.full(y.shape, np.nan) for k in ("constant", "market", "sector", "risk")}
    with np.errstate(divide="ignore", invalid="ignore"):
        shared = _Moments.of(y, m, window)
        enough = shared.count >= least
        alone = np.where(enough, shared.cov_ym / shared.var_m, np.nan)
        for k in range(column + 1, y.shape[1]):
            left, found = shared.fit(y, m, np.broadcast_to(y[:, [k]], y.shape))
            take = enough & (left < best) & (left > 0)
            best, fund = np.where(take, left, best), np.where(take, k, fund)
            out = {name: np.where(take, found[name], out[name]) for name in out}
    return Hedges(out["constant"], out["market"], out["sector"], fund, out["risk"], alone, column)


def likeness(returns: Array, fit: Hedges, t: int, columns: Sequence[int],
             window: int = WINDOW) -> tuple[float, int]:  # fmt: skip
    """How alike the residuals of the stocks that share an entry session are.

    Args:
        returns: The daily returns of every column.
        fit: The hedges.
        t: The entry session.
        columns: The stocks with an event that enters then.
        window: The sessions of the fit, before ``t``.

    Returns:
        The sum of the correlations over the pairs of stocks, and the number of pairs.
    """
    n = len(columns)
    if n < 2:
        return 0.0, 0
    past = returns[max(0, t - window) : t]
    cols = np.asarray(columns)
    residual = (past[:, cols] - fit.constant[t, cols] - fit.market[t, cols] * past[:, [fit.column]]
                - fit.sector[t, cols] * past[:, fit.fund[t, cols]])  # fmt: skip
    residual = np.where(np.isfinite(residual), residual, 0.0)
    residual = residual / np.sqrt((residual**2).sum(axis=0))
    gram = residual.T @ residual
    return float(np.triu(gram, 1).sum()), n * (n - 1) // 2


def clustered(values: Array, entries: Array, overlap: int) -> dict[str, float]:
    """The mean of the events' returns, with an error that allows for related events.

    The scores are summed over each entry session, so events on one day can be related in any
    way. A Bartlett kernel adds the sessions that a holding period of ``overlap`` shares.

    Args:
        values: Each event's return.
        entries: Each event's entry session.
        overlap: The sessions held.

    Returns:
        The mean, its error, the t-statistic, the two-sided p-value with one degree fewer than
        the entry days, and the 95% interval.
    """
    n, mean = len(values), float(values.mean())
    scores = np.bincount(entries - entries.min(), weights=values - mean)
    days = len(np.unique(entries))
    total = float(scores @ scores)
    for lag in range(1, overlap):
        total += 2 * (1 - lag / overlap) * float(scores[lag:] @ scores[:-lag])
    se = math.sqrt(max(total, 0.0) * days / (days - 1)) / n
    t = mean / se if se > 0 else 0.0
    wide = t_quantile(LEVEL, days - 1) * se
    return {"mean": mean, "se": se, "t": t, "p": t_tail(t, days - 1),
            "low": mean - wide, "high": mean + wide}  # fmt: skip


def standardised(scaled: Array, entries: Array, alike: float) -> dict[str, float]:
    """The test of Boehmer, Musumeci and Poulsen, adjusted as Kolari and Pynnönen adjust it.

    Kolari and Pynnönen give the factor √((1 − r̄)/(1 + (n − 1)r̄)) for n events on one day.
    Here the events fall on many days, and only those on one day are related. So n − 1 becomes
    Σ n_d(n_d − 1)/N, over the days' counts n_d. With one day, the two are the same.

    Args:
        scaled: Each event's return over its own past residual risk.
        entries: Each event's entry session.
        alike: The mean correlation r̄ of the residuals of events that share a day. A negative
            one counts as 0, so it never makes the test easier.

    Returns:
        The t-statistic and the two-sided p-value.
    """
    n, r = len(scaled), min(max(alike, 0.0), 1.0)
    sd = float(scaled.std(ddof=1))
    if sd == 0:
        return {"t": 0.0, "p": 1.0}
    counts = np.unique(entries, return_counts=True)[1].astype(float)
    shared = float((counts * (counts - 1)).sum()) / n
    factor = math.sqrt((1 - r) / (1 + shared * r))
    t = float(scaled.mean()) / (sd / math.sqrt(n)) * factor
    return {"t": t, "p": t_tail(t, len(counts) - 1)}


def tested(values: Array, scaled: Array, entries: Array, overlap: int,
           alike: float) -> dict[str, Any]:  # fmt: skip
    """Both tests of one type and holding period, and the larger p-value, which counts.

    Args:
        values: Each event's return.
        scaled: Each event's return over its own past risk.
        entries: Each event's entry session.
        overlap: The sessions held.
        alike: The mean correlation of events that share a day.

    Returns:
        The counts, the mean and its interval, both t-statistics, and ``p``.
    """
    first, second = clustered(values, entries, overlap), standardised(scaled, entries, alike)
    return {"events": len(values), "days": len(np.unique(entries)), "mean": first["mean"],
            "low": first["low"], "high": first["high"], "t": first["t"], "t_bmp": second["t"],
            "alike": alike, "hit": float((values > 0).mean()),
            "p": max(first["p"], second["p"])}  # fmt: skip
