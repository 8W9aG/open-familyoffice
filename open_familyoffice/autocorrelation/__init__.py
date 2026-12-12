"""Lag-1 autocorrelation in the Sharpe ratio's error and in its annual value (#2745).

Stale prices, as in a high-yield bond fund, give returns with positive autocorrelation.
Then √q overstates a Sharpe ratio scaled up from short periods, and the IID error is too
small (``docs/soundness.md``, M1 and M2). This module holds the AR(1) forms of both:

- :func:`lag1`, the sample lag-1 autocorrelation ρ̂₁.
- :func:`eta`, Lo's (2002) η(q), and :func:`annual`, η at the returns' own ρ̂₁.
- :func:`sr_variance`, the 2026 variance of the Sharpe ratio (López de Prado et al.).

``metrics`` re-exports each, and its PSR, MinTRL and DSR use them.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence

# The largest |ρ̂₁| that the AR(1) formulas take. At ±1 they divide by zero.
MAX_RHO = 0.99


def lag1(values: Sequence[float]) -> float:
    """The sample lag-1 autocorrelation ρ̂₁ of ``values``, held inside ±:data:`MAX_RHO`.

    ρ̂₁ = Σ(xₜ − x̄)(xₜ₋₁ − x̄)/Σ(xₜ − x̄)², the usual estimate (``docs/soundness.md``, M1).

    Args:
        values: The returns, in time order.

    Returns:
        ρ̂₁, or 0 with fewer than 3 returns or none that differ.

    Examples:
        >>> lag1([1.0, 2.0, 3.0, 4.0]), lag1([1.0, -1.0, 1.0, -1.0]), lag1([1.0, 2.0])
        (0.25, -0.75, 0.0)
    """
    if len(values) < 3:
        return 0.0
    mean = statistics.fmean(values)
    dev = [v - mean for v in values]
    total = math.fsum(d * d for d in dev)
    if total == 0:
        return 0.0
    rho = math.fsum(a * b for a, b in zip(dev[1:], dev[:-1], strict=False)) / total
    return max(-MAX_RHO, min(MAX_RHO, rho))


def eta(q: float, rho: float = 0.0) -> float:
    """Lo's η(q): what a per-period Sharpe ratio is multiplied by for q periods (#2745).

    η(q) = q/√(q + 2Σₖ(q − k)ρₖ) (Lo, 2002, Eq. 20). For AR(1) returns, ρₖ = ρᵏ, and the
    sum has the closed form of Eq. 22: η(q) = q/√(q + 2ρ/(1 − ρ)·(q − (1 − ρ^q)/(1 − ρ))).
    With ρ = 0 it is √q. A fractional q, such as 251.7 days a year, uses round(q) in ρ^q.

    Args:
        q: The periods to aggregate, such as the periods a year, above 0.
        rho: The lag-1 autocorrelation, held inside ±:data:`MAX_RHO`.

    Returns:
        η(q).

    Examples:
        >>> round(eta(12), 2), round(eta(12, 0.2), 2), round(eta(12, -0.2), 2)
        (3.46, 2.88, 4.17)
    """
    rho = max(-MAX_RHO, min(MAX_RHO, rho))
    tail = rho ** round(q)
    return q / math.sqrt(q + 2 * rho / (1 - rho) * (q - (1 - tail) / (1 - rho)))


def annual(values: Sequence[float], per_year: float) -> float:
    """The factor that annualises a per-period ratio of ``values``: η(per_year, ρ̂₁).

    Args:
        values: The returns that the ratio is of, in time order.
        per_year: Their periods a year.

    Returns:
        The factor, √per_year when the returns have no lag-1 autocorrelation.
    """
    return eta(per_year, lag1(values))


def sr_variance(sr: float, skew: float, kurt: float, rho: float = 0.0) -> float:
    """T times the variance of a Sharpe ratio estimate, in the 2026 form (#2745).

    V = (1 + ρ)/(1 − ρ) − (1 + ρ + ρ²)/(1 − ρ²)·γ₃SR + (1 + ρ²)/(1 − ρ²)·(γ₄ − 1)/4·SR²
    (López de Prado et al. 2026). With ρ = 0 it is the 2012 variance without its "1 +".

    Args:
        sr: The Sharpe ratio at which the variance is taken, per period.
        skew: The returns' skewness, γ₃.
        kurt: Their raw kurtosis, γ₄.
        rho: Their lag-1 autocorrelation.

    Returns:
        V. Divide by the number of returns for the variance.

    Examples:
        >>> round(sr_variance(0.0, -2.448, 10.164, 0.2), 6)
        1.5
    """
    rho = max(-MAX_RHO, min(MAX_RHO, rho))
    square = 1 - rho * rho
    return ((1 + rho) / (1 - rho) - (1 + rho + rho * rho) / square * skew * sr
            + (1 + rho * rho) / square * (kurt - 1) / 4 * sr * sr)  # fmt: skip
