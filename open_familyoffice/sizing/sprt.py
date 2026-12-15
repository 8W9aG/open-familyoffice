"""Strictly causal SPRT sequential log-likelihood ratio position sizing (#3039).

Tracks a point-in-time sequential probability ratio test (Wald, 1945) on realized returns up to
``t - 1``. Maps the log-likelihood ratio :math:`\\Lambda_t` into a bounded scale in ``[0, 1]``.

Tests zero mean against a positive planned Sharpe ratio :math:`\\mathrm{SR}_1 > 0` with
:math:`P` periods per year. Uses causal sample standard deviation :math:`\\hat{\\sigma}_t`:

.. math::

    \\Lambda_t = \\frac{\\mu_1}{\\hat{\\sigma}_t^2}
    \\left(\\sum_{s \\le t} r_s - \\frac{t \\mu_1}{2}\\right)
    = \\delta_1 (\\sum_{s \\le t} r_s / \\hat{\\sigma}_t - t\\delta_1 / 2),

Here :math:`\\delta_1 = \\mathrm{SR}_1 / \\sqrt{P}`. The scale stays at :data:`PRIOR_SCALE` until
at least :data:`MIN_OBS` active periods occur, matching ``scripts/paper_trading_study.py`` (#32).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime

ALPHA = 0.05  # one-sided Type I error level (Wald, 1945; #32)
BETA = 0.20  # Type II error level: planned power 1 - BETA = 0.80
UPPER = math.log((1.0 - BETA) / ALPHA)  # Wald's upper confirmation boundary (~2.7726)
LOWER = math.log(BETA / (1.0 - ALPHA))  # Wald's lower rejection boundary (~-1.5581)
MIN_OBS = 20  # minimum active observations before scaling away from PRIOR_SCALE
MIN_VAR = 1e-12  # floor on sample variance to prevent division by zero
PRIOR_SCALE = 0.5  # neutral initial scale before MIN_OBS observations
HELD = 1e-6  # smallest scale that keeps a position open (matches regimes.scale.HELD)
MODES = ("smooth", "ramp", "stepped")


def llr_from_stats(
    n: int,
    total: float,
    sum_sq: float,
    annual_sharpe: float,
    per_year: float,
) -> float:
    """Compute the causal SPRT log-likelihood ratio from running return sums.

    Args:
        n: Number of realized active return observations (must be at least 2).
        total: Sum of realized returns :math:`\\sum r_s`.
        sum_sq: Sum of squared realized returns :math:`\\sum r_s^2`.
        annual_sharpe: Planned annualised Sharpe ratio under :math:`H_1` (positive).
        per_year: Number of periods per year (positive).

    Returns:
        The log-likelihood ratio :math:`\\Lambda_n`.

    Raises:
        ValueError: ``n < 2``, ``annual_sharpe <= 0``, or ``per_year <= 0``.
    """
    if n < 2:
        raise ValueError("n must be at least 2 to estimate sample variance")
    if annual_sharpe <= 0:
        raise ValueError("annual_sharpe must be positive")
    if per_year <= 0:
        raise ValueError("per_year must be positive")
    mean = total / n
    var = max((sum_sq - n * mean * mean) / (n - 1), MIN_VAR)
    sd = math.sqrt(var)
    delta = annual_sharpe / math.sqrt(per_year)
    return delta * (total / sd - 0.5 * n * delta)


def llr_series(
    returns: Sequence[float],
    annual_sharpe: float,
    per_year: float,
    *,
    min_obs: int = MIN_OBS,
) -> list[float | None]:
    """Compute strictly causal pre-period SPRT log-likelihood ratios for a return series.

    Entry ``i`` uses only ``returns[:i]`` (returns strictly before period ``i``), so it never
    peeks at ``returns[i]`` when setting period ``i``'s scale.

    Args:
        returns: Chronological sequence of realized period returns.
        annual_sharpe: Planned annualised Sharpe ratio under :math:`H_1`.
        per_year: Number of periods per year.
        min_obs: Minimum number of prior observations before emitting a numeric LLR.

    Returns:
        List of length ``len(returns)`` with ``None`` before ``min_obs`` observations and the
        causal LLR :math:`\\Lambda_i` thereafter.
    """
    out: list[float | None] = []
    n = 0
    total = 0.0
    sum_sq = 0.0
    for r in returns:
        if n < min_obs or n < 2:
            out.append(None)
        else:
            out.append(llr_from_stats(n, total, sum_sq, annual_sharpe, per_year))
        if math.isfinite(r):
            n += 1
            total += r
            sum_sq += r * r
    return out


def scale_from_llr(
    llr: float | None,
    mode: str = "smooth",
    *,
    upper: float = UPPER,
    lower: float = LOWER,
    crossed: int = 0,
    prior: float = PRIOR_SCALE,
) -> float:
    """Map an SPRT log-likelihood ratio into a bounded position scale in ``[0, 1]``.

    Args:
        llr: Current log-likelihood ratio, or ``None`` before ``min_obs`` observations.
        mode: One of :data:`MODES`:
            - ``"smooth"``: posterior-odds sigmoid :math:`1 / (1 + \\exp(-\\Lambda_t))`.
            - ``"ramp"``: linear ramp from 0 at ``lower`` to 1 at ``upper``, clipped to ``[0, 1]``.
            - ``"stepped"``: holds ``prior`` until crossing ``upper`` (1.0) or ``lower`` (0.0).
        upper: Wald's upper confirmation boundary.
        lower: Wald's lower rejection boundary.
        crossed: Absorbing boundary state for ``"stepped"`` (``1`` confirmed, ``-1`` rejected,
            ``0`` undecided).
        prior: Neutral scale returned when ``llr`` is ``None`` or undecided in ``"stepped"``.

    Returns:
        Position scale factor in ``[0.0, 1.0]``.

    Raises:
        ValueError: ``mode`` is not one of :data:`MODES` or ``lower >= upper``.
    """
    if mode not in MODES:
        raise ValueError(f"mode {mode!r} must be one of {', '.join(MODES)}")
    if lower >= upper:
        raise ValueError("lower boundary must be strictly below upper boundary")
    # Stepped mode is absorbing once a Wald boundary is crossed; smooth/ramp map LLR directly.
    if mode == "stepped":
        if crossed > 0:
            return 1.0
        if crossed < 0:
            return 0.0
        if llr is None:
            return prior
        if llr >= upper:
            return 1.0
        if llr <= lower:
            return 0.0
        return prior
    if llr is None or not math.isfinite(llr):
        return prior
    if mode == "smooth":
        # exp(-500) underflows to 0 in float64, so adjacent clamp bounds are equivalent.
        clamped = max(-500.0, min(500.0, llr))  # pragma: no mutate
        return 1.0 / (1.0 + math.exp(-clamped))
    return max(0.0, min(1.0, (llr - lower) / (upper - lower)))


def scale_series(
    returns: Sequence[float],
    annual_sharpe: float,
    per_year: float,
    *,
    mode: str = "smooth",
    min_obs: int = MIN_OBS,
    upper: float = UPPER,
    lower: float = LOWER,
    prior: float = PRIOR_SCALE,
) -> list[float]:
    """Compute strictly causal pre-period SPRT scale factors for a return series.

    Args:
        returns: Chronological sequence of realized sleeve returns.
        annual_sharpe: Planned annualised Sharpe ratio under :math:`H_1`.
        per_year: Number of periods per year.
        mode: Scale mapping mode, one of :data:`MODES`.
        min_obs: Minimum prior observations before scaling away from ``prior``.
        upper: Wald's upper confirmation boundary.
        lower: Wald's lower rejection boundary.
        prior: Initial neutral scale.

    Returns:
        List of causal scale factors ``s_i in [0, 1]`` where ``s_i`` depends only on
        ``returns[:i]``.
    """
    llrs = llr_series(returns, annual_sharpe, per_year, min_obs=min_obs)
    crossed = 0
    scales: list[float] = []
    for val in llrs:
        if crossed == 0 and val is not None:
            if val >= upper:
                crossed = 1
            elif val <= lower:
                crossed = -1
        scales.append(
            scale_from_llr(val, mode, upper=upper, lower=lower, crossed=crossed, prior=prior)
        )
    return scales


@dataclass
class SPRTTracker:
    """Stateful, strictly causal SPRT tracker for online position sizing inside the harness.

    At each rebalance time ``now``, the tracker computes the prior period's realized return from
    prices observed at ``now``. It then updates the log-likelihood ratio and scales new weights.

    Attributes:
        annual_sharpe: Planned annualised Sharpe ratio under :math:`H_1`.
        mode: Scale mapping mode, one of :data:`MODES`.
        min_obs: Minimum active observations before moving away from ``prior``.
        start: Optional ISO date; observations are accumulated only for periods ending strictly
            after this date (for example, a graph build date).
        upper: Wald's upper confirmation boundary.
        lower: Wald's lower rejection boundary.
        prior: Neutral initial scale.
    """

    annual_sharpe: float
    mode: str = "smooth"
    min_obs: int = MIN_OBS
    start: date | None = None
    upper: float = UPPER
    lower: float = LOWER
    prior: float = PRIOR_SCALE
    n: int = field(default=0, init=False)
    total: float = field(default=0.0, init=False)
    sum_sq: float = field(default=0.0, init=False)
    crossed: int = field(default=0, init=False)
    last_llr: float | None = field(default=None, init=False)
    last_scale: float = field(default=PRIOR_SCALE, init=False)
    _prev_weights: dict[str, float] = field(default_factory=dict, init=False)
    _prev_prices: dict[str, float] = field(default_factory=dict, init=False)
    _last_now: datetime | None = field(default=None, init=False)

    def __post_init__(self) -> None:
        if self.annual_sharpe <= 0:
            raise ValueError("annual_sharpe must be positive")
        if self.mode not in MODES:
            raise ValueError(f"mode {self.mode!r} must be one of {', '.join(MODES)}")
        if self.min_obs < 2:
            raise ValueError("min_obs must be at least 2")
        self.last_scale = self.prior

    def _record_realized(self, prices: Mapping[str, float], now: datetime) -> None:
        """Update running return sums from the previous period's weights and current prices.

        Args:
            prices: Latest close prices visible at ``now``.
            now: Current rebalance timestamp.
        """
        if not self._prev_weights:
            return
        if self.start is not None and now.date() <= self.start:
            return
        ret = 0.0
        active = False
        for ticker, weight in self._prev_weights.items():
            if weight == 0.0:
                continue
            p0 = self._prev_prices.get(ticker)
            p1 = prices.get(ticker)
            if p0 is not None and p1 is not None and p0 > 0.0 and p1 > 0.0:
                ret += weight * (p1 / p0 - 1.0)
                active = True
        if active and math.isfinite(ret):
            self.n += 1
            self.total += ret
            self.sum_sq += ret * ret

    def current_scale(self, per_year: float) -> float:
        """Return the current causal scale factor in ``[0, 1]`` from observations so far.

        Args:
            per_year: Number of periods per year for annualising the planned Sharpe ratio.

        Returns:
            Bounded position scale factor in ``[0.0, 1.0]``.
        """
        if self.n < self.min_obs or self.n < 2:
            self.last_llr = None
            self.last_scale = self.prior
            return self.last_scale
        val = llr_from_stats(self.n, self.total, self.sum_sq, self.annual_sharpe, per_year)
        self.last_llr = val
        # Latch the first Wald boundary crossing so stepped mode stays confirmed or shut off.
        if self.crossed == 0:
            if val >= self.upper:
                self.crossed = 1
            elif val <= self.lower:
                self.crossed = -1
        self.last_scale = scale_from_llr(
            val,
            self.mode,
            upper=self.upper,
            lower=self.lower,
            crossed=self.crossed,
            prior=self.prior,
        )
        return self.last_scale

    def reset(self) -> None:
        """Reset all sequential state so the tracker can be reused on a fresh run."""
        self.n = 0
        self.total = 0.0
        self.sum_sq = 0.0
        self.crossed = 0
        self.last_llr = None
        self.last_scale = self.prior
        self._prev_weights = {}
        self._prev_prices = {}
        self._last_now = None

    def step(
        self,
        weights: Mapping[str, float],
        prices: Mapping[str, float],
        now: datetime,
        per_year: float,
    ) -> dict[str, float]:
        """Record the prior period's realized return, then scale ``weights`` causally.

        Args:
            weights: Unscaled target weights proposed for the upcoming period starting at ``now``.
            prices: Latest close prices visible at ``now`` (never later).
            now: Current rebalance timestamp.
            per_year: Number of periods per year for annualising the planned Sharpe ratio.

        Returns:
            Scaled target weights, or ``{}`` when the scale is below :data:`HELD`.
        """
        if self._last_now is not None and now <= self._last_now:
            self.reset()
        self._last_now = now
        self._record_realized(prices, now)
        factor = self.current_scale(per_year)
        self._prev_weights = dict(weights)
        self._prev_prices = {t: prices[t] for t in weights if t in prices}
        if factor < HELD:
            return {}
        return {t: w * factor for t, w in weights.items()}
