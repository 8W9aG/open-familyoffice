"""The haircut Sharpe ratio and adjusted p-values for a family of trials (#94).

Harvey and Liu (2015) treat a backtest's Sharpe ratio as a test: t = SR·√T. They turn it into
a two-sided p-value, and adjust that p-value for the number of tests. Then they turn the
adjusted p-value back into a Sharpe ratio, the haircut Sharpe ratio. The review is
``docs/literature/backtesting-haircut-sharpe.md``.

Here the adjustment uses the family's own p-values from the trial ledger (#7), not the paper's
model of published equity factors. Three methods adjust them:

- :func:`bonferroni` and :func:`holm` control the family-wise error rate.
- :func:`bhy` controls the false discovery rate under any dependence.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from itertools import accumulate
from statistics import NormalDist

METHODS = ("bonferroni", "holm", "bhy")
NORMAL = NormalDist()
STEPS = 300  # pragma: no mutate, equivalent: the fraction settles in far fewer steps


def _check(p: Sequence[float]) -> list[float]:
    """``p`` as a list, after a check that each value is a probability.

    Args:
        p: The p-values.

    Returns:
        The list.

    Raises:
        ValueError: There is no p-value, or one is outside [0, 1].
    """
    if not p:
        raise ValueError("no p-value to adjust")
    if any(not 0 <= x <= 1 for x in p):
        raise ValueError("a p-value is outside [0, 1]")
    return list(p)


def bonferroni(p: Sequence[float]) -> list[float]:
    """Bonferroni's adjusted p-values: min(1, M·p).

    Args:
        p: The family's p-values, M of them.

    Returns:
        The adjusted p-values, in the order given.
    """
    values = _check(p)
    return [min(1.0, len(values) * x) for x in values]


def holm(p: Sequence[float]) -> list[float]:
    """Holm's step-down adjusted p-values: the running maximum of (M − i + 1)·p₍ᵢ₎.

    Args:
        p: The family's p-values, M of them.

    Returns:
        The adjusted p-values, in the order given.
    """
    values = _check(p)
    m = len(values)
    order = sorted(range(m), key=values.__getitem__)
    adjusted, running = {}, 0.0
    for rank, k in enumerate(order):
        running = max(running, min(1.0, (m - rank) * values[k]))
        adjusted[k] = running
    return [adjusted[k] for k in range(m)]


def bhy(p: Sequence[float]) -> list[float]:
    """Benjamini–Hochberg–Yekutieli adjusted p-values, as Harvey and Liu (2015) write them.

    The largest p-value stays as it is. Let c(M) = Σ 1/j. Each smaller one, at rank i, is
    the smaller of the next one's adjusted value and M·c(M)·p₍ᵢ₎/i. The textbook form would
    also multiply the largest by c(M). The paper's example needs this form.

    Args:
        p: The family's p-values, M of them.

    Returns:
        The adjusted p-values, in the order given.

    Examples:
        >>> [round(x, 4) for x in bhy([0.005, 0.009, 0.0128, 0.0135, 0.045, 0.06])]
        [0.0496, 0.0496, 0.0496, 0.0496, 0.06, 0.06]
    """
    values = _check(p)
    m = len(values)
    c = sum(1 / j for j in range(1, m + 1))
    order = sorted(range(m), key=values.__getitem__)
    running = values[order[-1]]
    adjusted = {order[-1]: running}
    for rank in range(m - 2, -1, -1):
        k = order[rank]
        running = min(running, m * c * values[k] / (rank + 1))
        adjusted[k] = running
    return [adjusted[k] for k in range(m)]


def bh(p: Sequence[float]) -> list[float]:
    """Benjamini–Hochberg adjusted p-values: the q-values that control the false discovery rate.

    At rank i of M, from the smallest, q₍ᵢ₎ is the smallest of M·p₍ⱼ₎/j over j ≥ i. That
    includes the largest p, so q is at most 1. A test is a discovery at a false discovery
    rate α when its q is at most α. It assumes the tests are independent or positively
    dependent. :func:`bhy` doesn't.

    Args:
        p: The family's p-values, M of them.

    Returns:
        The adjusted p-values, in the order given.

    Examples:
        >>> [round(x, 4) for x in bh([0.01, 0.04, 0.03, 0.2])]
        [0.04, 0.0533, 0.0533, 0.2]
    """
    values = _check(p)
    m = len(values)
    order = sorted(range(m), key=values.__getitem__)
    scaled = [m * values[k] / (rank + 1) for rank, k in enumerate(order)]
    # The smallest from each rank on.
    lowest = list(accumulate(reversed(scaled), min))[::-1]
    adjusted = {k: lowest[rank] for rank, k in enumerate(order)}
    return [adjusted[k] for k in range(m)]


ADJUST: dict[str, Callable[[Sequence[float]], list[float]]] = {
    "bonferroni": bonferroni,
    "holm": holm,
    "bhy": bhy,
}


def _beta_fraction(a: float, b: float, x: float, steps: int = STEPS) -> float:
    """The continued fraction of the regularized incomplete beta (Lentz's method).

    Args:
        a: The first shape.
        b: The second shape.
        x: The point, in (0, 1).
        steps: The most pairs of terms; it stops earlier once the value settles.

    Returns:
        The fraction's value.
    """
    tiny, c, d = 1e-300, 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / (d if abs(d) > tiny else tiny)  # pragma: no mutate, equivalent: tiny never ties
    h = d
    for m in range(1, steps + 1):
        # The even step, then the odd step, of the fraction's terms.
        even = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        odd = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))
        for numerator in (even, odd):
            d = 1 + numerator * d
            d = 1 / (d if abs(d) > tiny else tiny)  # pragma: no mutate, equivalent: never ties
            c = 1 + numerator / c
            c = c if abs(c) > tiny else tiny  # pragma: no mutate, equivalent: tiny never ties
            h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return h


def _beta(a: float, b: float, x: float) -> float:
    """The regularized incomplete beta function Iₓ(a, b).

    Args:
        a: The first shape.
        b: The second shape.
        x: The point, in [0, 1].

    Returns:
        Iₓ(a, b).
    """
    if x <= 0 or x >= 1:
        return 0.0 if x <= 0 else 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log(1 - x))  # fmt: skip
    if x < (a + 1) / (a + b + 2):  # pragma: no mutate, equivalent: both forms are exact here
        return front * _beta_fraction(a, b, x) / a
    return 1 - front * _beta_fraction(b, a, 1 - x) / b


def t_tail(t: float, df: float | None) -> float:
    """The two-sided tail P(|T| ≥ |t|), of Student's t with ``df`` degrees, or the Normal.

    Args:
        t: The statistic.
        df: The degrees of freedom, or None for the Normal.

    Returns:
        The two-sided p-value.

    Examples:
        >>> round(t_tail(1.959964, None), 4)
        0.05
    """
    if df is None:
        return 2 * (1 - NORMAL.cdf(abs(t)))
    return _beta(df / 2, 0.5, df / (df + t * t))


def t_quantile(p: float, df: float | None) -> float:
    """The |t| whose two-sided tail is ``p``: the inverse of :func:`t_tail`.

    Args:
        p: The two-sided p-value, in (0, 1].
        df: The degrees of freedom, or None for the Normal.

    Returns:
        The statistic, at least 0.
    """
    if df is None:
        return NORMAL.inv_cdf(1 - p / 2)
    low, high = 0.0, 1.0
    while t_tail(high, df) > p:  # pragma: no mutate, equivalent: a tie has measure 0
        high *= 2  # pragma: no mutate, equivalent: any growth brackets the same root
    for _ in range(200):  # pragma: no mutate, equivalent: the bisection has long converged
        mid = (low + high) / 2
        if t_tail(mid, df) > p:  # pragma: no mutate, equivalent: a tie has measure 0
            low = mid
        else:
            high = mid
    return (low + high) / 2


@dataclass(frozen=True)
class Haircut:
    """A Sharpe ratio after the adjustment for the family's tests.

    Attributes:
        p_value: The trial's own two-sided p-value.
        adjusted: Its adjusted p-value.
        sharpe: The haircut Sharpe ratio, in the input's units.
        haircut: (SR − HSR)/SR.
    """

    p_value: float
    adjusted: float
    sharpe: float
    haircut: float


def haircut(sr: float, periods: float, others: Sequence[float], method: str,
            df: float | None = None) -> Haircut:  # fmt: skip
    """The haircut Sharpe ratio of one trial among a family's other p-values.

    Args:
        sr: The trial's Sharpe ratio per period, above 0. The t-statistic is sr·√periods.
        periods: The number of periods, T.
        others: The other trials' p-values. Their count with this one is M.
        method: One of :data:`METHODS`.
        df: The t distribution's degrees of freedom, such as T − 1, or None for the Normal.

    Returns:
        The p-value, the adjusted one, the haircut Sharpe ratio and the haircut.

    Raises:
        ValueError: The Sharpe ratio isn't above 0, the method is unknown, or a p-value
            is outside [0, 1].
    """
    if sr <= 0:
        raise ValueError(f"Sharpe ratio {sr} is not above 0: there is nothing to haircut")
    if method not in METHODS:
        raise ValueError(f"method {method!r} is not one of {', '.join(METHODS)}")
    p = t_tail(sr * math.sqrt(periods), df)
    adjusted = ADJUST[method]([p, *others])[0]
    hsr = t_quantile(adjusted, df) / math.sqrt(periods)
    return Haircut(p, adjusted, hsr, (sr - hsr) / sr)


def hurdle(sd: float, periods: float, others: Sequence[float], method: str,
           alpha: float = 0.05, df: float | None = None) -> float:  # fmt: skip
    """The smallest mean return per period that passes at ``alpha`` among the other tests.

    Args:
        sd: The return's standard deviation per period, above 0.
        periods: The number of periods, T.
        others: The other trials' p-values. With none, it is the single test's hurdle.
        method: One of :data:`METHODS`.
        alpha: The significance level, in (0, 1).
        df: The t distribution's degrees of freedom, or None for the Normal.

    Returns:
        The mean return per period, found by bisection.

    Raises:
        ValueError: The volatility isn't above 0, alpha is out of range, the method is
            unknown, or no mean return passes.
    """
    if sd <= 0:
        raise ValueError(f"volatility {sd} is not above 0")
    if not 0 < alpha < 1:
        raise ValueError(f"alpha {alpha} is not in (0, 1)")
    if method not in METHODS:
        raise ValueError(f"method {method!r} is not one of {', '.join(METHODS)}")

    def passes(mean: float) -> bool:
        """Whether a mean return's adjusted p-value is at most alpha.

        Args:
            mean: The mean return per period.

        Returns:
            True when it passes.
        """
        p = t_tail(mean / sd * math.sqrt(periods), df)
        return ADJUST[method]([p, *others])[0] <= alpha

    # Bracket the hurdle: double the mean until it passes, then halve the gap to it.
    low, high = 0.0, sd
    for _ in range(64):  # 2⁶⁴ standard deviations is far past any hurdle
        if passes(high):
            break
        high *= 2
    else:
        raise ValueError("no mean return passes: the adjustment never reaches alpha")
    for _ in range(200):  # pragma: no mutate, equivalent: the bisection has long converged
        mid = (low + high) / 2
        low, high = (low, mid) if passes(mid) else (mid, high)
    return high
