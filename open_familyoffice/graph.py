"""A dependency graph of series: which series move which, and how sure we are (#187).

Each edge says that one series helps to predict, or causes, another, at a lag. It records
its method, its sign, its size with its error, its p-value and its q-value across the
whole search. It also records whether its sign held in separate periods and out of sample.

The maintainer decided on 2026-11-28 (#187):

- **Two kinds of edge.** A Granger test, PCMCI or a model's importance gives a
  "predictive" edge. Only an identified effect, such as an event study or an instrument,
  gives a "causal" one. A strategy may rest on either, and its verdict shows the kind.
- **The graph is a dataset in the store.** Each version is saved with its "as of" date
  (:meth:`open_familyoffice.store.Store.save_graph`).
- **The first nodes** are the FRED and Yahoo series of #186. Sentiment comes later.

:func:`granger_edges` is the first method. It takes series that are already stationary,
aligned and point-in-time. The caller reads them through ``Store.as_of``, and uses each
value only from the day after its release.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from statsmodels.regression.linear_model import OLS

from open_familyoffice.haircut import bh

# The kind of edge that each method gives. Only an identified effect is causal (#187).
METHODS = {
    "granger": "predictive",
    "pcmci": "predictive",
    "importance": "predictive",
    "event study": "causal",
    "instrument": "causal",
}
FDR = 0.10  # the false discovery rate at which an edge's q-value makes it a discovery
LAGS = 5  # the most lags that a search tests
HOLDOUT = 0.2  # the share of the times, at the end, that the out-of-sample check keeps back
PERIODS = 3  # the separate periods of the rest, in each of which the sign must hold
# statsmodels' name for HAC errors. It reads the name without regard to case.
HAC = "HAC"  # pragma: no mutate


@dataclass(frozen=True)
class Edge:
    """One tested link from a source series to a target series.

    Attributes:
        source: The series that may move the other, such as "fred/DGS10".
        target: The series it may move.
        method: How it was found, one of :data:`METHODS`.
        lag: The periods from the source to the target, at least 1.
        sign: 1 or -1: the sign of the size.
        size: The effect, such as the sum of the source's lag coefficients.
        error: The size's standard error.
        p: The test's p-value.
        q: The p-value adjusted across the whole search (:func:`haircut.bh`).
        frequency: The frequency of the series it was tested at, such as "monthly".
        start: The first time of the data it was estimated on, ISO 8601.
        end: The last time.
        stable: Whether the sign was the same in each of the separate periods.
        held: Whether the sign was the same out of sample.
    """

    source: str
    target: str
    method: str
    lag: int
    sign: int
    size: float
    error: float
    p: float
    q: float
    frequency: str
    start: str
    end: str
    stable: bool
    held: bool

    @property
    def kind(self) -> str:
        """Whether the edge is "predictive" or "causal", from its method (:data:`METHODS`)."""
        return METHODS[self.method]

    @property
    def usable(self) -> bool:
        """Whether a strategy may rest on it: a discovery at :data:`FDR`, stable and held."""
        return self.q <= FDR and self.stable and self.held

    def to_dict(self) -> dict[str, Any]:
        """The edge as a JSON-ready dict.

        Returns:
            Its fields.
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Edge:
        """An edge from its dict.

        Args:
            data: Its fields, as :meth:`to_dict` gives them.

        Returns:
            The edge.

        Raises:
            ValueError: The method is not one of :data:`METHODS`.
        """
        if data["method"] not in METHODS:
            raise ValueError(f"method {data['method']!r} is not one of {', '.join(METHODS)}")
        return cls(**{name: data[name] for name in cls.__dataclass_fields__})


def _fit(cause: np.ndarray, effect: np.ndarray, lag: int) -> tuple[float, float, float]:
    """Regress the effect on its own lags and the cause's, with HAC errors.

    Args:
        cause: The source series.
        effect: The target series, on the same times.
        lag: How many lags of each to use.

    Returns:
        The sum of the cause's coefficients, and its HAC standard error. Then the p-value
        of the Wald test that each of the cause's coefficients is 0.
    """
    n = len(effect)
    rows = range(lag, n)
    own = [[effect[t - k] for k in range(1, lag + 1)] for t in rows]
    other = [[cause[t - k] for k in range(1, lag + 1)] for t in rows]
    x = np.column_stack([np.ones(n - lag), np.asarray(own), np.asarray(other)])
    fitted = OLS(effect[lag:], x).fit(cov_type=HAC, cov_kwds={"maxlags": lag})
    pick = np.zeros((lag, 1 + 2 * lag))
    for k in range(lag):
        # A Wald test doesn't change when a constraint's row is scaled, so 1 is a choice.
        pick[k, 1 + lag + k] = 1.0  # pragma: no mutate
    total = np.zeros(1 + 2 * lag)
    total[1 + lag :] = 1.0
    size = float(total @ fitted.params)
    error = float(np.sqrt(total @ fitted.cov_params() @ total))
    # A scalar test. Without scalar=True, statsmodels gives a 1 by 1 array, and float() reads
    # the same value from it.
    p = float(fitted.wald_test(pick, scalar=True).pvalue)  # pragma: no mutate
    return size, error, p


def _sign_of(size: float) -> int:
    """The sign of an effect's size: 1 when it is above 0, else -1.

    Args:
        size: The size.

    Returns:
        1 or -1.
    """
    # A fitted size is exactly 0 with probability 0, so ">" and ">=" agree on real data.
    return 1 if size > 0 else -1  # pragma: no mutate


def _sign(cause: np.ndarray, effect: np.ndarray, lag: int) -> int:
    """The sign of the sum of the cause's coefficients on one stretch of the data.

    Args:
        cause: The source series.
        effect: The target series.
        lag: How many lags of each to use.

    Returns:
        1 or -1. A sum of exactly 0 counts as -1.
    """
    return _sign_of(_fit(cause, effect, lag)[0])


def granger_edges(series: Mapping[str, Sequence[float]], times: Sequence[str],
                  frequency: str, lags: int = LAGS, holdout: float = HOLDOUT,
                  periods: int = PERIODS) -> list[Edge]:  # fmt: skip
    """Test every ordered pair at every lag from 1 to ``lags``, and keep each test as an edge.

    The test of a pair at a lag is :func:`_fit` on all but the last ``holdout`` of the times.
    Its edge is ``stable`` when the sign is the same in each of ``periods`` equal parts of
    those times. It is ``held`` when the sign is the same on the held-out end. q is Benjamini–
    Hochberg across every edge returned, so the search is the whole list.

    Args:
        series: Each series' values, stationary and point-in-time, on the same times.
        times: The times, ISO 8601, in order.
        frequency: Their frequency, such as "monthly".
        lags: The most lags to test.
        holdout: The share of the times, at the end, kept back.
        periods: The separate periods of the rest.

    Returns:
        One edge per ordered pair and lag, in the order of the series and then the lags.

    Raises:
        ValueError: There are fewer than two series, or a series and the times differ in
            length. Or a period is too short for the lags.
    """
    if len(series) < 2:
        raise ValueError("a graph needs at least two series")
    for name, values in series.items():
        if len(values) != len(times):
            raise ValueError(f"{name} has {len(values)} values and there are {len(times)} times")
    cut = len(times) - round(len(times) * holdout)
    step = cut // periods
    # A fit on a period needs more rows, its times less the lag, than its 1 + 2·lag coefficients.
    if min(step, len(times) - cut) <= 3 * lags + 1:
        raise ValueError(f"each period has {min(step, len(times) - cut)} times, too few for "
                         f"{lags} lags")  # fmt: skip
    data = {name: np.asarray(values) for name, values in series.items()}
    found = []
    for source, cause in data.items():
        for target, effect in data.items():
            if source == target:
                continue
            for lag in range(1, lags + 1):
                size, error, p = _fit(cause[:cut], effect[:cut], lag)
                sign = _sign_of(size)
                parts = [slice(i * step, (i + 1) * step) for i in range(periods)]
                signs = {_sign(cause[part], effect[part], lag) for part in parts}
                held = _sign(cause[cut:], effect[cut:], lag) == sign
                found.append((source, target, lag, sign, size, error, p, signs == {sign}, held))
    qs = bh([f[6] for f in found])
    # bh gives one q per p, so a mutant of strict is equivalent.
    pairs = zip(found, qs, strict=True)  # pragma: no mutate
    return [Edge(s, t, "granger", lag, sign, size, error, p, q, frequency, times[0],
                 times[cut - 1], stable, held)
            for (s, t, lag, sign, size, error, p, stable, held), q in pairs]  # fmt: skip
