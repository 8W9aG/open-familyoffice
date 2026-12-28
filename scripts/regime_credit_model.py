"""The regime model of ``conditions.py`` in log space, with any factors, for #4608.

Since #4620, ``conditions.py`` works in log space too, and gives this module's labels. This
one stays because it compiles, and the study fits 105 models. When the study ran,
``conditions.fit`` worked with probabilities, and a transition that fell below the smallest
float became exactly 0. EM could never raise it again. With the VIX and the term spread, that
changed the label of 14% of the days. With a credit spread too, the backward pass divided by 0
and the fit was not a number. Here the filter, the backward pass and the transitions are
logarithms, so nothing falls to 0. All else is the same: the start, the M-step, the stopping
rule, the order of the conditions and the settings, which come from ``conditions``. On factors
that do not underflow, the two give the same probabilities (``tests/test_regime_credit.py``).

The loops compile when numba is installed (``uv run --with numba``). Without it they are plain
Python, with the same result.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from typing import Any, cast

import numpy as np

from open_familyoffice.evaluation import conditions

try:
    from numba import njit
except ImportError:  # the project does not depend on numba

    def njit(f: Callable[..., Any]) -> Callable[..., Any]:
        """The function itself, when numba is not installed.

        Args:
            f: The function.

        Returns:
            The same function.
        """
        return f


Array = np.ndarray


@dataclass(frozen=True, eq=False)
class Model:
    """A fitted Markov model, with condition 0 the calmest.

    Attributes:
        weights: The log probability of each condition in the first period.
        moves: The log of the transition matrix, row to column.
        means: Each condition's mean of each factor.
        variances: Each condition's variance of each factor.
    """

    weights: Array
    moves: Array
    means: Array
    variances: Array


@njit  # type: ignore[untyped-decorator, unused-ignore]
def log_sum(v: Array) -> float:
    """The log of the sum of the exponentials.

    Args:
        v: The logs.

    Returns:
        The log of their sum, minus infinity when each one is.
    """
    top = v.max()
    if top == -np.inf:
        return float(top)
    return float(top + np.log(np.exp(v - top).sum()))


@njit  # type: ignore[untyped-decorator, unused-ignore]
def forward(weights: Array, moves: Array, b: Array) -> tuple[Array, float]:
    """The forward filter: each period's condition given the periods up to it.

    Args:
        weights: The first period's log probabilities.
        moves: The log transitions.
        b: The log densities, one row per period.

    Returns:
        The filtered log probabilities, and the log-likelihood.
    """
    n, k = b.shape
    alpha, prior, v, loglik = np.zeros((n, k)), weights.copy(), np.zeros(k), 0.0
    for t in range(n):
        alpha[t] = prior + b[t]
        norm = log_sum(alpha[t])
        alpha[t] -= norm
        loglik += norm
        for j in range(k):
            for i in range(k):
                v[i] = alpha[t, i] + moves[i, j]
            prior[j] = log_sum(v)
    return alpha, loglik


@njit  # type: ignore[untyped-decorator, unused-ignore]
def backward(moves: Array, b: Array, alpha: Array) -> tuple[Array, Array]:
    """Each period's condition given all the periods, and the expected transitions.

    Args:
        moves: The log transitions.
        b: The log densities.
        alpha: The filtered log probabilities.

    Returns:
        The posteriors and the summed expected transitions, as logs.
    """
    n, k = b.shape
    gamma, sums = alpha.copy(), np.full((k, k), -np.inf)
    beta, v, pair = np.zeros(k), np.zeros(k), np.zeros((k, k))
    for t in range(n - 2, -1, -1):
        ahead = b[t + 1] + beta
        for i in range(k):
            for j in range(k):
                v[j] = moves[i, j] + ahead[j]
                pair[i, j] = alpha[t, i] + v[j]
            beta[i] = log_sum(v)
        beta -= beta.max()
        norm = log_sum(pair.ravel())
        for i in range(k):
            for j in range(k):
                sums[i, j] = np.logaddexp(sums[i, j], pair[i, j] - norm)
        gamma[t] = alpha[t] + beta
        gamma[t] -= log_sum(gamma[t])
    return gamma, sums


def densities(model: Model, x: Array) -> Array:
    """The log density of each period's factors under each condition.

    Args:
        model: The model.
        x: The factors, one row per period.

    Returns:
        One row per period, one column per condition.
    """
    plain = conditions.Fit(np.exp(model.weights), None, model.means, model.variances)
    return conditions._log_densities(plain, x)


def fit(x: Array, start: Model | None = None) -> Model:
    """``conditions.fit`` for the Markov model, in log space.

    Args:
        x: The factors, one row per period.
        start: The last refit's model, or None.

    Returns:
        The model, with condition 0 the calmest.
    """
    scale = np.maximum(x.var(axis=0), 1e-12)
    floor = conditions.FLOOR * scale
    model = start
    if model is None:
        first = conditions._start(x, conditions.STATES, True, floor)
        # The start with memory always has transitions, and its probabilities are logs already.
        moves = cast("Array", first.log_transitions)
        model = Model(first.weights, moves, first.means, first.variances)
    last = -np.inf
    for _ in range(conditions.ITERATIONS):
        b = densities(model, x)
        alpha, loglik = forward(model.weights, model.moves, b)
        gamma, sums = backward(model.moves, b, alpha)
        plain = conditions.Fit(np.exp(model.weights), None, model.means, model.variances)
        new = conditions._maximise(plain, x, np.exp(gamma), None, floor)
        moves = sums - np.array([log_sum(row) for row in sums])[:, None]
        model = Model(gamma[0], moves, new.means, new.variances)
        if loglik - last < conditions.TOLERANCE * abs(loglik):
            break
        last = loglik
    order = np.argsort((model.variances / scale).sum(axis=1), kind="stable")
    return Model(model.weights[order], model.moves[np.ix_(order, order)], model.means[order],
                 model.variances[order])  # fmt: skip


def refits(rows: Sequence[Sequence[float]]) -> Iterator[tuple[int, Array]]:
    """Each refit's filtered probabilities of every period that it can see.

    A refit is on the periods before it, and holds up to the next one. Its probabilities of
    all the periods use one numbering of the conditions, which the next refit can change.

    Args:
        rows: The factors, one row per period, in time order.

    Yields:
        The refit's first period, and its probabilities of each period up to its last.
    """
    x = np.asarray(rows, dtype=float)
    model = None
    for t in range(conditions.FIRST, len(x), conditions.REFIT):
        model = fit(x[:t], model)
        b = densities(model, x[: t + conditions.REFIT])
        yield t, np.exp(forward(model.weights, model.moves, b)[0])


def probabilities(rows: Sequence[Sequence[float]]) -> list[Array | None]:
    """Each period's filtered probabilities, from a model fitted on earlier periods only.

    Args:
        rows: The factors, one row per period, in time order.

    Returns:
        One row of probabilities per period, or None before ``conditions.FIRST``.
    """
    out: list[Array | None] = [None] * min(len(rows), conditions.FIRST)
    for t, seen in refits(rows):
        out.extend(seen[t:])
    return out


def plain_refits(rows: Sequence[Sequence[float]]) -> Iterator[tuple[int, Array]]:
    """:func:`refits` with ``conditions.fit``, which underflowed until #4620.

    So the paper's model V0 comes only from a commit before that fix, such as 7ca60916f.

    Args:
        rows: The factors, one row per period, in time order.

    Yields:
        What :func:`refits` yields.
    """
    x = np.asarray(rows, dtype=float)
    model = None
    for t in range(conditions.FIRST, len(x), conditions.REFIT):
        model = conditions.fit(x[:t].tolist(), conditions.STATES, True, model)
        yield t, conditions.filtered(model, x[: t + conditions.REFIT].tolist())


def histories(found: Iterable[tuple[int, Array]], at: Sequence[int]) -> dict[int, Array]:
    """What the model in force at each block's start says of all the blocks up to it.

    Args:
        found: The refits (:func:`refits`).
        at: The last period visible at the start of each block, never falling.

    Returns:
        For each block after the first refit, by its place: one row of probabilities per block
        up to it, all from one fit.
    """
    out = {}
    for t, seen in found:
        for i, period in enumerate(at):
            if t <= period < len(seen):
                out[i] = seen[list(at[: i + 1])].astype(np.float32)
    return out
