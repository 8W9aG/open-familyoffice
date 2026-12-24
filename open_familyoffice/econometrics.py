"""Fitted time-series models from statsmodels, behind guards against look-ahead (#315).

statsmodels fits each model on the whole series it is given. A value fitted that way at t
uses data after t. So every model here is meant to run inside :func:`expanding`, which
refits on the data up to each time only (``docs/literature/statsmodels.md``).

- :func:`expanding` refits a model on each prefix of a series.
- :func:`granger` names the cause and the effect. statsmodels tests whether the second
  column causes the first, so a bare call can swap them.
- :func:`regimes` returns Markov switching's filtered probabilities only. The smoothed ones
  use the whole series, so a backtest must never read them.
- :func:`diagnostics` tests a strategy's returns for autocorrelation, clustered volatility
  and fat tails, before the harness trusts a formula that assumes i.i.d. returns.
- :func:`serial` gives the lag-1 autocorrelation and the Ljung–Box p-value that M1 asks for
  beside every Sharpe ratio (``docs/soundness.md``, #2745).

Two-sided smoothers (:data:`TWO_SIDED`) use data after t by design. A test fails if any
module of the package imports one. HAC errors are :func:`metrics.long_run_variance`'s.
"""

from __future__ import annotations

import warnings
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TypeVar

import numpy as np
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.stats.stattools import jarque_bera
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression
from statsmodels.tsa.stattools import grangercausalitytests

from open_familyoffice.autocorrelation import lag1
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.site.labels import AUTOCORRELATION, LJUNG_BOX

T = TypeVar("T")

BOX_LAGS = 10  # the lags of the Ljung–Box test that the harness reports (#2745)
# statsmodels' smoothers whose value at t uses data after t. No module may import them.
TWO_SIDED = ("hpfilter", "STL", "lowess", "bkfilter", "cffilter")


def expanding(fit: Callable[[list[float]], T], values: Sequence[float], start: int,
              step: int = 1) -> list[tuple[int, T]]:  # fmt: skip
    """Refit a model on the data up to each time, so no output uses a later value.

    Args:
        fit: The model, as a function of the values up to and including a time.
        values: The series, in time order.
        start: The first index to fit at. The first fit sees ``values[0:start + 1]``.
        step: The indices between fits, at least 1.

    Returns:
        Each fitted index with the model's output there, in time order.

    Raises:
        ValueError: ``start`` is outside the series, or ``step`` is below 1.
    """
    if not 0 <= start < len(values):
        raise ValueError(f"start {start} is outside a series of {len(values)} values")
    if step < 1:
        raise ValueError(f"step {step}: need at least 1")
    return [(i, fit(list(values[: i + 1]))) for i in range(start, len(values), step)]


def granger(cause: Sequence[float], effect: Sequence[float], maxlag: int) -> dict[int, float]:
    """The p-value at each lag that ``cause`` doesn't Granger-cause ``effect``.

    statsmodels takes the effect as the first column and the cause as the second. This
    function names them, so the order can't be swapped. The test is the F-test on the sum
    of squared residuals.

    Args:
        cause: The series that may help predict the other.
        effect: The series to predict.
        maxlag: The most lags to test, from 1.

    Returns:
        Each lag, from 1 to ``maxlag``, with its p-value.

    Raises:
        ValueError: The series differ in length, or ``maxlag`` is below 1.
    """
    if len(cause) != len(effect):
        raise ValueError(f"cause has {len(cause)} values and effect {len(effect)}")
    if maxlag < 1:
        raise ValueError(f"maxlag {maxlag}: need at least 1")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # its verbose argument is deprecated
        tests = grangercausalitytests(np.column_stack([effect, cause]), maxlag=maxlag)
    return {lag: float(tests[lag][0]["ssr_ftest"][1]) for lag in range(1, maxlag + 1)}


def regimes(values: Sequence[float], k: int) -> list[list[float]]:
    """Markov switching's filtered probability of each regime at each time.

    The filtered probability at t uses the values up to t, but the model's parameters are
    fitted on all of ``values``. So a backtest must call this through :func:`expanding`,
    and read only the last row of each fit. The smoothed probabilities are never returned.

    Args:
        values: The series, such as daily returns, in time order.
        k: The number of regimes, at least 2. Each regime has its own mean and variance.

    Returns:
        One row per time, with each regime's probability.

    Raises:
        ValueError: ``k`` is below 2.
    """
    if k < 2:
        raise ValueError(f"k {k}: need at least 2 regimes")
    model = MarkovRegression(np.asarray(values), k_regimes=k, switching_variance=True)
    fitted = model.fit(disp=False)  # pragma: no mutate, equivalent: disp only prints progress
    probabilities = np.asarray(fitted.filtered_marginal_probabilities)
    return [[float(p) for p in row] for row in probabilities]


@dataclass(frozen=True)
class Diagnostics:
    """The p-values of three tests on a strategy's returns.

    Attributes:
        autocorrelation: Ljung–Box's, that the returns have no autocorrelation.
        clustering: Engle's ARCH-LM test's, that their variance doesn't cluster.
        normality: Jarque–Bera's, that they are normal.
    """

    autocorrelation: float
    clustering: float
    normality: float


def diagnostics(returns: Sequence[float], lags: int) -> Diagnostics:
    """Test a strategy's returns before the harness trusts an i.i.d. formula.

    Args:
        returns: The returns, in time order.
        lags: The lags of the Ljung–Box and ARCH-LM tests, from 1.

    Returns:
        The three p-values. A small one rejects that property.

    Raises:
        ValueError: ``lags`` is below 1.
    """
    if lags < 1:
        raise ValueError(f"lags {lags}: need at least 1")
    r = np.asarray(returns)
    box = acorr_ljungbox(r, lags=[lags])
    # The tuple form. The other changes only the return type and a warning, which a test checks.
    arch = het_arch(r, nlags=lags, result_object=False)  # pragma: no mutate, equivalent: above
    return Diagnostics(float(box["lb_pvalue"].iloc[0]), float(arch[1]), float(jarque_bera(r)[1]))


def serial(values: Sequence[float], lags: int = BOX_LAGS) -> dict[str, Estimate]:
    """The lag-1 autocorrelation of ``values`` and the Ljung–Box p-value, by metric name.

    M1 asks for both beside every Sharpe ratio (``docs/soundness.md``, #2745). A Ljung–Box
    p-value under 5% says the returns are autocorrelated, so a √q Sharpe ratio and an IID
    error mislead.

    Args:
        values: The returns, in time order. The harness passes the excess over the bills.
        lags: The Ljung–Box test's lags, from 1.

    Returns:
        ``autocorrelation``, and ``ljung-box p`` when there are more than twice ``lags``
        returns and they vary. Otherwise the test has too few returns to mean anything.

    Examples:
        >>> serial([0.01, 0.02])
        {'autocorrelation': Estimate(value=0.0, se=None)}
    """
    found = {AUTOCORRELATION: Estimate(lag1(values))}
    if len(values) > 2 * lags and max(values) > min(values):
        box = acorr_ljungbox(np.asarray(values), lags=[lags])
        found[LJUNG_BOX] = Estimate(float(box["lb_pvalue"].iloc[0]))
    return found
