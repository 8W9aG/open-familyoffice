"""Market conditions from public factors, fitted on the past only (#328).

Botte and Bao label each day with one of four market conditions, from a Gaussian mixture
fitted on the whole sample (``docs/literature/regime-modeling-gmm.md``). Every label is then
in sample. Here the models are refitted on an expanding window, and each period is labelled
with parameters fitted on the periods before the refit only (:func:`labels`).

Two models, each with one diagonal Gaussian per condition, fitted by EM:

- **The mixture** (``memory=False``) has no memory. A period's condition is the posterior
  given that period's factors.
- **The hidden Markov model** (``memory=True``) has a transition matrix. A period's condition
  is the forward filter's probability, from the factors up to that period. The smoothed
  probabilities use later data, so they are never returned (``docs/literature/hmmlearn.md``).

A fit has no seed. The first fit's EM starts from the periods split into quantiles of a
turbulence score, and each refit starts from the last fit. After each fit, the conditions
are sorted by their variance relative to the data's, so condition 0 is always the calmest.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import cast

import numpy as np

STATES = 4  # Botte and Bao's number of conditions, fixed before any run
REFIT = 63  # the periods between refits: a quarter of trading days
FIRST = 252  # the periods a first fit needs: a year of trading days
ITERATIONS = 100  # EM's most iterations in one fit
TOLERANCE = 1e-6  # EM stops when the log-likelihood gains less than this share
FLOOR = 1e-4  # a condition's smallest variance, as a share of the factor's own
STAY = 0.9  # the first fit's chance of staying in a condition


@dataclass(frozen=True, eq=False)
class Fit:
    """A fitted model of market conditions, with condition 0 the calmest.

    Attributes:
        weights: The mixture's weights, or the Markov model's first-period probabilities.
        transitions: The Markov model's transition matrix, row to column. None for the mixture.
        means: Each condition's mean of each factor.
        variances: Each condition's variance of each factor.
    """

    weights: np.ndarray
    transitions: np.ndarray | None
    means: np.ndarray
    variances: np.ndarray


def _log_densities(fit: Fit, x: np.ndarray) -> np.ndarray:
    """The log density of each period's factors under each condition.

    Args:
        fit: The model.
        x: The factors, one row per period.

    Returns:
        One row per period, one column per condition.
    """
    v = fit.variances
    squares = ((x[:, None, :] - fit.means[None, :, :]) ** 2 / v[None, :, :]).sum(axis=2)
    logs: np.ndarray = -0.5 * (squares + np.log(2 * np.pi * v).sum(axis=1)[None, :])
    return logs


def _scaled(fit: Fit, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The densities, each row scaled by its largest, and the log of each scale.

    Args:
        fit: The model.
        x: The factors, one row per period.

    Returns:
        The scaled densities, and each row's log scale.
    """
    logs = _log_densities(fit, x)
    top = logs.max(axis=1)
    return np.exp(logs - top[:, None]), top


def _forward(weights: np.ndarray, transitions: np.ndarray,
             b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The forward filter: each period's condition given the periods up to it.

    Args:
        weights: The Markov model's first-period probabilities.
        transitions: Its transition matrix.
        b: The scaled densities, from :func:`_scaled`.

    Returns:
        The filtered probabilities, one row per period, and each period's normaliser.
    """
    alpha, norms = np.empty_like(b), np.empty(len(b))
    prior = weights
    for t in range(len(b)):
        a = prior * b[t]
        norms[t] = a.sum()
        alpha[t] = a / norms[t]
        prior = alpha[t] @ transitions
    return alpha, norms


def filtered(fit: Fit, rows: Sequence[Sequence[float]]) -> np.ndarray:
    """Each period's probability of each condition, from the factors up to that period.

    Args:
        fit: The model.
        rows: The factors, one row per period, in time order.

    Returns:
        One row per period, one column per condition, each row summing to 1.
    """
    b, _ = _scaled(fit, np.asarray(rows, dtype=float))  # pragma: no mutate, equivalent: cast
    if fit.transitions is None:
        p: np.ndarray = fit.weights * b
        posterior: np.ndarray = p / p.sum(axis=1, keepdims=True)
        return posterior
    return _forward(fit.weights, fit.transitions, b)[0]


def _expect(fit: Fit, x: np.ndarray) -> tuple[np.ndarray, np.ndarray | None, float]:
    """EM's E-step: each period's condition given all the periods, the transitions, the fit.

    Inside a fit this uses the whole of ``x``, which is only the data before the refit.

    Args:
        fit: The model.
        x: The factors, one row per period.

    Returns:
        Each period's posterior, the summed expected transitions (None for the mixture), and
        the log-likelihood.
    """
    b, top = _scaled(fit, x)
    if fit.transitions is None:
        p = fit.weights * b
        norms = p.sum(axis=1)
        return p / norms[:, None], None, float(np.log(norms).sum() + top.sum())
    alpha, norms = _forward(fit.weights, fit.transitions, b)
    beta, ahead = np.ones_like(b), np.empty_like(b)
    for t in range(len(b) - 2, -1, -1):
        ahead[t] = b[t + 1] * beta[t + 1] / norms[t + 1]
        beta[t] = fit.transitions @ ahead[t]
    moves = fit.transitions * (alpha[:-1].T @ ahead[:-1])
    gamma = alpha * beta
    gamma /= gamma.sum(axis=1, keepdims=True)
    return gamma, moves, float(np.log(norms).sum() + top.sum())


def _maximise(fit: Fit, x: np.ndarray, gamma: np.ndarray, moves: np.ndarray | None,
              floor: np.ndarray) -> Fit:  # fmt: skip
    """EM's M-step: the parameters that the posteriors make most likely.

    A condition with no weight keeps its means and variances.

    Args:
        fit: The model before the step.
        x: The factors, one row per period.
        gamma: Each period's posterior.
        moves: The summed expected transitions, or None for the mixture.
        floor: Each factor's smallest variance.

    Returns:
        The new model.
    """
    mass = gamma.sum(axis=0)
    used = mass > 1e-9  # pragma: no mutate, equivalent: a mass of exactly 1e-9 never occurs
    safe = np.where(used, mass, 1.0)[:, None]  # pragma: no mutate, equivalent: unused is kept
    means = np.where(used[:, None], gamma.T @ x / safe, fit.means)
    spread = gamma.T @ x**2 / safe - means**2
    variances = np.maximum(np.where(used[:, None], spread, fit.variances), floor)
    if moves is None:
        return Fit(mass / mass.sum(), None, means, variances)
    rows = moves.sum(axis=1, keepdims=True)
    # Moves come only from the Markov model, so it has transitions.
    before = cast("np.ndarray", fit.transitions)  # pragma: no mutate, equivalent: a type hint
    transitions = np.where(rows > 0, moves / np.where(rows > 0, rows, 1.0), before)
    return Fit(gamma[0], transitions, means, variances)


def _start(x: np.ndarray, k: int, memory: bool, floor: np.ndarray) -> Fit:
    """EM's first model: the periods split into k quantiles of a turbulence score.

    The score is a period's sum of squared standardised factors, so the first condition
    holds the calmest periods.

    Args:
        x: The factors, one row per period.
        k: The number of conditions.
        memory: Whether the model is the Markov model.
        floor: Each factor's smallest variance.

    Returns:
        The model.
    """
    z = (x - x.mean(axis=0)) / np.sqrt(np.maximum(x.var(axis=0), floor))
    order = np.argsort((z**2).sum(axis=1), kind="stable")  # pragma: no mutate, equivalent: ties
    groups = np.array_split(order, k)
    means = np.array([x[g].mean(axis=0) for g in groups])
    variances = np.maximum(np.array([x[g].var(axis=0) for g in groups]), floor)
    weights = np.full(k, 1 / k)
    if not memory:
        return Fit(weights, None, means, variances)
    transitions = np.full((k, k), (1 - STAY) / (k - 1))
    np.fill_diagonal(transitions, STAY)
    return Fit(weights, transitions, means, variances)


def _sort(fit: Fit, scale: np.ndarray) -> Fit:
    """The model with its conditions in order of variance relative to the data's.

    Args:
        fit: The model.
        scale: Each factor's variance in the data.

    Returns:
        The same model, with condition 0 the calmest.
    """
    relative = (fit.variances / scale).sum(axis=1)
    order = np.argsort(relative, kind="stable")  # pragma: no mutate, equivalent: only ties
    moves = None if fit.transitions is None else fit.transitions[np.ix_(order, order)]
    return Fit(fit.weights[order], moves, fit.means[order], fit.variances[order])


def fit(rows: Sequence[Sequence[float]], k: int, memory: bool, start: Fit | None = None) -> Fit:
    """Fit k market conditions to some factors by EM.

    Args:
        rows: The factors, one row per period, in time order.
        k: The number of conditions, at least 2.
        memory: True for the hidden Markov model, False for the mixture.
        start: A model to start EM from, such as the last refit's. None starts from the
            quantiles of a turbulence score.

    Returns:
        The model, with its conditions sorted so that condition 0 is the calmest.

    Raises:
        ValueError: ``k`` is below 2, or there are fewer than k periods.
    """
    if k < 2:
        raise ValueError(f"k {k}: need at least 2 conditions")
    x = np.asarray(rows, dtype=float)  # pragma: no mutate, equivalent: the arithmetic casts
    if len(x) < k:
        raise ValueError(f"{len(x)} period(s): {k} conditions need at least {k}")
    scale = np.maximum(x.var(axis=0), 1e-12)
    floor = FLOOR * scale
    model, last = start or _start(x, k, memory, floor), -np.inf
    for _ in range(ITERATIONS):
        gamma, moves, loglik = _expect(model, x)
        model = _maximise(model, x, gamma, moves, floor)
        if loglik - last < TOLERANCE * abs(loglik):
            break
        last = loglik
    return _sort(model, scale)


def labels(rows: Sequence[Sequence[float]], memory: bool, k: int = STATES,
           first: int = FIRST, step: int = REFIT) -> list[int | None]:  # fmt: skip
    """Each period's most likely condition, from a model fitted on earlier periods only.

    At each refit, at period ``first`` and every ``step`` periods after, the model is fitted
    on the periods before the refit. The periods from the refit to the next one are labelled
    with it, each from the factors up to that period. So a label never changes when later
    periods are added.

    Args:
        rows: The factors, one row per period, in time order.
        memory: True for the hidden Markov model, False for the mixture.
        k: The number of conditions.
        first: The first period labelled. The first fit sees the periods before it.
        step: The periods between refits, at least 1.

    Returns:
        One label per period, from 0 (the calmest) to k − 1, or None before ``first``.

    Raises:
        ValueError: ``step`` is below 1, or ``first`` is below k.
    """
    if step < 1:
        raise ValueError(f"step {step}: need at least 1")
    if first < k:
        raise ValueError(f"first {first}: a fit of {k} conditions needs at least {k} periods")
    out: list[int | None] = [None] * len(rows)
    model = None
    for r in range(first, len(rows), step):
        model = fit(rows[:r], k, memory, model)
        end = min(r + step, len(rows))
        p = filtered(model, rows[:end])
        for t in range(r, end):
            out[t] = int(np.argmax(p[t]))
    return out
