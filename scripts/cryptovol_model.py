"""The pure measures of the paper on the strategy ``crypto-vol-managed`` (#1852).

``scripts/cryptovol_experiments.py`` runs the harness and gives these functions its daily
returns. Each function reads plain lists, so the tests can check it on small series.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from open_familyoffice.costs import cash
from open_familyoffice.evaluation.stats import metrics

ANN = 365.0  # crypto trades every day, so a year has 365 daily periods
CVAR_ALPHA = 0.05  # the left tail that the CVaR averages
DD_BLOCK = 30  # the circular-block bootstrap's block, in days, for the drawdown's SE
DD_REPS = 300  # the bootstrap's replicates
Z_TEST = 1.6449  # one-sided 5% test
Z_POWER = 0.8416  # 80% power


def risk(returns: Sequence[float], bills: Sequence[float], *, dd_se: bool = True,
         ann: float = ANN) -> dict[str, float]:  # fmt: skip
    """The run's yearly return, volatility, ratios, drawdown and tail, with standard errors.

    Args:
        returns: The daily returns.
        bills: The daily bill returns on the same days.
        dd_se: Whether to bootstrap the maximum drawdown's standard error.
        ann: The periods in a year. The default, :data:`ANN`, is for a market that trades
            every day.

    Returns:
        The measures. The ratios are yearly: the daily ratio times the root of ``ann``.
    """
    n = len(returns)
    total = math.prod(1.0 + r for r in returns) - 1.0
    a_year = (1.0 + total) ** (ann / n) - 1.0
    scale = math.sqrt(ann)
    sr, ex = metrics.sharpe(returns), cash.excess_sharpe(returns, bills)
    so = metrics.sortino(returns)
    if dd_se:
        dd = metrics.bootstrapped(metrics.max_drawdown, returns, block=DD_BLOCK, reps=DD_REPS,
                                  seed=0)  # fmt: skip
        max_dd, max_dd_se = dd.value, dd.se or 0.0
    else:
        max_dd, max_dd_se = metrics.max_drawdown(returns), 0.0
    return {
        "periods": n,
        "total": total,
        "a_year": a_year,
        "volatility": statistics.stdev(returns) * scale,
        "sharpe": sr.value * scale,
        "sharpe_se": (sr.se or 0.0) * scale,
        "excess_sharpe": ex.value * scale,
        "excess_sharpe_se": (ex.se or 0.0) * scale,
        "sortino": so.value * scale,
        "sortino_se": (so.se or 0.0) * scale,
        "max_dd": max_dd,
        "max_dd_se": max_dd_se,
        "calmar": a_year / max_dd,  # a run with no loss has no Sortino ratio, so it stops first
        "cvar": metrics.cvar(returns, CVAR_ALPHA),
    }


def quarters(times: Sequence[str]) -> list[tuple[str, int, int]]:
    """The calendar quarters of the days, each with its first and one-past-last index.

    Args:
        times: The days' ISO 8601 times, in order.

    Returns:
        ("YYYYQn", start, stop) for each quarter, in order.
    """
    out: list[tuple[str, int, int]] = []
    for i, t in enumerate(times):
        label = f"{t[:4]}Q{(int(t[5:7]) - 1) // 3 + 1}"
        if out and out[-1][0] == label:
            out[-1] = (label, out[-1][1], i + 1)
        else:
            out.append((label, i, i + 1))
    return out


def trailing_vol(returns: Sequence[float], end: int, window: int) -> float | None:
    """The yearly volatility of the ``window`` daily returns before index ``end``.

    Args:
        returns: The daily returns.
        end: The first day that the volatility must not see.
        window: The days it spans.

    Returns:
        The volatility, or None when fewer than ``window`` days come before ``end``.
    """
    if end < window:
        return None
    return statistics.stdev(returns[end - window : end]) * math.sqrt(ANN)


def quarter_rows(times: Sequence[str], book: Sequence[float], exposure: Sequence[float],
                 window: int) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each full quarter: the book's trailing volatility, then its next quarter.

    The book is the rule's weights before the volatility target scales them. Its trailing
    volatility is what the rule reads at the quarter's start. The quarter's realised
    volatility and its compound return are what the rule bets on.

    Args:
        times: The days' times.
        book: The book's daily returns before the target, on the same days.
        exposure: The rule's gross exposure after each day's rebalance, which
            ``cryptovol_variance_model.rebalanced`` gives (#2506).
        window: The trailing window, in days.

    Returns:
        A row for each quarter with a full trailing window and at least 2 days.
    """
    rows = []
    for label, start, stop in quarters(times):
        prior = trailing_vol(book, start, window)
        days = book[start:stop]
        if prior is None or len(days) < 2:
            continue
        rows.append({
            "quarter": label,
            "prior_vol": prior,
            "next_vol": statistics.stdev(days) * math.sqrt(ANN),
            "next_return": math.prod(1 + r for r in days) - 1,
            "exposure": exposure[start],
        })  # fmt: skip
    return rows


def tertiles(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The quarters split into three groups by their trailing volatility, low to high.

    The groups differ in size by at most one; the extra quarters go to the lower groups.

    Args:
        rows: The quarters (:func:`quarter_rows`).

    Returns:
        For each group: its quarters, its volatility bounds, the mean trailing and next
        volatility, the mean and median next return, the quarters' Sharpe ratio (mean over
        standard deviation, not yearly), the share of rising quarters and the mean exposure.
    """
    order = sorted(rows, key=lambda r: r["prior_vol"])
    size, extra = divmod(len(order), 3)
    out, at = [], 0
    for k in range(3):
        group = order[at : at + size + (1 if k < extra else 0)]
        at += len(group)
        nxt = [r["next_return"] for r in group]
        sd = statistics.stdev(nxt) if len(nxt) > 1 else math.nan
        out.append({
            "tertile": k + 1,
            "quarters": len(group),
            "low": group[0]["prior_vol"],
            "high": group[-1]["prior_vol"],
            "prior_vol": statistics.fmean(r["prior_vol"] for r in group),
            "next_vol": statistics.fmean(r["next_vol"] for r in group),
            "next_return": statistics.fmean(nxt),
            "median_return": statistics.median(nxt),
            "quarter_sharpe": statistics.fmean(nxt) / sd if sd > 0 else math.nan,
            "hit_rate": sum(1 for x in nxt if x > 0) / len(nxt),
            "exposure": statistics.fmean(r["exposure"] for r in group),
        })  # fmt: skip
    return out


def rank_correlation(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Spearman's rank correlation of two series, with ties at their mean rank.

    Args:
        xs: The first series.
        ys: The second, as long.

    Returns:
        The correlation.
    """

    def ranks(values: Sequence[float]) -> np.ndarray:
        """Each value's rank from 0, with tied values at their mean rank.

        Args:
            values: The values.

        Returns:
            The ranks.
        """
        order = np.argsort(values, kind="stable")
        out = np.empty(len(values))
        # Walk the sorted values; each run of equal values shares the mean of its ranks.
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
                j += 1
            out[order[i : j + 1]] = (i + j) / 2
            i = j + 1
        return out

    return float(np.corrcoef(ranks(xs), ranks(ys))[0, 1])


def spanning(managed: Sequence[float], base: Sequence[float], lags: int,
             ann: float = ANN) -> dict[str, float]:  # fmt: skip
    """Regress the managed excess returns on the base's, as Moreira and Muir do.

    A positive alpha means that the target's timing adds return that the base's own
    exposure doesn't span.

    Args:
        managed: The managed run's daily excess returns.
        base: The base run's daily excess returns, on the same days.
        lags: The Newey–West lags of the alpha's standard error.
        ann: The periods in a year.

    Returns:
        The yearly alpha and its standard error, its t-statistic, the beta and R².
    """
    # Ordinary least squares of the managed returns on a constant and the base's returns.
    y, x = np.asarray(managed, float), np.asarray(base, float)
    design = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    resid = y - design @ coef
    n = len(y)
    # Newey–West: the residuals' scores and their Bartlett-weighted autocovariances.
    scores = design * resid[:, None]
    meat = scores.T @ scores
    for lag in range(1, lags + 1):
        w = 1 - lag / (lags + 1)
        cross = scores[lag:].T @ scores[:-lag]
        meat += w * (cross + cross.T)
    # The sandwich, with a small-sample factor for the two coefficients.
    bread = np.linalg.inv(design.T @ design)
    cov = bread @ meat @ bread * n / (n - 2)
    se = math.sqrt(cov[0, 0])
    total = float(((y - y.mean()) ** 2).sum())
    return {
        "alpha": float(coef[0]) * ann,
        "alpha_se": se * ann,
        "alpha_t": float(coef[0]) / se,
        "beta": float(coef[1]),
        "r2": 1 - float((resid**2).sum()) / total,
    }


def window_return(times: Sequence[str], returns: Sequence[float], start: str,
                  end: str) -> dict[str, float]:  # fmt: skip
    """The compound return and the maximum drawdown of the days from ``start`` to ``end``.

    Args:
        times: The days' times.
        returns: The daily returns.
        start: The first day, as "YYYY-MM-DD".
        end: The last day, as "YYYY-MM-DD", inclusive.

    Returns:
        The total return, the drawdown and the number of days.
    """
    days = [r for t, r in zip(times, returns, strict=True) if start <= t[:10] <= end]
    return {
        "total": math.prod(1 + r for r in days) - 1,
        "max_dd": metrics.max_drawdown(days) if days else 0.0,
        "days": len(days),
    }


def cost_share(gross: Sequence[float], net: Sequence[float],
               ann: float = ANN) -> dict[str, float]:  # fmt: skip
    """The costs' share of the gross result, in Sharpe-ratio units and in summed returns.

    Each period's cost is its gross return less its net return, a share of that period's
    capital. So the shares don't grow with the capital, as a total in currency would.

    Args:
        gross: The daily returns before costs.
        net: The daily returns after costs, on the same days.
        ann: The periods in a year.

    Returns:
        The Sharpe ratio's drop over the gross Sharpe ratio, and the summed costs over the
        summed gross returns.
    """
    sg, sn = metrics.sharpe_ratio(gross), metrics.sharpe_ratio(net)
    costs = math.fsum(g - n for g, n in zip(gross, net, strict=True))
    return {
        "sharpe_share": (sg - sn) / sg,
        "return_share": costs / math.fsum(gross),
        "cost_a_year": costs / len(gross) * ann,
    }


def paper_trade_years(sharpe: float) -> float:
    """The years of forward returns that a one-sided 5% test with 80% power needs.

    This is the fixed length of the ``paper-trading-length`` paper: (z_α + z_β)² / S².

    Args:
        sharpe: The live yearly Sharpe ratio S, above 0.

    Returns:
        The years.
    """
    return (Z_TEST + Z_POWER) ** 2 / sharpe**2


def weekly(times: Sequence[str], returns: Sequence[float], every: int = 7) -> list[list[Any]]:
    """The wealth and drawdown at every ``every``-th day, and at the last day.

    Args:
        times: The days' times.
        returns: The daily returns.
        every: The step, in days.

    Returns:
        [day, wealth, drawdown] rows, the wealth starting at 1.
    """
    out, wealth, peak = [], 1.0, 1.0
    for i, (t, r) in enumerate(zip(times, returns, strict=True)):
        wealth *= 1 + r
        peak = max(peak, wealth)
        if i % every == 0 or i == len(returns) - 1:
            out.append([t[:10], round(wealth, 6), round(wealth / peak - 1, 6)])
    return out
