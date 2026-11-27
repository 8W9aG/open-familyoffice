"""Proper scoring rules for strategies that state probabilities or ranges (#109).

A strategy in sports betting or a prediction market states a probability before it bets.
A proper scoring rule tests that probability directly. A forecaster gets the best expected
score only by stating what they believe (Gneiting & Raftery, 2007). The review is
``docs/literature/proper-scoring-rules.md``.

**Every score here is a loss: lower is better.** Gneiting & Raftery state scores as rewards.
Each function's docstring gives the reward that its loss negates.

Compare two forecasters only on the same events, with :func:`compare`. Don't pass or fail a
strategy on a skill score, such as (S − S_ref)/(S_opt − S_ref). The paper shows that a skill
score is generally improper, so a strategy could gain by hedging what it states.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

# How far the probabilities of a forecast may sum from 1: about 1e-9. It is a power of 2,
# so that a sum at exactly the tolerance is exact in floating point, and can be tested.
TOLERANCE = 2.0**-30


def _check(probs: Sequence[float], outcome: int) -> None:
    """Check that ``probs`` is a probability forecast and ``outcome`` one of its outcomes.

    Args:
        probs: The probability of each outcome.
        outcome: The index of the outcome that happened.

    Raises:
        ValueError: A probability is outside [0, 1], they don't sum to 1, or the outcome
            isn't an index of ``probs``.
    """
    if any(not 0 <= p <= 1 for p in probs):
        raise ValueError(f"a probability is outside [0, 1]: {list(probs)}")
    if abs(sum(probs) - 1) > TOLERANCE:
        raise ValueError(f"the probabilities sum to {sum(probs)}, not 1")
    if not 0 <= outcome < len(probs):
        raise ValueError(f"outcome {outcome} is not one of the {len(probs)} outcomes")


def _check_alpha(alpha: float) -> None:
    """Check that ``alpha`` is a level strictly between 0 and 1.

    Args:
        alpha: The level.

    Raises:
        ValueError: ``alpha`` is not in (0, 1).
    """
    if not 0 < alpha < 1:
        raise ValueError(f"alpha {alpha} is not in (0, 1)")


def brier(probs: Sequence[float], outcome: int) -> float:
    """The Brier (quadratic) score of a forecast: Σⱼ (pⱼ − 1{j = outcome})².

    It runs from 0, a certain forecast that was right, to 2, a certain forecast that was
    wrong. It negates the reward 2p_outcome − Σⱼ pⱼ² − 1. A binary forecast of probability
    p is ``(1 - p, p)``, with outcome 1 when the event happens.

    Args:
        probs: The probability of each outcome.
        outcome: The index of the outcome that happened.

    Returns:
        The loss.

    Examples:
        >>> round(brier((0.1, 0.9), 1), 4), round(brier((0.1, 0.9), 0), 4)
        (0.02, 1.62)
    """
    _check(probs, outcome)
    return sum((p - (j == outcome)) ** 2 for j, p in enumerate(probs))


def log_score(probs: Sequence[float], outcome: int) -> float:
    """The logarithmic score of a forecast: −log p_outcome, the negated reward log p_outcome.

    One confident miss can dominate its average, so report the Brier score beside it.

    Args:
        probs: The probability of each outcome.
        outcome: The index of the outcome that happened.

    Returns:
        The loss. It is infinite when the outcome had probability 0.

    Examples:
        >>> round(log_score((0.5, 0.5), 1), 4), log_score((1.0, 0.0), 1)
        (0.6931, inf)
    """
    _check(probs, outcome)
    p = probs[outcome]
    return math.inf if p == 0 else -math.log(p)


def quantile_score(r: float, x: float, alpha: float) -> float:
    """The quantile (pinball) score of ``r`` as the ``alpha``-quantile, when ``x`` happens.

    The loss is (1{x ≤ r} − α)(r − x). It negates the reward (x − r)(1{x ≤ r} − α).

    Args:
        r: The forecast quantile.
        x: The value that happened.
        alpha: The quantile's level, in (0, 1).

    Returns:
        The loss, which is never negative.

    Examples:
        >>> round(quantile_score(1.0, 3.0, 0.9), 4), round(quantile_score(1.0, 0.0, 0.9), 4)
        (1.8, 0.1)
    """
    _check_alpha(alpha)
    return ((x <= r) - alpha) * (r - x)  # pragma: no mutate, equivalent: x = r gives 0


def interval_score(lower: float, upper: float, x: float, alpha: float) -> float:
    """The interval score of a central (1 − ``alpha``) interval, when ``x`` happens.

    The loss is (u − l) + (2/α)(l − x)1{x < l} + (2/α)(x − u)1{x > u}. It rewards a narrow
    interval and penalises a miss in proportion to its distance.

    Args:
        lower: The interval's lower end.
        upper: The interval's upper end.
        x: The value that happened.
        alpha: One minus the interval's nominal coverage, in (0, 1): 0.05 for 95%.

    Returns:
        The loss.

    Raises:
        ValueError: ``lower`` is above ``upper``.

    Examples:
        >>> interval_score(-2.0, 2.0, 0.5, 0.05), interval_score(-2.0, 2.0, 3.0, 0.05)
        (4.0, 44.0)
    """
    _check_alpha(alpha)
    if lower > upper:
        raise ValueError(f"lower {lower} is above upper {upper}")
    # At x = l or x = u the miss is 0, so "<" and "<=" give the same score there.
    gap = 2 / alpha
    below = gap * (lower - x) if x < lower else 0.0  # pragma: no mutate, equivalent: 0 at l
    above = gap * (x - upper) if x > upper else 0.0  # pragma: no mutate, equivalent: 0 at u
    return (upper - lower) + below + above


@dataclass(frozen=True)
class Difference:
    """The mean difference of two forecasters' losses on the same events.

    Attributes:
        mean: The mean of (score − reference). Below 0 means the scored forecaster did
            better, as each score is a loss.
        se: Its standard error, which allows for serial correlation (Newey–West).
        statistic: ``mean / se``, which is N(0, 1) under the null of equal skill.
        p_value: The two-sided p-value of ``statistic``.
        n: The number of events.
        lags: The number of lags in the standard error.
    """

    mean: float
    se: float
    statistic: float
    p_value: float
    n: int
    lags: int


def default_lags(n: int) -> int:
    """The Newey–West lag for ``n`` observations: ⌊4(n/100)^(2/9)⌋.

    Args:
        n: The number of observations.

    Returns:
        The number of lags.

    Examples:
        >>> default_lags(100), default_lags(1000)
        (4, 6)
    """
    return math.floor(4 * math.pow(n / 100, 2 / 9))


def compare(
    scores: Sequence[float], reference: Sequence[float], lags: int | None = None
) -> Difference:
    """Test whether a forecaster's losses differ from a reference's on the same events.

    This is a Diebold–Mariano test. The reference is, for example, the market's implied
    probability or the closing line, scored with the same rule. The standard error of the
    mean difference uses Newey–West weights 1 − k/(lags + 1) on the autocovariances.

    Args:
        scores: The forecaster's loss on each event, in time order.
        reference: The reference's loss on the same events, in the same order.
        lags: The autocovariance lags. None uses :func:`default_lags`.

    Returns:
        The mean difference, its error and its test.

    Raises:
        ValueError: The two series differ in length, have fewer than 2 events, a lag is
            negative or not below the number of events, or the differences are constant.

    Examples:
        >>> d = compare([0.1, 0.3, 0.2, 0.4], [0.2, 0.4, 0.4, 0.4], lags=0)
        >>> round(d.mean, 4), round(d.se, 4), round(d.statistic, 3)
        (-0.1, 0.0354, -2.828)
    """
    # A difference of scores means something only on the same events, in the same order.
    if len(scores) != len(reference):
        raise ValueError(f"{len(scores)} scores against {len(reference)}: use the same events")
    n = len(scores)
    if n < 2:
        raise ValueError(f"{n} events: a comparison needs at least 2")
    lags = default_lags(n) if lags is None else lags
    if not 0 <= lags < n:
        raise ValueError(f"lags {lags} is not in [0, {n})")
    pairs = zip(scores, reference, strict=True)  # pragma: no mutate, equivalent: same lengths
    d = [s - r for s, r in pairs]
    mean = sum(d) / n
    dev = [v - mean for v in d]
    # The long-run variance: the variance of d, plus each autocovariance up to ``lags``.
    # Bartlett weights fall to 0 at lags + 1, which keeps the sum from going negative.
    variance = sum(v * v for v in dev) / n
    for k in range(1, lags + 1):  # pragma: no mutate, equivalent: lag lags + 1 has weight 0
        weight = 1 - k / (lags + 1)
        variance += 2 * weight * sum(dev[t] * dev[t - k] for t in range(k, n)) / n
    if variance <= 0:
        raise ValueError("the differences are constant: no error to test against")
    # The mean of n differences has 1/n of their long-run variance.
    se = math.sqrt(variance / n)
    statistic = mean / se
    p_value = math.erfc(abs(statistic) / math.sqrt(2))
    return Difference(mean, se, statistic, p_value, n, lags)
