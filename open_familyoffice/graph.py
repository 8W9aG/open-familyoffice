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

import contextlib
from collections.abc import Collection, Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from scipy.stats import norm
from statsmodels.regression.linear_model import OLS

from open_familyoffice import pcmci_parallel
from open_familyoffice.closes import overlaps
from open_familyoffice.haircut import bh
from open_familyoffice.pcmci_parallel import DEFAULT_SCORES as DEFAULT_SCORES
from open_familyoffice.pcmci_parallel import SCORES as SCORES
from open_familyoffice.pcmci_parallel import Parents
from open_familyoffice.pcmci_parallel import normal_scores as normal_scores

# The kind of edge that each method gives. Only an identified effect is causal (#187).
METHODS = {
    "granger": "predictive",
    "pcmci": "predictive",
    "importance": "predictive",
    "event study": "causal",
    "instrument": "causal",
}
GRANGER = "granger"  # the method whose test at a lag reads every lag up to it
DAILY = "daily"  # the frequency at which the hour of a close matters
FDR = 0.10  # the false discovery rate at which an edge's q-value makes it a discovery
LAGS = 5  # the most lags that a search tests
HOLDOUT = 0.2  # the share of the times, at the end, that the out-of-sample check keeps back
PERIODS = 3  # the separate periods of the rest, in each of which the sign must hold
PC_ALPHA = 0.05  # PCMCI's level for keeping a parent in its first step, Tigramite's default
LEVEL = 0.9  # the confidence level of the interval that a PCMCI edge's error is read from
MISSING = 1e30  # Tigramite's mark for a missing value: no change in the data comes near it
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
    def found(self) -> bool:
        """Whether the data hold it: a discovery at :data:`FDR`, stable and held."""
        return self.q <= FDR and self.stable and self.held

    @property
    def clock(self) -> bool:
        """Whether the hours of the two closes can make it (:func:`closes.overlaps`, #3882).

        Only daily edges can have it. A Granger test at a lag reads every lag up to it, so the
        overlap at lag 1 reaches each of its lags. Every other method tests one lag at a time.
        """
        return (self.frequency == DAILY and (self.method == GRANGER or self.lag == 1)
                and overlaps(self.source, self.target) is True)  # fmt: skip

    @property
    def usable(self) -> bool:
        """Whether a strategy may rest on it: the data hold it, and no overlap can make it."""
        return self.found and not self.clock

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


def _design(cause: np.ndarray, effect: np.ndarray, lag: int) -> np.ndarray:
    """The regressors of a test: a constant, then the effect's lags 1 to ``lag``, then the cause's.

    Args:
        cause: The source series.
        effect: The target series, on the same times.
        lag: How many lags of each to use.

    Returns:
        One row per time from ``lag`` on, with ``1 + 2 * lag`` columns.
    """
    n = len(effect)
    own = [effect[lag - k : n - k] for k in range(1, lag + 1)]
    other = [cause[lag - k : n - k] for k in range(1, lag + 1)]
    return np.column_stack([np.ones(n - lag), *own, *other])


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
    fitted = OLS(effect[lag:], _design(cause, effect, lag)).fit(
        cov_type=HAC, cov_kwds={"maxlags": lag}
    )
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
    # The sign needs only the coefficients, so a plain least-squares fit stands in for _fit.
    params = np.linalg.lstsq(_design(cause, effect, lag), effect[lag:], rcond=None)[0]
    return _sign_of(float(params[1 + lag :].sum()))


def _split(series: Mapping[str, Sequence[Any]], times: Sequence[str], lags: int,
           holdout: float, periods: int) -> tuple[int, int]:  # fmt: skip
    """Check the series, and split their times into the fit, its periods and the holdout.

    Args:
        series: Each series' values, on the same times.
        times: The times.
        lags: The most lags to test.
        holdout: The share of the times, at the end, kept back.
        periods: The separate periods of the rest.

    Returns:
        The first held-out index, and the length of each period.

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
    return cut, step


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
        :func:`_split` raises ValueError for too few series, uneven lengths or short periods.
    """
    cut, step = _split(series, times, lags, holdout, periods)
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


def _mci(data: np.ndarray, names: Sequence[str], lags: int, parents: Parents | None = None,
         alpha: float = PC_ALPHA, *, val_only: bool = False, pool: Any = None,
         scores: str = DEFAULT_SCORES) -> tuple[dict[str, np.ndarray], dict[int, Any]]:  # fmt: skip
    """PCMCI with ParCorr on one stretch of the data, from lag 1 to ``lags``.

    Args:
        data: Values, one column per series, with :data:`MISSING` for missing entries.
        names: Series names in column order.
        lags: Most lags to test.
        parents: Each series' parents to condition on, or None to run PC1 first.
        alpha: PC1's level for keeping a parent.
        val_only: Skip p-values and intervals when only ``val_matrix`` is needed.
        pool: Optional process pool for target-parallel execution (#971).
        scores: Column score transform, one of :data:`SCORES` (#2990).

    Returns:
        Tigramite's results (``val_matrix``, ``p_matrix`` and ``conf_matrix``) and parents.
    """
    n_jobs = 1 if pool is None else pool._max_workers
    return pcmci_parallel.run_mci(data, names, lags, parents=parents, alpha=alpha,
                                  missing=MISSING, level=LEVEL, jobs=n_jobs,
                                  val_only=val_only, pool=pool, scores=scores)  # fmt: skip


class NoSpread(ValueError):
    """A series with fewer than two distinct values in the fit, which PCMCI can't test."""

    def __init__(self, name: str) -> None:
        """Name the series.

        Args:
            name: The series.
        """
        super().__init__(f"{name} has no spread")
        self.name = name


def _spread(column: np.ndarray) -> bool:
    """Whether a column has two or more distinct values that aren't missing.

    Args:
        column: The values, with :data:`MISSING` for a missing one.

    Returns:
        True when it has.
    """
    return len(set(column[column != MISSING].tolist())) >= 2


def _stretch(data: np.ndarray, names: Sequence[str], lags: int, parents: Parents, *,
             pool: Any = None, scores: str = DEFAULT_SCORES) -> np.ndarray:  # fmt: skip
    """The MCI partial correlations on one stretch, given the parents found on the fit.

    A series with no spread in the stretch is left out, with its parents, so its links are
    NaN. So is every link when fewer than two series remain, or when Tigramite finds no
    sample that all the series of a test share.

    Args:
        data: The stretch's values, one column per series.
        names: The series' names.
        lags: The most lags.
        parents: Each series' parents on the fit, by column.
        pool: Optional process pool for target-parallel execution (#971).
        scores: How to transform each column before ParCorr, one of :data:`SCORES` (#2990).

    Returns:
        The partial correlations, indexed [source, target, lag], NaN where untested.
    """
    out = np.full((len(names), len(names), lags + 1), np.nan)
    keep = [i for i in range(len(names)) if _spread(data[:, i])]
    if len(keep) < 2:
        return out
    at = {old: new for new, old in enumerate(keep)}
    kept = {at[i]: [(at[j], lag) for j, lag in parents[i] if j in at] for i in keep}
    try:
        res, _ = _mci(data[:, keep], [names[i] for i in keep], lags, kept, val_only=True,
                      pool=pool, scores=scores)  # fmt: skip
        val = res["val_matrix"]
    except ValueError:  # Tigramite: no valid samples, when the series share no dates here
        return out
    for a, i in enumerate(keep):
        for b, j in enumerate(keep):
            out[i, j] = val[a, b]
    return out


def _agrees(value: float, sign: int) -> bool:
    """Whether a stretch's partial correlation has the fit's sign. NaN never agrees.

    Args:
        value: The stretch's value, or NaN when the link wasn't tested there.
        sign: The fit's sign.

    Returns:
        True when it was tested and has the same sign.
    """
    return not np.isnan(value) and _sign_of(value) == sign


def pcmci_edges(series: Mapping[str, Sequence[float | None]], times: Sequence[str],
                frequency: str, pairs: Collection[tuple[str, str]] | None = None,
                lags: int = LAGS, holdout: float = HOLDOUT, periods: int = PERIODS,
                alpha: float = PC_ALPHA, *, jobs: int | None = None,
                scores: str = DEFAULT_SCORES) -> list[Edge]:  # fmt: skip
    """Test every link with PCMCI and ParCorr, on all the series at once (#428).

    PC1 finds each series' parents among every series' lags (Runge et al., 2019). MCI tests
    each link given both ends' parents on the fit. A link is ``stable`` when its sign holds
    in each of ``periods`` equal parts. It is ``held`` when its sign holds on the holdout.
    q is Benjamini–Hochberg across every edge returned.

    Args:
        series: Stationary, point-in-time series on the same times (None for missing).
        times: The times, ISO 8601, in order.
        frequency: Their frequency, such as "monthly".
        pairs: The (source, target) pairs to return, or None for every ordered pair.
        lags: The most lags to test.
        holdout: The share of the times, at the end, kept back.
        periods: The separate periods of the rest.
        alpha: PC1's level for keeping a parent.
        jobs: Worker processes for target-parallel PCMCI, or None for automatic (#971).
        scores: Column score transform, one of :data:`SCORES` (#2990).

    Returns:
        One edge per pair and lag, with partial correlation size and :data:`LEVEL` error.

    Raises:
        NoSpread: A series has fewer than two distinct values in the fit.
    """
    cut, step = _split(series, times, lags, holdout, periods)
    names = list(series)
    data = np.array([[MISSING if v is None else v for v in series[n]] for n in names]).T
    for i, name in enumerate(names):
        if not _spread(data[:cut, i]):
            raise NoSpread(name)
    count = pcmci_parallel.workers(len(names), jobs)
    cm = pcmci_parallel.make_pool(count) if count > 1 else contextlib.nullcontext()
    with cm as active:
        fit, parents = _mci(data[:cut], names, lags, alpha=alpha, pool=active, scores=scores)
        parts = [
            _stretch(data[i * step : (i + 1) * step], names, lags, parents, pool=active,
                     scores=scores) for i in range(periods)
        ]  # fmt: skip
        after = _stretch(data[cut:], names, lags, parents, pool=active, scores=scores)
    z = float(norm.ppf(0.5 + LEVEL / 2))
    found = []
    for i, source in enumerate(names):
        for j, target in enumerate(names):
            if i == j or (pairs is not None and (source, target) not in pairs):
                continue
            for lag in range(1, lags + 1):
                size = float(fit["val_matrix"][i, j, lag])
                low, high = fit["conf_matrix"][i, j, lag]
                sign = _sign_of(size)
                stable = all(_agrees(float(v[i, j, lag]), sign) for v in parts)
                held = _agrees(float(after[i, j, lag]), sign)
                found.append((source, target, lag, sign, size, float(high - low) / (2 * z),
                              float(fit["p_matrix"][i, j, lag]), stable, held))  # fmt: skip
    qs = bh([f[6] for f in found]) if found else []
    # bh gives one q per p, so a mutant of strict is equivalent.
    pairs_q = zip(found, qs, strict=True)  # pragma: no mutate
    return [Edge(s, t, "pcmci", lag, sign, size, error, p, q, frequency, times[0],
                 times[cut - 1], stable, held)
            for (s, t, lag, sign, size, error, p, stable, held), q in pairs_q]  # fmt: skip


@dataclass(frozen=True)
class Comparison:
    """How two methods' usable edges agree, pair by pair (#428).

    Attributes:
        both: The (source, target) pairs that both methods find.
        only_first: The pairs only the first method finds.
        only_second: The pairs only the second method finds.
        same_sign: Of ``both``, the pairs whose strongest edges have the same sign.
        same_lag: Of ``both``, the pairs whose strongest edges have the same lag.
    """

    both: list[tuple[str, str]]
    only_first: list[tuple[str, str]]
    only_second: list[tuple[str, str]]
    same_sign: list[tuple[str, str]]
    same_lag: list[tuple[str, str]]


def _strongest(edges: Sequence[Edge]) -> dict[tuple[str, str], Edge]:
    """Each pair's usable edge with the lowest p-value.

    Args:
        edges: One method's edges.

    Returns:
        The edge of each pair that has a usable one.
    """
    best: dict[tuple[str, str], Edge] = {}
    for e in edges:
        if e.usable and ((e.source, e.target) not in best or e.p < best[e.source, e.target].p):
            best[e.source, e.target] = e
    return best


def compare(first: Sequence[Edge], second: Sequence[Edge]) -> Comparison:
    """Which pairs two methods find, such as Granger and PCMCI, and whether they agree.

    A pair is found when it has a usable edge (:attr:`Edge.usable`) at any lag. Where both
    find it, their strongest edges, by p-value, are compared for sign and lag.

    Args:
        first: One method's edges.
        second: The other's.

    Returns:
        The comparison, each list sorted.
    """
    a, b = _strongest(first), _strongest(second)
    both = sorted(set(a) & set(b))
    return Comparison(both, sorted(set(a) - set(b)), sorted(set(b) - set(a)),
                      [k for k in both if a[k].sign == b[k].sign],
                      [k for k in both if a[k].lag == b[k].lag])  # fmt: skip
