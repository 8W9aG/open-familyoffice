"""The measures of the paper on Filecoin's overnight move and the next US session (#1542).

A night runs from the NYSE close on one session to 09:00 New York time on the next. A coin's
overnight return is its move over that night, from Coinbase hourly bars, which start on the
hour: the bar that starts an hour before a moment closes at that moment. The outcome is SPY's
next session, from its open to its close. :mod:`fil_overnight_experiments` reads the bars and
writes the results; this module holds only the measures, so that the tests can reach them.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

import numpy as np
import statsmodels.api as sm
from scipy import stats

from open_familyoffice.market_calendar import CLOSE, moment
from open_familyoffice.nyse_calendar import ET
from open_familyoffice.store import Bar

SIGNAL_AT = time(9)  # the last bar edge before the 09:30 open, in New York time
HOUR = timedelta(hours=1)
FALLBACK = 3  # how many hours before a moment a coin's last close may be, at most
GATE = 0.05  # the issue's gate on |overnight move|, fixed before the test
THRESHOLDS = (0.03, 0.05, 0.07, 0.10)  # the descriptive curve; only 5% is tested
BIG_DAY = 0.015  # a big SPY session: |open to close| above 1.5%
LAGS = 5  # the Newey–West lags of every HAC error
VOL_WINDOW = 252  # the nights of a coin's trailing overnight volatility
VOL_MIN = 60  # the fewest past nights that give a volatility
DECILES = 10


@dataclass(frozen=True)
class Session:
    """One NYSE session of SPY.

    Attributes:
        day: The session's day.
        close_at: The moment of its close, 16:00 New York time or an early close, in UTC.
        open_close: SPY's return from the open to the close.
        close_close: SPY's return from the last session's close to this one's, with dividends.
    """

    day: date
    close_at: datetime
    open_close: float
    close_close: float | None

    @property
    def gap(self) -> float | None:
        """SPY's return from the last session's close to this session's open.

        Returns:
            The return, or None for the first session.
        """
        if self.close_close is None:
            return None
        return (1 + self.close_close) / (1 + self.open_close) - 1


@dataclass(frozen=True)
class Night:
    """The night before one session.

    Attributes:
        day: The session after the night.
        start: The last session's close, in UTC.
        end: 09:00 New York time on ``day``, in UTC.
        weekend: Whether the night spans a weekend or a holiday.
    """

    day: date
    start: datetime
    end: datetime
    weekend: bool


def sessions(spy: Sequence[Bar], early: Mapping[date, time]) -> list[Session]:
    """SPY's sessions from its daily bars, each with its close and its returns.

    Args:
        spy: SPY's daily bars from Yahoo, each at midnight New York time, oldest first.
        early: The close of each early-close day, in New York time.

    Returns:
        The sessions, oldest first.
    """
    out: list[Session] = []
    last_adj = None
    for b in spy:
        day = datetime.fromisoformat(b.time).astimezone(ET).date()
        adj = b.values["Adj Close"]
        cc = None if last_adj is None else adj / last_adj - 1
        oc = b.values["Close"] / b.values["Open"] - 1
        out.append(Session(day, moment(day, early.get(day, CLOSE)).astimezone(UTC), oc, cc))
        last_adj = adj
    return out


def nights(found: Sequence[Session]) -> list[Night]:
    """The night before each session but the first.

    Args:
        found: The sessions, oldest first.

    Returns:
        The nights, oldest first.
    """
    return [Night(cur.day, prev.close_at, moment(cur.day, SIGNAL_AT).astimezone(UTC),
                  (cur.day - prev.day).days > 1)
            for prev, cur in zip(found, found[1:], strict=False)]  # fmt: skip


def closes(bars: Sequence[Bar]) -> dict[datetime, float]:
    """Each hourly bar's close, by the moment it closes.

    Args:
        bars: The hourly bars, each stamped at its start.

    Returns:
        The closes, by the end of each bar, in UTC.
    """
    return {datetime.fromisoformat(b.time).astimezone(UTC) + HOUR: b.values["Close"] for b in bars}


def price_at(found: Mapping[datetime, float], at: datetime) -> float | None:
    """The last close at or before a moment, no more than FALLBACK hours before it.

    Args:
        found: The closes, by the moment each bar closes (:func:`closes`).
        at: The moment.

    Returns:
        The price, or None when no bar closes in the window.
    """
    for k in range(FALLBACK + 1):
        price = found.get(at - k * HOUR)
        if price is not None:
            return price
    return None


def overnight(found: Mapping[datetime, float], all_nights: Sequence[Night]) -> dict[date, float]:
    """A coin's return over each night that has a price at both ends.

    Args:
        found: The coin's closes (:func:`closes`).
        all_nights: The nights.

    Returns:
        The return by the session after each night.
    """
    out = {}
    for n in all_nights:
        a, b = price_at(found, n.start), price_at(found, n.end)
        if a and b:
            out[n.day] = b / a - 1
    return out


def hac(y: Sequence[float], columns: Mapping[str, Sequence[float]]) -> dict[str, Any]:
    """An OLS fit with a constant and Newey–West errors of LAGS lags.

    Args:
        y: The outcome.
        columns: Each regressor, as long as ``y``.

    Returns:
        The observations, the R², and each term's coefficient, t-value and p-value. The
        constant is ``const``.
    """
    names = list(columns)
    x = sm.add_constant(np.column_stack([columns[k] for k in names]), has_constant="add")
    fit = sm.OLS(np.asarray(y, dtype=float), x).fit(cov_type="HAC", cov_kwds={"maxlags": LAGS})
    terms = ["const", *names]
    return {"n": len(y), "r2": float(fit.rsquared),
            **{k: {"coef": float(fit.params[i]), "t": float(fit.tvalues[i]),
                   "p": float(fit.pvalues[i])} for i, k in enumerate(terms)}}  # fmt: skip


def mean_test(values: Sequence[float]) -> dict[str, float]:
    """The mean of a series, with its Newey–West t-value and two-sided p-value.

    Args:
        values: The series, at least 2 values.

    Returns:
        ``n``, ``mean``, ``t`` and ``p``. The t and p are NaN for a series with no spread.
    """
    n = len(values)
    mean = statistics.fmean(values)
    if n < 2 or statistics.pstdev(values) == 0:
        return {"n": n, "mean": mean, "t": math.nan, "p": math.nan}
    fit = sm.OLS(np.asarray(values, dtype=float), np.ones(n)).fit(
        cov_type="HAC", cov_kwds={"maxlags": min(LAGS, n - 1)})  # fmt: skip
    return {"n": n, "mean": mean, "t": float(fit.tvalues[0]), "p": float(fit.pvalues[0])}


def sign(v: float) -> int:
    """The sign of a number: 1, -1, or 0 for zero.

    Args:
        v: The number.

    Returns:
        The sign.
    """
    return (v > 0) - (v < 0)


def gated(x: Sequence[float], y: Sequence[float], gate: float) -> dict[str, Any]:
    """The gate's test: SPY's session after nights whose |move| is at least ``gate``.

    The signed return is sign(x)·y, what a trade in the move's direction earns at the open.

    Args:
        x: The coin's overnight returns.
        y: SPY's next sessions, on the same nights.
        gate: The gate.

    Returns:
        The signed return's test on gated nights, the mean session after up, down and other
        nights, Welch's tests of up and of down against other, and the hit rate: the share
        of gated nights whose session moved in the move's direction.
    """
    up = [b for a, b in zip(x, y, strict=True) if a >= gate]
    down = [b for a, b in zip(x, y, strict=True) if a <= -gate]
    other = [b for a, b in zip(x, y, strict=True) if abs(a) < gate]
    signed = [sign(a) * b for a, b in zip(x, y, strict=True) if abs(a) >= gate]
    out: dict[str, Any] = {"gate": gate, "nights": len(x), "up": len(up), "down": len(down),
                           "signed": mean_test(signed) if len(signed) > 1 else None,
                           "hit": sum(s > 0 for s in signed) / len(signed) if signed else None,
                           "other_mean": statistics.fmean(other) if other else None}  # fmt: skip
    for name, group in (("up", up), ("down", down)):
        out[f"{name}_mean"] = statistics.fmean(group) if group else None
        welch = stats.ttest_ind(group, other, equal_var=False) if len(group) > 1 else None
        out[f"{name}_t"] = float(welch.statistic) if welch else None
        out[f"{name}_p"] = float(welch.pvalue) if welch else None
    return out


def deciles(x: Sequence[float], y: Sequence[float]) -> list[dict[str, Any]]:
    """The nights in ten groups by the coin's move, low to high.

    Args:
        x: The coin's overnight returns.
        y: SPY's next sessions.

    Returns:
        For each group: its nights, the mean move, SPY's mean session, and the share of
        sessions that rose.
    """
    order = np.argsort(np.asarray(x), kind="stable")
    out = []
    for k, part in enumerate(np.array_split(order, DECILES)):
        ys = [y[i] for i in part]
        out.append({"decile": k + 1, "nights": len(part),
                    "x": statistics.fmean(x[i] for i in part), "y": statistics.fmean(ys),
                    "rose": sum(v > 0 for v in ys) / len(ys)})  # fmt: skip
    return out


def big_days(x: Sequence[float], y: Sequence[float], gate: float) -> dict[str, Any]:
    """How often a big SPY session follows a gated night, against other nights.

    Args:
        x: The coin's overnight returns.
        y: SPY's next sessions.
        gate: The gate.

    Returns:
        The 2×2 counts, the two shares, and Fisher's exact two-sided p-value.
    """
    table = [[0, 0], [0, 0]]  # rows: gated, other; columns: big, not big
    for a, b in zip(x, y, strict=True):
        table[0 if abs(a) >= gate else 1][0 if abs(b) > BIG_DAY else 1] += 1
    shares = [row[0] / sum(row) if sum(row) else None for row in table]
    return {"table": table, "gated_share": shares[0], "other_share": shares[1],
            "p": float(stats.fisher_exact(table).pvalue)}  # fmt: skip


def trailing_vol(x: Sequence[float]) -> list[float | None]:
    """Each night's trailing standard deviation of the coin's overnight returns.

    Args:
        x: The overnight returns, oldest first.

    Returns:
        For each night, the standard deviation of up to VOL_WINDOW nights before it, or
        None when fewer than VOL_MIN come before it.
    """
    return [statistics.stdev(x[max(0, i - VOL_WINDOW) : i]) if i >= VOL_MIN else None
            for i in range(len(x))]  # fmt: skip


def vol_multiple(x: Sequence[float], gate: float = GATE) -> float:
    """The gate as a multiple of the coin's trailing volatility: the median of gate / σ.

    Args:
        x: The coin's overnight returns, oldest first.
        gate: The gate.

    Returns:
        The median multiple over the nights with a volatility.
    """
    return statistics.median(gate / s for s in trailing_vol(x) if s)


def vol_gated(x: Sequence[float], y: Sequence[float], k: float) -> dict[str, Any]:
    """The gate's test with each night's gate at k times the coin's trailing volatility.

    Args:
        x: The coin's overnight returns, oldest first.
        y: SPY's next sessions.
        k: The multiple.

    Returns:
        :func:`gated` on the nights with a volatility, with each move divided by its gate,
        so a scaled move of 1 is on the gate.
    """
    pairs = [(a / (k * s), b) for a, b, s in zip(x, y, trailing_vol(x), strict=True) if s]
    return gated([p[0] for p in pairs], [p[1] for p in pairs], 1.0) | {"k": k}


def signed_series(x: Mapping[date, float], y: Mapping[date, float], days: Sequence[date],
                  gate: float) -> list[float]:  # fmt: skip
    """A coin's signed return on every day: sign(x)·y when the night passes the gate, else 0.

    Args:
        x: The coin's overnight returns, by day.
        y: SPY's sessions, by day.
        days: The days.
        gate: The gate.

    Returns:
        The returns, one a day. A day with no move for the coin is 0: no position.
    """
    return [sign(x[d]) * y[d] if d in x and abs(x[d]) >= gate else 0.0 for d in days]


def holm(p: Sequence[float]) -> list[float]:
    """Holm's step-down adjusted p-values, which control the family-wise error rate.

    Args:
        p: The family's p-values.

    Returns:
        The adjusted p-values, in the order given.
    """
    m = len(p)
    order = sorted(range(m), key=lambda i: p[i])
    out = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        out[i] = running
    return out


def rank(values: Mapping[str, float], key: str) -> int:
    """A member's rank in a family, 1 for the largest value.

    Args:
        values: Each member's value.
        key: The member.

    Returns:
        The rank.
    """
    return 1 + sum(v > values[key] for v in values.values())
