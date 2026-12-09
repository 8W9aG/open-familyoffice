"""The pure measures of the paper on the strategy ``crypto-vol-managed-hourly`` (#2404).

``scripts/cryptovol_hourly_experiments.py`` runs the harness and gives these functions its
hourly returns and closes. Each function reads plain lists, so the tests can check it on
small series. The measures that the family's other papers also use are in ``cryptovol_model``
and ``cryptovol_trend_model``.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

import numpy as np
from cryptovol_model import rank_correlation

HOURS = 8760.0  # crypto trades every hour, so a year has 365 × 24 hourly periods
DAYS = 365.0  # and 365 daily periods
QUARTER_HOURS = 2160  # 90 days of hourly bars, the horizon of the quarterly forecast
FLOOR = 1e-12  # a variance under this is a run of equal closes, which no loss can score


def day_end(time: str) -> str:
    """The UTC midnight that ends the day of a period that ends at ``time``.

    The harness stamps each period with its end. So a daily bar stamped at midnight holds the
    day before, and an hour that ends at midnight is that day's last hour.

    Args:
        time: The period's end, an ISO 8601 time in UTC.

    Returns:
        The midnight's date, as "YYYY-MM-DD".
    """
    end = datetime.fromisoformat(time)
    if (end.hour, end.minute, end.second, end.microsecond) != (0, 0, 0, 0):
        end += timedelta(days=1)
    return end.date().isoformat()


def to_days(times: Sequence[str], returns: Sequence[float]) -> tuple[list[str], list[float]]:
    """Compound hourly returns into the returns of UTC days, stamped as the harness does.

    Args:
        times: The hours' end times, ISO 8601 in UTC and in order.
        returns: The hourly returns.

    Returns:
        Each day, as the "YYYY-MM-DD" of the midnight that ends it (:func:`day_end`), and its
        compound return.
    """
    days: list[str] = []
    growth: list[float] = []
    for t, r in zip(times, returns, strict=True):
        day = day_end(t)
        if days and days[-1] == day:
            growth[-1] *= 1 + r
        else:
            days.append(day)
            growth.append(1 + r)
    return days, [g - 1 for g in growth]


def day_closes(times: Sequence[str], closes: Sequence[float | None]) -> dict[str, float]:
    """The last close of each UTC day, stamped as the harness stamps a daily bar.

    Args:
        times: The hours' end times, ISO 8601 in UTC and in order.
        closes: The close at each hour, or None where the coin has no bar.

    Returns:
        Each day, as "YYYY-MM-DD", and its last close.
    """
    out: dict[str, float] = {}
    for t, c in zip(times, closes, strict=True):
        if c is not None:
            out[day_end(t)] = c
    return out


def _variance(returns: Sequence[float], per_year: float) -> float:
    """The yearly variance of the returns, as the rule's sample standard deviation gives it.

    Args:
        returns: At least two returns.
        per_year: The periods in a year.

    Returns:
        The variance.
    """
    return statistics.variance(returns) * per_year


def forecast_rows(times: Sequence[str], closes: Sequence[float | None], *, hours: int,
                  days: int, step: int) -> list[dict[str, Any]]:  # fmt: skip
    """Two forecasts of the next week's and the next quarter's variance, and what came.

    At every ``step``-th hour, the hourly forecast is the yearly variance of the last
    ``hours`` hourly returns, as the hourly rule reads it. The daily forecast is the yearly
    variance of the last ``days`` daily returns, from the closes of the days before. That is
    what the quarterly rule reads. The proxies of the true variance are the sums of squared
    hourly returns over the next 168 hours and the next :data:`QUARTER_HOURS` hours, made
    yearly (Patton, 2011).

    Args:
        times: The hours' ISO 8601 times, in UTC and in order.
        closes: The coin's close at each hour, or None where it has no bar.
        hours: The hourly window.
        days: The daily window.
        step: The hours between two forecasts.

    Returns:
        A row for each forecast time with full windows and a full next week. The quarter's
        proxy is None when fewer than :data:`QUARTER_HOURS` hours follow.
    """
    have = [(t, c) for t, c in zip(times, closes, strict=True) if c is not None]
    stamps = [t for t, _ in have]
    hourly = [b / a - 1 for (_, a), (_, b) in zip(have[:-1], have[1:], strict=True)]
    dated = day_closes(stamps, [c for _, c in have])
    names = sorted(dated)
    level = [dated[d] for d in names]
    daily = [b / a - 1 for a, b in zip(level[:-1], level[1:], strict=True)]
    index = {d: i for i, d in enumerate(names)}  # the return into day k is daily[k - 1]
    rows = []
    # hourly[i - 1] is the return into hour i, so the rule at hour i reads hourly[i - hours:i].
    for i in range(hours, len(hourly) - 168 + 1, step):
        # The last day that is complete at hour i: the day that ends at hour i, or the day
        # before the one that hour i is in.
        done = index[day_end(stamps[i])] - (0 if stamps[i][11:19] == "00:00:00" else 1)
        if done < days:  # the forecast needs ``days`` returns into the complete days
            continue
        week = hourly[i : i + 168]
        quarter = hourly[i : i + QUARTER_HOURS]
        rows.append({
            "time": stamps[i],
            "hourly": _variance(hourly[i - hours : i], HOURS),
            "daily": _variance(daily[done - days : done], DAYS),
            "week": math.fsum(r * r for r in week) * HOURS / 168,
            "quarter": (math.fsum(r * r for r in quarter) * HOURS / QUARTER_HOURS
                        if len(quarter) == QUARTER_HOURS else None),
        })  # fmt: skip
    return rows


def qlike(proxy: float, forecast: float) -> float:
    """Patton's (2011) QLIKE loss of a variance forecast, which is 0 for a perfect one.

    Args:
        proxy: The proxy of the true variance.
        forecast: The forecast.

    Returns:
        proxy/forecast − log(proxy/forecast) − 1.
    """
    ratio = proxy / forecast
    return ratio - math.log(ratio) - 1


def _nw_mean(xs: np.ndarray, lags: int) -> tuple[float, float]:
    """The mean of a series and its Newey–West standard error.

    Args:
        xs: The series.
        lags: The Bartlett lags.

    Returns:
        The mean and its standard error.
    """
    e = xs - xs.mean()
    var = float(e @ e) / len(e)
    for lag in range(1, lags + 1):
        var += 2 * (1 - lag / (lags + 1)) * float(e[lag:] @ e[:-lag]) / len(e)
    return float(xs.mean()), math.sqrt(var / len(e))


def compare(rows: Sequence[Mapping[str, Any]], target: str, lags: int) -> dict[str, Any]:
    """Score the hourly and the daily forecast against one proxy.

    Args:
        rows: The forecasts (:func:`forecast_rows`).
        target: The proxy's key, "week" or "quarter".
        lags: The Newey–West lags of the loss gap, at least the overlap of the proxies.

    Returns:
        The rows scored, and for each forecast its mean QLIKE and MSE losses and the R² of the
        log proxy on the log forecast (Mincer and Zarnowitz). Then the mean QLIKE gap, hourly
        less daily, with its standard error and t-statistic (Diebold and Mariano), and the
        share of rows where the hourly forecast has the smaller loss.
    """
    used = [r for r in rows if r[target] is not None
            and min(r[target], r["hourly"], r["daily"]) > FLOOR]  # fmt: skip
    proxy = np.array([r[target] for r in used])
    out: dict[str, Any] = {"target": target, "n": len(used)}
    loss = {}
    for name in ("hourly", "daily"):
        f = np.array([r[name] for r in used])
        loss[name] = np.array([qlike(p, x) for p, x in zip(proxy, f, strict=True)])
        x = np.log(f)
        slope, intercept = np.polyfit(x, np.log(proxy), 1)
        fit = intercept + slope * x
        resid = np.log(proxy) - fit
        total = np.log(proxy) - np.log(proxy).mean()
        out[name] = {"qlike": float(loss[name].mean()), "mse": float(((proxy - f) ** 2).mean()),
                     "r2": 1 - float(resid @ resid) / float(total @ total),
                     "slope": float(slope)}  # fmt: skip
    gap, se = _nw_mean(loss["hourly"] - loss["daily"], lags)
    out |= {"gap": gap, "gap_se": se, "gap_t": gap / se,
            "hourly_wins": float((loss["hourly"] < loss["daily"]).mean())}  # fmt: skip
    return out


def variance_ratios(times: Sequence[str], closes: Sequence[float | None],
                    ) -> list[dict[str, Any]]:  # fmt: skip
    """Each year's volatility from daily returns and from hourly returns.

    With no noise between hours, the two are equal on average. A daily volatility below the
    hourly one means that hourly returns tend to reverse, as a bid-ask bounce makes them.

    Args:
        times: The hours' ISO 8601 times, in UTC and in order.
        closes: The coin's close at each hour, or None where it has no bar.

    Returns:
        A row for each year with at least 30 days: the two yearly volatilities and their ratio.
    """
    have = [(t, c) for t, c in zip(times, closes, strict=True) if c is not None]
    out = []
    for year in sorted({t[:4] for t, _ in have}):
        part = [(t, c) for t, c in have if t[:4] == year]
        dated = day_closes([t for t, _ in part], [c for _, c in part])
        level = [dated[d] for d in sorted(dated)]
        if len(level) < 31:
            continue
        hourly = [b / a - 1 for (_, a), (_, b) in zip(part[:-1], part[1:], strict=True)]
        daily = [b / a - 1 for a, b in zip(level[:-1], level[1:], strict=True)]
        hv = statistics.stdev(hourly) * math.sqrt(HOURS)
        dv = statistics.stdev(daily) * math.sqrt(DAYS)
        out.append({"year": year, "hourly_vol": hv, "daily_vol": dv, "ratio": dv / hv})
    return out


def week_rows(times: Sequence[str], book: Sequence[float], exposure: Sequence[float],
              hours: int) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each ISO week: the book's trailing volatility, then its next week.

    The book is the rule's weights before the volatility target scales them, so its trailing
    volatility is what the target reads at the week's first hour.

    Args:
        times: The hours' ISO 8601 times, in UTC and in order.
        book: The book's hourly returns before the target, on the same hours.
        exposure: The rule's gross exposure at each hour.
        hours: The trailing window, in hours.

    Returns:
        A row for each week with a full trailing window and at least 2 hours, with the keys
        that ``cryptovol_model.tertiles`` reads.
    """
    rows = []
    starts = [i for i, t in enumerate(times)
              if i == 0 or datetime.fromisoformat(t).isocalendar()[:2]
              != datetime.fromisoformat(times[i - 1]).isocalendar()[:2]]  # fmt: skip
    for a, b in zip(starts, [*starts[1:], len(times)], strict=True):
        if a < hours or b - a < 2:
            continue
        rows.append({
            "week": times[a][:10],
            "prior_vol": statistics.stdev(book[a - hours : a]) * math.sqrt(HOURS),
            "next_vol": statistics.stdev(book[a:b]) * math.sqrt(HOURS),
            "next_return": math.prod(1 + r for r in book[a:b]) - 1,
            "exposure": exposure[a],
        })  # fmt: skip
    return rows


def week_ranks(rows: Sequence[Mapping[str, Any]]) -> dict[str, float]:
    """How the book's trailing volatility ranks with its next week's volatility and return.

    Args:
        rows: The weeks (:func:`week_rows`).

    Returns:
        The two rank correlations.
    """
    prior = [r["prior_vol"] for r in rows]
    nxt = {k: [r[k] for r in rows] for k in ("next_vol", "next_return")}
    return {f"rank_prior_{k}": rank_correlation(prior, v) for k, v in nxt.items()}


def by_year(days: Sequence[str], runs: Mapping[str, Sequence[float]]) -> list[dict[str, Any]]:
    """Each calendar year's compound return and yearly volatility, for each run.

    Args:
        days: The days, as "YYYY-MM-DD".
        runs: Each run's daily returns on those days.

    Returns:
        A row for each year, with the number of days and, for each run, its return and
        volatility.
    """
    out = []
    for year in sorted({d[:4] for d in days}):
        keep = [i for i, d in enumerate(days) if d[:4] == year]
        row: dict[str, Any] = {"year": year, "days": len(keep)}
        for name, rs in runs.items():
            part = [rs[i] for i in keep]
            row[name] = {"return": math.prod(1 + r for r in part) - 1,
                         "volatility": (statistics.stdev(part) * math.sqrt(DAYS)
                                        if len(part) > 1 else math.nan)}  # fmt: skip
        out.append(row)
    return out
