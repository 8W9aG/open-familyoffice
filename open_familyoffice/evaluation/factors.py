"""A strategy's return explained by the Fama–French factors and momentum (#1842).

The market beta (:mod:`betas`) shows how much of a return is the market. This module does the
same for the other known factors of US stocks. These are size (SMB), value (HML),
profitability (RMW), investment (CMA) and momentum (Mom). A strategy that only tilts to small
stocks or to winners then shows the tilt as loadings. Its alpha after the factors is what the
tilts don't explain.

Each model in :data:`MODELS` is an OLS of each period's excess return over the bills on the
model's factors. Each factor is compounded over the period (:func:`betas.compounded`). The
errors are Newey–West, with up to :data:`betas.LAGS` lags, as the market beta's are. Some
periods have no value of a factor, such as those in the newest two months, which the library
has not yet published. A model's fit leaves them out, and counts them.

The factors are US stock factors. An FX or crypto strategy is fitted too: loadings near 0 are
a result. The factor values stay private (``publish: derived``). The loadings, alpha and R²
are derived, so the site shows them. They change no verdict.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice.evaluation.betas import LAGS, compounded, regression
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.site.labels import FLAT
from open_familyoffice.units import Source

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Records, Run

DATASET = "french-library"
# Each model's factors, by column. The ff3 and ff5 files define SMB and HML differently, so
# each model reads its own file's. ff5 starts in 1963, so a span before it fits Carhart only.
MODELS: dict[str, dict[str, Source]] = {
    "FF5 + momentum": {
        "Mkt-RF": Source(DATASET, "ff5.Mkt-RF"),
        "SMB": Source(DATASET, "ff5.SMB"),
        "HML": Source(DATASET, "ff5.HML"),
        "RMW": Source(DATASET, "ff5.RMW"),
        "CMA": Source(DATASET, "ff5.CMA"),
        "Mom": Source(DATASET, "mom.Mom"),
    },
    "Carhart": {
        "Mkt-RF": Source(DATASET, "ff3.Mkt-RF"),
        "SMB": Source(DATASET, "ff3.SMB"),
        "HML": Source(DATASET, "ff3.HML"),
        "Mom": Source(DATASET, "mom.Mom"),
    },
}
SOURCES = list(dict.fromkeys(s for model in MODELS.values() for s in model.values()))
PER_COEFFICIENT = 3  # the fewest periods a fit needs for each coefficient, the intercept's too
FACTORS = "factors"  # a record's key for the fits (:func:`recorded`)
# The endings of the fits' metric names, which ``labels.ENDINGS`` formats.
ALPHA, LOADING, R2, PERIODS, LEFT_OUT = ": a year", ": loading", ": R²", ": periods", ": left out"


def fit(y: Sequence[float], columns: Sequence[Sequence[float]],
        lags: int) -> tuple[list[Estimate], float]:  # fmt: skip
    """OLS of ``y`` on an intercept and the columns, with Newey–West errors, and its R².

    Args:
        y: The excess returns.
        columns: The factors' returns, each as long as ``y``.
        lags: The Newey–West lags.

    Returns:
        The intercept's estimate, then each column's, and the R²: the share of the variance
        of ``y`` that the fit explains. A ``y`` whose spread is at most ``labels.FLAT``
        has an R² of 0.
    """
    estimates = regression(y, columns, lags)
    x = np.column_stack([np.ones(len(y)), *[np.asarray(c, dtype=float) for c in columns]])
    target = np.asarray(y, dtype=float)
    residual = target - x @ np.array([e.value for e in estimates])
    if float(np.std(target)) <= FLAT:  # no spread to explain, as a run that holds cash
        return estimates, 0.0
    total = float(np.sum((target - target.mean()) ** 2))
    return estimates, 1 - float(residual @ residual) / total


def report(run: Run, times: Sequence[datetime], records: Records,
           at: datetime) -> dict[str, Estimate]:  # fmt: skip
    """Each model's fit of the run's excess returns, as metrics (:func:`fits`).

    Returns are taken over the run's bills when it has them (#461), and raw otherwise.

    Args:
        run: The strategy's or the portfolio's run.
        times: The run's times, from the first start to the last end.
        records: Each series' stored lines, the factors' among them.
        at: When the evaluation is made.

    Returns:
        The metrics that :func:`fits` gives.
    """
    bills = run.bills or (0.0,) * len(run.returns)
    y = [r - b for r, b in zip(run.returns, bills, strict=True)]
    return fits(times, y, records, at)


def by_day(times: Sequence[datetime], y: Sequence[float]) -> tuple[list[datetime], list[float]]:
    """The periods that end on one UTC day as one period, with their returns compounded.

    The factors are daily. An hourly run has one period that holds a factor's day and 23 that
    hold none. So the run's returns are compounded to days before the fit. A daily, weekly or
    monthly run has one period end on each day, and stays as it is.

    Args:
        times: The run's times, from the first start to the last end.
        y: Each period's return.

    Returns:
        The times, from the first start to each day's last end, and each day's return.
    """
    days: list[datetime] = [times[0]]
    out: list[float] = []
    for end, r in zip(times[1:], y, strict=True):  # pragma: no mutate, equivalent: one size
        if out and end.astimezone(UTC).date() == days[-1].astimezone(UTC).date():
            days[-1], out[-1] = end, (1 + out[-1]) * (1 + r) - 1
        else:
            days.append(end)
            out.append(r)
    return days, out


def fits(times: Sequence[datetime], y: Sequence[float], records: Records,
         at: datetime) -> dict[str, Estimate]:  # fmt: skip
    """Each model's fit of excess returns on the factors, each compounded to days (:func:`by_day`).

    Args:
        times: The times, from the first start to the last end.
        y: Each period's excess return.
        records: Each series' stored lines, the factors' among them.
        at: When the evaluation is made.

    Returns:
        For each model with :data:`PER_COEFFICIENT` periods or more for each coefficient:
        "<model> alpha: a year", the intercept times the periods a year;
        "<model> <column>: loading" for each factor; "<model>: R²"; "<model>: periods", the
        periods fitted (:func:`on_factor_days`); and "<model>: left out", the periods after
        the last day with every factor's value. A period is a day for a run of hourly
        periods. A model with too few periods gives nothing.
    """
    times, y = by_day(times, y)
    out: dict[str, Estimate] = {}
    for model, columns in MODELS.items():
        values = [compounded(records, s, at, times) for s in columns.values()]
        rows, last = on_factor_days(times, y, values)
        if len(rows) < PER_COEFFICIENT * (len(columns) + 1):
            continue
        ys = [r for _, (r, _) in rows]
        xs_of = [xs for _, (_, xs) in rows]
        each = zip(*xs_of, strict=True)  # pragma: no mutate, equivalent: one size
        # A fit has 15 periods or more, so each of the :data:`LAGS` lags has periods.
        found, r2 = fit(ys, [list(c) for c in each], LAGS)
        # A fit has periods, so the run spans more than an instant.
        per_year = len(rows) / ((last - times[0]).total_seconds() / (365.25 * 86400))
        alpha = found[0]  # its error is always known: ``betas.regression`` gives one
        se = (alpha.se or 0.0) * per_year  # pragma: no mutate, equivalent: never None
        yearly = Estimate(alpha.value * per_year, se)
        out[f"{model} alpha{ALPHA}"] = yearly
        loadings = zip(columns, found[1:], strict=True)  # pragma: no mutate, equivalent: one each
        out |= {f"{model} {c}{LOADING}": e for c, e in loadings}
        out |= {f"{model}{R2}": Estimate(r2), f"{model}{PERIODS}": Estimate(len(rows)),
                f"{model}{LEFT_OUT}": Estimate(len(y) - sum(n for n, _ in rows))}  # fmt: skip
    return out


def on_factor_days(
    times: Sequence[datetime], y: Sequence[float], values: Sequence[Sequence[float | None]]
) -> tuple[list[Any], datetime]:
    """The periods joined so that each ends on a day with every factor's value.

    The factors have weekdays only. Monday's value covers Friday's close to Monday's close.
    So a period with no factor day, such as a crypto weekend, is compounded into the next
    period that has one. The periods after the last such day have no factor value.

    Args:
        times: The times, from the first start to the last end.
        y: Each period's return.
        values: Each factor's return over each period, or None for a period without one.

    Returns:
        Each joined period as ``(its periods, (its return, each factor's return))``, and
        the end of the last one. The end is the first start when no period has every factor.
    """
    rows: list[Any] = []
    growth, count, last = 1.0, 0, times[0]
    for end, r, *xs in zip(times[1:], y, *values, strict=True):  # pragma: no mutate, one size
        growth, count = growth * (1 + r), count + 1
        if all(v is not None for v in xs):
            rows.append((count, (growth - 1, xs)))
            growth, count, last = 1.0, 0, end
    return rows, last


def recorded(metrics: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """The fits from an evaluation's metrics, in the shape a backtest's record keeps.

    Args:
        metrics: Each metric by name, as an ``Estimate`` or as ``{"value", "se"}``.

    Returns:
        For each model that has a fit: "alpha" (a year) and each loading under "loadings",
        each as ``[value, error]``, then "r2", "periods" and "left out". Empty when no
        model has a fit.
    """

    def pair(name: str) -> list[float | None]:
        """One metric as ``[value, error]``, each rounded (:func:`_round`).

        Args:
            name: The metric's name.

        Returns:
            The value, and its error or None.
        """
        found = metrics[name]
        value, se = (found["value"], found.get("se")) if isinstance(found, Mapping) else (
            found.value, found.se)  # fmt: skip
        return [_round(value), None if se is None else _round(se)]

    out: dict[str, dict[str, Any]] = {}
    for model, columns in MODELS.items():
        if f"{model}{R2}" not in metrics:
            continue
        out[model] = {
            "alpha": pair(f"{model} alpha{ALPHA}"),
            "loadings": {c: pair(f"{model} {c}{LOADING}") for c in columns},
            "r2": pair(f"{model}{R2}")[0],
            "periods": int(pair(f"{model}{PERIODS}")[0] or 0),
            "left out": int(pair(f"{model}{LEFT_OUT}")[0] or 0),
        }
    return out


def kept(metrics: Mapping[str, Any]) -> dict[str, Any]:
    """The fits under the key a record keeps them by, or nothing when no model has one.

    Args:
        metrics: The evaluation's metrics, as ``Evaluation.to_dict`` gives them.

    Returns:
        ``{"factors": ...}`` (:func:`recorded`), or empty.
    """
    fits = recorded(metrics)
    return {FACTORS: fits} if fits else {}


def fits_of(record: Any, kept: Any) -> dict[str, dict[str, Any]]:
    """The fits of the record that counts, as the page's tiles take it (#1346).

    Args:
        record: The store's latest evaluation (``evaluation.Evaluation``), or None.
        kept: The recorded backtest (``backtests.Recorded``), or None.

    Returns:
        The evaluation's fits when it exists, else the recorded backtest's, else none.
    """
    if record is not None:
        return recorded(record.metrics)
    return dict(kept.record.get(FACTORS, {})) if kept is not None else {}


def _round(value: float) -> float:
    """A number to 6 significant figures, so that a record stays small and readable.

    Args:
        value: The number.

    Returns:
        The number, rounded.
    """
    return float(f"{value:.6g}")


def view(fits: Mapping[str, Mapping[str, Any]]) -> dict[str, Any] | None:
    """What a unit's page shows of its fits: a table and one sentence (#1842).

    Args:
        fits: The fits, as :func:`recorded` gives them.

    Returns:
        "columns", every factor in the order of :data:`MODELS`; "rows", one for each model
        with its name, each loading as text (empty for a factor the model lacks), the alpha
        a year with its t-statistic, the R² and the periods; and "line", one plain sentence
        from the first model that has a fit. None when no model has one.
    """
    if not fits:
        return None
    columns = list(dict.fromkeys(c for m in MODELS.values() for c in m))
    rows = []
    for model, found in fits.items():
        loadings = found["loadings"]
        rows.append(
            {
                "model": model,
                "loadings": [
                    _with_error(loadings[c], "{:.2f}") if c in loadings else "" for c in columns
                ],  # fmt: skip
                "alpha": _with_error(found["alpha"], "{:+.1%}"),
                "t": _t(*found["alpha"]),
                "r2": f"{found['r2']:.0%}",
                "periods": f"{found['periods']:,}"
                + (f" ({found['left out']:,} left out)" if found["left out"] else ""),
            }
        )
    first, found = next(iter(fits.items()))
    t = _t(*found["alpha"])
    line = (f"{found['r2']:.0%} of the return's variance comes from the factors ({first}); "
            f"alpha after the factors is {found['alpha'][0]:+.1%} a year"
            + (f" (t {t})." if t else "."))  # fmt: skip
    return {"columns": columns, "rows": rows, "line": line}


def _with_error(pair: Sequence[float | None], form: str) -> str:
    """A ``[value, error]`` pair as text, with the error when it has one.

    Args:
        pair: The value and its standard error, or None for no error.
        form: The format of the value, such as "{:.2f}".

    Returns:
        Such as "0.50 ± 0.10".
    """
    value, se = pair
    shown = form.format(value)
    return shown if se is None else f"{shown} ± {form.replace(':+', ':').format(se)}"


def _t(value: float, se: float | None) -> str:
    """The t-statistic of a value as text, or empty when it has no error above 0.

    Args:
        value: The value.
        se: Its standard error, or None.

    Returns:
        Such as "1.8".
    """
    return f"{value / se:.1f}" if se is not None and se > 0 and math.isfinite(se) else ""
