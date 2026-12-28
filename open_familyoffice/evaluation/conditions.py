"""Market conditions from public factors, fitted on the past only (#328).

Botte and Bao label each day with one of four market conditions. Their Gaussian mixture is
fitted on the whole sample, so every label is in sample (``regime-modeling-gmm.md``).

Here the models are refitted on an expanding window (:func:`labels`). Each period is
labelled with parameters fitted on earlier periods only.

Two models, each with one diagonal Gaussian per condition, fitted by EM:

- **The mixture** (``memory=False``) has no memory. A period's condition is the posterior
  given that period's factors.
- **The hidden Markov model** (``memory=True``) has a transition matrix. A period's condition
  is the forward filter's probability, from the factors up to that period. The smoothed
  probabilities use later data, so they are never returned (``docs/literature/hmmlearn.md``).
  Its probabilities are kept as natural logarithms. A small transition stored as a plain
  float underflows to exactly 0, and EM can never raise a 0 again (#4620).

A fit has no seed. The first fit's EM starts from the periods split into quantiles of a
turbulence score, and each refit starts from the last fit. After each fit, the conditions
are sorted by their variance relative to the data's, so condition 0 is always the calmest.

:class:`Expanding` does the refits one period at a time, so a backtest can extend it as its
feed grows. :func:`labels` and the rule's ``regime`` and ``calm`` inputs (#1532) both use it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import NamedTuple, cast

import numpy as np

from open_familyoffice.units import Source

# The factors that the rule's regime inputs and the ticker profiles read (#1532, #1706).
FACTORS = (Source("fred", "VIXCLS"), Source("fred", "T10Y2Y"))
# The models by the name that a rule gives, and whether each has memory (a Markov chain).
MODELS = {"mixture": False, "markov": True}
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
        weights: The mixture's weights, or the logs of the Markov model's first-period
            probabilities.
        log_transitions: The logs of the Markov model's transition matrix, row to column.
            None for the mixture.
        means: Each condition's mean of each factor.
        variances: Each condition's variance of each factor.
    """

    weights: np.ndarray
    log_transitions: np.ndarray | None
    means: np.ndarray
    variances: np.ndarray


class Moves(NamedTuple):
    """What the Markov model's M-step needs beside the posteriors, as logs.

    Attributes:
        first: The first period's posterior.
        sums: The summed expected transitions, row to column.
    """

    first: np.ndarray
    sums: np.ndarray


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


def _ahead(log_alpha: np.ndarray, log_transitions: np.ndarray) -> np.ndarray:
    """The next period's log probabilities, before its factors.

    Args:
        log_alpha: This period's filtered log probabilities.
        log_transitions: The logs of the transition matrix.

    Returns:
        One log probability per condition.
    """
    out: np.ndarray = np.logaddexp.reduce(log_alpha[:, None] + log_transitions)
    return out


def _forward(log_weights: np.ndarray, log_transitions: np.ndarray,
             logs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The forward filter: each period's condition given the periods up to it.

    Args:
        log_weights: The logs of the Markov model's first-period probabilities.
        log_transitions: The logs of its transition matrix.
        logs: The log densities, from :func:`_log_densities`.

    Returns:
        The filtered log probabilities, one row per period, and the log of each period's
        normaliser.
    """
    alpha, norms = np.empty_like(logs), np.empty(len(logs))
    prior = log_weights
    for t in range(len(logs)):
        a = prior + logs[t]
        norms[t] = np.logaddexp.reduce(a)
        alpha[t] = a - norms[t]
        prior = _ahead(alpha[t], log_transitions)
    return alpha, norms


def filtered(fit: Fit, rows: Sequence[Sequence[float]]) -> np.ndarray:
    """Each period's probability of each condition, from the factors up to that period.

    Args:
        fit: The model.
        rows: The factors, one row per period, in time order.

    Returns:
        One row per period, one column per condition, each row summing to 1.
    """
    x = np.asarray(rows, dtype=float)  # pragma: no mutate, equivalent: the arithmetic casts
    if fit.log_transitions is None:
        p: np.ndarray = fit.weights * _scaled(fit, x)[0]
        posterior: np.ndarray = p / p.sum(axis=1, keepdims=True)
        return posterior
    alpha, _norms = _forward(fit.weights, fit.log_transitions, _log_densities(fit, x))
    found: np.ndarray = np.exp(alpha)
    return found


def _expect(fit: Fit, x: np.ndarray) -> tuple[np.ndarray, Moves | None, float]:
    """EM's E-step: each period's condition given all the periods, the transitions, the fit.

    Inside a fit this uses the whole of ``x``, which is only the data before the refit.

    Args:
        fit: The model.
        x: The factors, one row per period.

    Returns:
        Each period's posterior, the expected transitions (None for the mixture), and the
        log-likelihood.
    """
    if fit.log_transitions is None:
        b, top = _scaled(fit, x)
        p = fit.weights * b
        norms = p.sum(axis=1)
        return p / norms[:, None], None, float(np.log(norms).sum() + top.sum())
    logs = _log_densities(fit, x)
    alpha, norms = _forward(fit.weights, fit.log_transitions, logs)
    beta, ahead = np.zeros_like(logs), np.empty_like(logs)
    for t in reversed(range(len(logs) - 1)):
        ahead[t] = logs[t + 1] + beta[t + 1] - norms[t + 1]
        beta[t] = np.logaddexp.reduce(fit.log_transitions + ahead[t], axis=1)
    pairs = alpha[:-1, :, None] + fit.log_transitions + ahead[:-1, None, :]
    gamma = alpha + beta  # sums to 1 already, because ``ahead`` has the filter's normalisers
    moves = Moves(gamma[0], np.logaddexp.reduce(pairs))
    return np.exp(gamma), moves, float(norms.sum())


def _maximise(fit: Fit, x: np.ndarray, gamma: np.ndarray, moves: Moves | None,
              floor: np.ndarray) -> Fit:  # fmt: skip
    """EM's M-step: the parameters that the posteriors make most likely.

    A condition with no weight keeps its means and variances.

    Args:
        fit: The model before the step.
        x: The factors, one row per period.
        gamma: Each period's posterior.
        moves: The expected transitions, or None for the mixture.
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
    rows = np.logaddexp.reduce(moves.sums, axis=1, keepdims=True)
    # Moves come only from the Markov model, so it has transitions.
    before = cast("np.ndarray", fit.log_transitions)  # pragma: no mutate, equivalent: a type hint
    seen = rows > -np.inf
    safe_rows = np.where(seen, rows, 0.0)  # pragma: no mutate, equivalent: unseen is kept
    log_transitions = np.where(seen, moves.sums - safe_rows, before)
    return Fit(moves.first, log_transitions, means, variances)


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
    return Fit(np.log(weights), np.log(transitions), means, variances)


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
    moves = None if fit.log_transitions is None else fit.log_transitions[np.ix_(order, order)]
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
        ValueError: ``k`` is below 2, there are fewer than k periods, or a step of EM gives a
            number that is not finite, such as from a factor that is not a number.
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
        if not np.isfinite([loglik, *model.means.flat, *model.variances.flat]).all():
            raise ValueError(f"the fit of {k} conditions on {len(x)} periods is not finite")
        if loglik - last < TOLERANCE * abs(loglik):
            break
        last = loglik
    return _sort(model, scale)


@dataclass
class Expanding:
    """The filtered probabilities of each period, from models fitted on earlier periods only.

    :meth:`add` takes the periods one at a time. At period ``first``, and every ``step``
    periods after, the model is fitted again on the periods before. Each period's
    probabilities come from the last fit and the factors up to that period. So a period's
    probabilities never change when later periods are added.

    Attributes:
        memory: True for the hidden Markov model, False for the mixture.
        k: The number of conditions.
        first: The first period with probabilities. The first fit sees the periods before it.
        step: The periods between refits.
        rows: The factors added so far.
        probabilities: Each period's probabilities, or None before ``first``.
        model: The last fit, or None before ``first``.
        prior: The Markov model's log probabilities for the next period, before its factors.
    """

    memory: bool
    k: int = STATES
    first: int = FIRST
    step: int = REFIT
    rows: list[Sequence[float]] = field(default_factory=list)
    probabilities: list[np.ndarray | None] = field(default_factory=list)
    model: Fit | None = None
    prior: np.ndarray | None = None

    def __post_init__(self) -> None:
        """Check the refit schedule.

        Raises:
            ValueError: ``step`` is below 1, or ``first`` is below k.
        """
        if self.step < 1:
            raise ValueError(f"step {self.step}: need at least 1")
        if self.first < self.k:
            raise ValueError(f"first {self.first}: a fit of {self.k} conditions needs at least "
                             f"{self.k} periods")  # fmt: skip

    def _refit(self) -> None:
        """Fit the model on the rows so far, and run its filter up to the last of them."""
        self.model = fit(self.rows, self.k, self.memory, self.model)
        moves = self.model.log_transitions
        if moves is not None:
            x = np.asarray(self.rows, dtype=float)  # pragma: no mutate, equivalent: casts
            logs = _log_densities(self.model, x)
            self.prior = _ahead(_forward(self.model.weights, moves, logs)[0][-1], moves)

    def add(self, row: Sequence[float]) -> np.ndarray | None:
        """Add the next period, and give its probabilities.

        Args:
            row: The period's factors.

        Returns:
            One probability per condition, condition 0 the calmest, or None before ``first``.
        """
        t = len(self.rows)
        if t >= self.first and (t - self.first) % self.step == 0:
            self._refit()
        self.rows.append(row)
        model = self.model
        if model is None:
            self.probabilities.append(None)
            return None
        x = np.asarray([row], dtype=float)  # pragma: no mutate, equivalent: arithmetic casts
        if model.log_transitions is None:
            a = model.weights * _scaled(model, x)[0][0]
            p: np.ndarray = a / a.sum()
        else:
            prior = cast("np.ndarray", self.prior)  # pragma: no mutate, equivalent: a type hint
            logs = prior + _log_densities(model, x)[0]  # the refit set the prior before any row
            logs -= np.logaddexp.reduce(logs)
            self.prior = _ahead(logs, model.log_transitions)
            p = np.exp(logs)
        self.probabilities.append(p)
        return p


def probabilities(rows: Sequence[Sequence[float]], memory: bool, k: int = STATES,
                  first: int = FIRST, step: int = REFIT) -> list[np.ndarray | None]:  # fmt: skip
    """Each period's filtered probabilities, from a model fitted on earlier periods only.

    Args:
        rows: The factors, one row per period, in time order.
        memory: True for the hidden Markov model, False for the mixture.
        k: The number of conditions.
        first: The first period with probabilities. The first fit sees the periods before it.
        step: The periods between refits, at least 1.

    Returns:
        One row of k probabilities per period, or None before ``first`` (:class:`Expanding`).
        :class:`Expanding` raises ValueError when ``step`` is below 1 or ``first`` below k.
    """
    run = Expanding(memory, k, first, step)
    for row in rows:
        run.add(row)
    return run.probabilities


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
        :class:`Expanding` raises ValueError when ``step`` is below 1 or ``first`` below k.
    """
    return [None if p is None else int(np.argmax(p))
            for p in probabilities(rows, memory, k, first, step)]  # fmt: skip
