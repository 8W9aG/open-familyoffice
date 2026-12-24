"""Hill tail-exponent estimator and fat-tail warning for evaluation returns (#455).

Implements the warning from ``docs/literature/black-swan.md`` (#151). When the tail
exponent is ``α <= 4``, the fourth moment is infinite. Kurtosis-based errors (PSR, DSR,
minimum track record length and Sortino) then may not hold.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import NamedTuple, cast

import numpy as np

from open_familyoffice.evaluation.evaluation import WARNING, Check, Estimate

TAIL_SHARE = 0.05  # default tail fraction of returns used by the Hill estimator
TAIL_MIN_K = 10  # minimum default order-statistic count k
FOURTH_MOMENT = 4.0  # exponent threshold below which the fourth moment is infinite
WARN_SIGMAS = 2.0  # warn when lower tail estimate plus 2 standard errors is below 4


class TailIndex(NamedTuple):
    """Hill tail-exponent estimates for both tails of a return series.

    Attributes:
        lower: Exponent estimate for losses (``-r > 0``), or None if fewer than ``k + 1``
            strictly positive losses exist or the top ``k + 1`` are identical.
        upper: Exponent estimate for gains (``r > 0``), or None under the same conditions.
    """

    lower: Estimate | None
    upper: Estimate | None


def _hill(magnitudes: np.ndarray, k: int) -> Estimate | None:
    """Hill exponent estimate ``α`` and asymptotic standard error ``α / √k`` in ``O(n)``.

    Args:
        magnitudes: Candidate signed magnitudes; only strictly positive entries enter the tail.
        k: Number of upper order statistics above threshold ``y_(k+1)``.

    Returns:
        ``Estimate(α, α / √k)``, or None when fewer than ``k + 1`` positive values exist or
        all top ``k + 1`` values are equal.
    """
    pos = magnitudes[magnitudes > 0.0]
    if len(pos) <= k:
        return None
    # Partition once in O(n) so part[k] is -(k+1)-th largest and part[:k] holds the k largest.
    part = np.partition(-pos, k)
    thresh = float(-part[k])
    mean_log = float(np.log((-part[:k]) / thresh).mean())
    if mean_log <= 0.0:
        return None
    alpha = 1.0 / mean_log
    return Estimate(alpha, alpha / math.sqrt(k))


def tail_index(values: Sequence[float], k: int | None = None) -> TailIndex:
    """Estimate lower and upper tail exponents with the Hill estimator (#455).

    Uses the ``k`` largest strictly positive losses (``lower``) and gains (``upper``) above
    each side's ``(k + 1)``-th largest magnitude. The asymptotic standard error is ``α / √k``.

    Args:
        values: Per-period returns.
        k: Number of tail order statistics, with ``2 <= k < len(values)``. Defaults to
            ``max(TAIL_MIN_K, round(TAIL_SHARE * len(values)))``.

    Returns:
        :class:`TailIndex` holding ``(lower, upper)`` :class:`Estimate` objects.

    Raises:
        ValueError: When ``k < 2`` or ``k >= len(values)``.
    """
    arr = np.asarray(values)
    n = len(arr)
    chosen = max(TAIL_MIN_K, round(TAIL_SHARE * n)) if k is None else k
    if chosen < 2 or chosen >= n:
        raise ValueError(f"k {chosen} and n {n}: need 2 <= k < n")
    return TailIndex(_hill(-arr, chosen), _hill(arr, chosen))


def report(returns: Sequence[float]) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Tail-exponent metrics and conditional fat-tail warning for an evaluation run (#455).

    Emits a non-gating warning check when the lower tail estimate plus two standard errors
    falls below :data:`FOURTH_MOMENT`.

    Args:
        returns: The run's per-period returns.

    Returns:
        ``(metrics, checks)`` to merge into the evaluation record.
    """
    n = len(returns)
    if max(TAIL_MIN_K, round(TAIL_SHARE * n)) >= n:
        return {}, ()
    ti = tail_index(returns)
    metrics: dict[str, Estimate] = {}
    if ti.lower is not None:
        metrics["tail exponent, lower"] = ti.lower
    if ti.upper is not None:
        metrics["tail exponent, upper"] = ti.upper
    checks: tuple[Check, ...] = ()
    if ti.lower is not None:
        se = cast(float, ti.lower.se)  # pragma: no mutate, equivalent: typing.cast is a no-op
        if ti.lower.value + WARN_SIGMAS * se < FOURTH_MOMENT:
            reason = (
                f"{WARNING} (#455): lower tail exponent {ti.lower.value:.2f} ± {se:.2f} "
                f"is more than 2 SE below {FOURTH_MOMENT:g}, so kurtosis-based errors may not hold"
            )
            checks = (Check("tail exponent", False, reason),)
    return metrics, checks
