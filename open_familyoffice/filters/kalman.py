"""A causal Kalman filter for regressions whose coefficients drift (#3787).

The model is ``y_t = x_t · b_t + e_t``, where each coefficient of ``b`` is a random walk. All
variances are in units of the variance of ``e``, so the filter needs no scale. It estimates
that variance from its own past forecast errors.

- :class:`Kalman` is the filter: :meth:`Kalman.forecast`, then :meth:`Kalman.update`.
- :func:`run` filters whole series, many at once.
- :func:`select` also picks how fast the coefficients drift, at each time, by the likelihood of
  the data before that time.

A regression with only a constant is the local level model, an adaptive mean.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np


def drift(memory: float, moment: float) -> float:
    """The drift variance at which the filter remembers about ``memory`` observations.

    In the steady state of one coefficient, each update moves it 1/``memory`` of the way to the
    newest observation, when ``memory`` is large. So it compares with a window's length.

    Args:
        memory: The memory, in observations. ``math.inf`` gives a constant coefficient.
        moment: The mean square of the coefficient's regressor.

    Returns:
        The variance of the coefficient's step, in units of the noise's variance.

    Raises:
        ValueError: ``memory`` or ``moment`` isn't positive.
    """
    if memory <= 0 or moment <= 0:
        raise ValueError(f"memory {memory} and moment {moment}: both must be positive")
    return 1 / (memory * memory * moment)


class Kalman:
    """The filter's state for N series with K coefficients each.

    Attributes:
        mean: Each series' coefficients, N by K, from the data so far.
        cov: Their covariance, N by K by K, in units of the noise's variance.
    """

    def __init__(self, mean: np.ndarray, variance: np.ndarray, drifts: np.ndarray) -> None:
        """Start from a prior.

        Args:
            mean: The prior mean of the coefficients, N by K.
            variance: The prior variance of each coefficient, N by K.
            drifts: The variance of each coefficient's step (:func:`drift`), N by K.
        """
        self.mean = np.array(mean, dtype=float)
        self.cov = np.einsum("nk,kj->nkj", np.asarray(variance, dtype=float),
                             np.eye(self.mean.shape[1]))  # fmt: skip
        self._drifts = np.einsum("nk,kj->nkj", np.asarray(drifts, dtype=float),
                                 np.eye(self.mean.shape[1]))  # fmt: skip

    def forecast(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The next observation's forecast, before it is seen.

        Args:
            x: The regressors, N by K.

        Returns:
            Each series' forecast, and its variance in units of the noise's variance.
        """
        spread = np.einsum("nk,nkj,nj->n", x, self.cov + self._drifts, x)
        return np.einsum("nk,nk->n", x, self.mean), spread + 1

    def update(self, y: np.ndarray, x: np.ndarray) -> None:
        """Take one step of the random walk, then learn from an observation.

        Args:
            y: Each series' observation. A series whose ``y`` or ``x`` is NaN keeps its state,
                as if the time had not passed for it.
            x: The regressors, N by K.
        """
        seen = np.isfinite(y) & np.isfinite(x).all(axis=1)
        forecast, scale = self.forecast(x)
        prior = self.cov + self._drifts
        gain = np.einsum("nkj,nj->nk", prior, x) / scale[:, None]
        mean = self.mean + gain * (y - forecast)[:, None]
        cov = prior - np.einsum("nk,nj,n->nkj", gain, gain, scale)
        self.mean = np.where(seen[:, None], mean, self.mean)
        self.cov = np.where(seen[:, None, None], cov, self.cov)


@dataclass(frozen=True)
class Path:
    """A filter's outputs at each time t, each from the data before t.

    Attributes:
        coefficients: T by N by K.
        forecast: T by N: the forecast of ``y``, which also reads ``x`` at t.
        scale: T by N: the forecast's variance, in units of the noise's variance.
        noise: T by N: the noise's variance. It is NaN before the first observation.
        score: T by N: the log-likelihood of the data before t, up to a constant.
    """

    coefficients: np.ndarray
    forecast: np.ndarray
    scale: np.ndarray
    noise: np.ndarray
    score: np.ndarray


def _before(values: np.ndarray) -> np.ndarray:
    """The running sum before each time, with a NaN counted as 0.

    Args:
        values: T by N.

    Returns:
        T by N. The first row is 0.
    """
    total = np.cumsum(np.nan_to_num(values), axis=0)
    return np.vstack([np.zeros((1, values.shape[1])), total[:-1]])


def run(y: np.ndarray, x: np.ndarray, start: Kalman) -> Path:
    """Filter whole series.

    Args:
        y: The observations, T by N, with NaN where a series has none.
        x: The regressors, T by N by K.
        start: The filter at its prior. It ends at the state after the last observation.

    Returns:
        The outputs at each time.
    """
    coefficients = np.empty(x.shape)
    forecast, scale = np.empty(y.shape), np.empty(y.shape)
    for t in range(len(y)):
        coefficients[t] = start.mean
        forecast[t], scale[t] = start.forecast(x[t])
        start.update(y[t], x[t])
    error = (y - forecast) ** 2 / scale
    count = _before(np.isfinite(error).astype(float))
    with np.errstate(divide="ignore", invalid="ignore"):
        noise = np.where(count > 0, _before(error) / count, np.nan)
        fit = count * np.log(noise) + _before(np.where(np.isfinite(error), np.log(scale), 0.0))
    return Path(coefficients, forecast, scale, noise, np.where(noise > 0, -fit / 2, 0.0))


def select(y: np.ndarray, x: np.ndarray, starts: Sequence[Kalman]) -> tuple[Path, np.ndarray]:
    """Filter with several drifts, and read at each time the one that has fitted best so far.

    Args:
        y: The observations, T by N, with NaN where a series has none.
        x: The regressors, T by N by K.
        starts: One filter for each choice, each at its prior.

    Returns:
        The outputs of each time's choice, and the choices, T by N, as places in ``starts``. A
        tie goes to the first, so the first is also the choice before any data.
    """
    paths = [run(y, x, start) for start in starts]
    choice = np.argmax(np.stack([p.score for p in paths]), axis=0)

    def pick(name: str) -> np.ndarray:
        """One output of the chosen filters.

        Args:
            name: A field of :class:`Path`.

        Returns:
            The field, read from each time's choice.
        """
        values = np.stack([getattr(p, name) for p in paths])
        index = choice.reshape(1, *choice.shape, *([1] * (values.ndim - 3)))
        return np.asarray(np.take_along_axis(values, index, axis=0)[0])

    return Path(*(pick(n) for n in ("coefficients", "forecast", "scale", "noise", "score"))), choice
