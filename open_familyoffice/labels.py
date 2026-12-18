"""The names that people read for a backtest's numbers, and how each is written (#960).

A record keeps its metrics by code names, such as ``dsr`` and ``sharpe, excess``. The site
and ``scripts/backtest.py`` both show them through this module, so each metric has one label
and one format.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.autocorrelation import eta, lag1
from open_familyoffice.site_cache.memo import memo

# How each kind of value is written.
FORMATS = {
    "ratio": "{:.2f}",
    "p-value": "{:.3f}",
    "multiple": "{:.2f}×",
    "percent": "{:.1%}",
    "signed percent": "{:+.1%}",
    "small percent": "{:.3%}",
    "count": "{:,.0f}",
}

# Each metric that a record can keep: its label and its kind of value (:data:`FORMATS`).
AUTOCORRELATION = "autocorrelation"  # ρ̂₁ of a run's excess over the bills (#2745)
LJUNG_BOX = "ljung-box p"  # the Ljung–Box p-value of the same excess (#2745)
METRICS = {
    AUTOCORRELATION: ("Lag-1 autocorrelation over the bill rate", "ratio"),
    LJUNG_BOX: ("Ljung–Box p-value, no autocorrelation", "p-value"),
    "dsr": ("Deflated Sharpe ratio", "ratio"),
    "psr": ("Probabilistic Sharpe ratio, against 0", "ratio"),
    "sharpe": ("Sharpe ratio, a period", "ratio"),
    "sharpe, excess": ("Sharpe ratio over the bill rate, a period", "ratio"),
    "excess after tax": ("Mean excess over buy and hold after tax, a period", "small percent"),
    "excess over exposure-matched buy and hold": (
        "Mean excess over exposure-matched buy and hold, a period",
        "small percent",
    ),
    "exposure null percentile": ("Exposure-matched null percentile", "percent"),
    "exposure null p-value": ("Exposure-matched null p-value", "p-value"),
    "in-market periods": ("Periods in market", "count"),
    "in-market return": ("In-market return over bills, a period", "small percent"),
    "in-market benchmark return": (
        "Benchmark return on in-market periods, a period",
        "small percent",
    ),
    "in-market excess over benchmark": (
        "In-market excess over benchmark, a period",
        "small percent",
    ),
    "in-market sharpe": ("In-market Sharpe ratio over bills, a period", "ratio"),
    "in-market benchmark sharpe": (
        "Benchmark Sharpe ratio on in-market periods, a period",
        "ratio",
    ),
    "in-market sharpe diff": (
        "In-market Sharpe difference vs benchmark, a period",
        "ratio",
    ),
    "in-market psr": ("In-market probabilistic Sharpe ratio, against 0", "ratio"),
    "mean return": ("Mean return, a period", "small percent"),
    "growth rate": ("Growth rate, the mean log return a period", "small percent"),
    "costs": ("Costs, as a share of capital", "percent"),
    "financing": ("Financing, as a share of capital", "percent"),
    "turnover": ("Turnover, a rebalance", "percent"),
    "mean gross exposure": ("Mean gross exposure", "percent"),
    "time in market": ("Time in market", "percent"),
    "capital efficiency": ("Capital efficiency", "signed percent"),
    "pool scaled down": ("Periods the shared pool scaled down", "percent"),
    "pbo": ("Probability of backtest overfitting", "ratio"),
    "placebo max sharpe": ("Placebo max Sharpe ratio, a period", "ratio"),
    "dsr expected max": ("DSR expected max Sharpe ratio, a period", "ratio"),
    "min track record": ("Returns needed to tell it from 0 (MinTRL)", "count"),
    "tail exponent, lower": ("Tail exponent, lower (Hill α)", "ratio"),
    "tail exponent, upper": ("Tail exponent, upper (Hill α)", "ratio"),
    "beta, benchmark": ("Beta to buy and hold", "ratio"),
    "beta, market": ("Beta to the market", "ratio"),
    "beta, market down": ("Beta to the market, when it falls", "ratio"),
    "beta, market up": ("Beta to the market, when it rises", "ratio"),
    "max gross exposure": ("Largest gross exposure", "percent"),
    "max net exposure": ("Largest net exposure", "percent"),
    "max share of daily volume": ("Largest share of a day's volume", "percent"),
    "max fill share of bar volume": ("Largest fill's share of its bar's volume", "percent"),
    "days to exit": ("Days to exit the largest position", "ratio"),
    "bets": ("Bets placed", "count"),
    "roi": ("Return per unit staked (ROI)", "signed percent"),
    "log score": ("Model log loss (lower is better)", "ratio"),
    "closing log score": ("Closing-odds log loss (Shin)", "ratio"),
    "log score diff": ("Log loss difference vs closing", "ratio"),
    "brier score": ("Model Brier loss (lower is better)", "ratio"),
    "closing brier score": ("Closing-odds Brier loss (Shin)", "ratio"),
    "brier score diff": ("Brier loss difference vs closing", "ratio"),
    "clv": ("Mean closing line value (CLV)", "signed percent"),
    "clv beat rate": ("Bets beating closing line", "percent"),
    "random null roi": ("Random-betting null ROI", "signed percent"),
    "mean margin": ("Mean pre-match bookmaker margin", "percent"),
    "favourite roi": ("Backing-the-favourite ROI", "signed percent"),
    "mc final wealth": ("Median final wealth", "multiple"),
    "mc below start": ("End below start", "percent"),
    "mc below benchmark": ("End below benchmark", "percent"),
    "mc max drawdown": ("Median max drawdown", "percent"),
    "mc ruin": ("Ruin (>50% drawdown)", "percent"),
}
# The kind of value of a metric whose name varies, such as a stress scenario's, by its ending.
ENDINGS = {": return": "percent", ": mean return": "small percent", ": drawdown": "percent",
           ": fragility": "signed percent", ": share": "percent", ": Sortino": "ratio",
           ": a year": "signed percent", ": Sharpe": "ratio", ": loading": "ratio",
           ": R²": "percent", ": periods": "count", ": left out": "count",
           ": capacity": "count"}  # fmt: skip

# Each number of a side's summary (:func:`summary`): its label and its format.
# The spread of a period's excess return at or below which no ratio divides by it (#1348). It is
# above a recorded return's rounding (``backtests.DIGITS``), so cash over the bills shows none.
FLAT = 1e-6
SUMMARY = {"total": ("Total", "{:+.1%}"), "a year": ("A year", "{:+.1%}"),
           "volatility": ("Volatility", "{:.1%}"), "sharpe": ("Sharpe ratio", "{:+.2f}"),
           "sortino": ("Sortino ratio", "{:+.2f}"),
           "max drawdown": ("Max drawdown", "{:.1%}")}  # fmt: skip


# A record's float metrics are written to this many significant digits (#3211). Two machines
# can differ in the 16th or 17th digit of the same metric, by their BLAS or summation order.
SIGNIFICANT = 12


def rounded(value: Any) -> Any:
    """A record's value with each float in it rounded to :data:`SIGNIFICANT` digits (#3211).

    Then a rerun on another machine writes the same text. Bools, ints, strings and floats
    that are not finite stay as they are.

    Args:
        value: A record's value, such as its metrics: a dict, list, float or other value.

    Returns:
        The value, with the same shape.
    """
    if isinstance(value, float) and math.isfinite(value):
        return float(f"{value:.{SIGNIFICANT}g}")
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [rounded(v) for v in value]
    return value


# Each per-period ratio that a record keeps, and its label once annualised: the site shows
# every Sharpe ratio a year (#1348). The records keep them per period for the DSR and PSR.
ANNUAL = {
    "sharpe": "Sharpe ratio, a year",
    "sharpe, excess": "Sharpe ratio over the bill rate, a year",
    "placebo max sharpe": "Placebo max Sharpe ratio, a year",
    "dsr expected max": "DSR expected max Sharpe ratio, a year",
}


def periods_a_year(periods: int, start: str, end: str) -> float | None:
    """A record's periods a year, from its count and its span (#1348).

    Args:
        periods: The record's periods.
        start: Its first period's end, as an ISO 8601 time.
        end: Its last period's end.

    Returns:
        The periods a year, or None when the span is not above zero.
    """
    from datetime import datetime  # here, as the module needs no time otherwise

    days = (datetime.fromisoformat(end) - datetime.fromisoformat(start)).days
    return periods / (days / 365.25) if days > 0 else None


def yearly(name: str, value: float, se: float | None, per_year: float | None,
           rho: float = 0.0) -> tuple[str, str]:  # fmt: skip
    """A metric's label and text, annualised when it is a per-period ratio (:data:`ANNUAL`).

    A ratio of a period's mean to its spread is multiplied by Lo's η(q), and so is its
    error. η is at the returns' lag-1 autocorrelation (``metrics.eta``, #2745). With no
    autocorrelation, it is the root of the periods a year.

    Args:
        name: The metric's code name.
        value: Its value, per period when it is in :data:`ANNUAL`.
        se: Its standard error, or None.
        per_year: The record's periods a year, or None to show it as it is.
        rho: The lag-1 autocorrelation of the returns that the ratio is of.

    Returns:
        The label and the text (:func:`label`, :func:`text`).
    """
    if name not in ANNUAL or per_year is None:
        return label(name), text(name, value, se)
    scale = eta(per_year, rho)
    return ANNUAL[name], text(name, value * scale, None if se is None else se * scale)


def rho_of(metrics: Mapping[str, Any]) -> float:
    """The lag-1 autocorrelation that a record's metrics keep (:data:`AUTOCORRELATION`).

    Args:
        metrics: The metrics by name, each a number or an ``Estimate``.

    Returns:
        ρ̂₁, or 0 for a record from before #2745, which keeps none.

    Examples:
        >>> rho_of({"autocorrelation": 0.2}), rho_of({})
        (0.2, 0.0)
    """
    found = metrics.get(AUTOCORRELATION, 0.0)
    return float(getattr(found, "value", found))


def label(name: str) -> str:
    """A metric's label, or its code name with a capital for a metric with no label.

    Args:
        name: The code name, such as "dsr".

    Returns:
        The label, such as "Deflated Sharpe ratio".
    """
    return METRICS[name][0] if name in METRICS else name[:1].upper() + name[1:]


def text(name: str, value: float, error: float | None = None) -> str:
    """A metric's value as text, in its format, with its standard error where it has one.

    Args:
        name: The code name.
        value: The value.
        error: The standard error, or None.

    Returns:
        Such as "0.35" or "4.2% ± 0.3%". A metric with no label and no known ending
        (:data:`ENDINGS`) has 4 significant figures. An infinite value is "∞".
    """
    kind = (
        METRICS[name][1]
        if name in METRICS
        else next((k for end, k in ENDINGS.items() if name.endswith(end)), None)
    )
    form = FORMATS[kind] if kind is not None else "{:.4g}"
    if not math.isfinite(value):
        return "∞" if value > 0 else "−∞" if value < 0 else "—"
    shown = form.format(value)
    if error is None:
        return shown
    return f"{shown} ± {form.replace(':+', ':').format(error)}"


@memo  # the site calls it thousands of times on the same series (#3353)
def summary(returns: Sequence[float], years: float,
            bills: Sequence[float] = ()) -> dict[str, float]:  # fmt: skip
    """The metrics of one series of period returns.

    Args:
        returns: Each period's return, as a fraction.
        years: The span of the series, in years.
        bills: Each period's bill return, on the same periods, or none (#1348). The Sharpe
            and Sortino ratios are over them. With none, they are over 0.

    Returns:
        ``total`` and ``a year`` (compounded returns), ``volatility``, ``sharpe`` and
        ``sortino`` (annualised by Lo's η(q) at the excess's lag-1 autocorrelation, #2745),
        and ``max drawdown`` (the worst fall
        from a peak). Each is a fraction. The Sharpe ratio divides the mean excess over the
        bills by its standard deviation. The Sortino ratio, at a target of the bills,
        divides by the root mean square of the excess's losses over all the periods
        (``metrics.sortino``, #1346). Each ratio is NaN when its divisor is at most
        :data:`FLAT`, as a series of the bills' own returns is.

    Raises:
        ValueError: The series is empty, or the span isn't above zero.
    """
    if not returns or years <= 0:
        raise ValueError("a backtest needs at least one return over a positive span")
    # The first period sets the drawdown to min(its start, 0), so any start of 0 or more is 0.
    equity, peak, drawdown = 1.0, 1.0, 0.0  # pragma: no mutate, equivalent: see above
    for r in returns:
        equity *= 1 + r
        peak = max(peak, equity)
        drawdown = min(drawdown, equity / peak - 1)
    per_year = len(returns) / years
    excess = [r - b for r, b in zip(returns, bills, strict=True)] if bills else list(returns)
    sd, mean = statistics.pstdev(excess), statistics.fmean(excess)
    down = math.sqrt(sum(min(x, 0.0) ** 2 for x in excess) / len(excess))
    scale = eta(per_year, lag1(excess))
    return {
        "total": equity - 1,
        "a year": equity ** (1 / years) - 1,
        "volatility": statistics.pstdev(returns) * math.sqrt(per_year),
        "sharpe": mean / sd * scale if sd > FLAT else math.nan,
        "sortino": mean / down * scale if down > FLAT else math.nan,
        "max drawdown": drawdown,
    }
