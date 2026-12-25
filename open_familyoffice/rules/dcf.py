"""Damodaran's fixed two-stage FCFF DCF valuation and multi-story proper scoring (#800).

Turns dated narrative inputs and point-in-time ``sec-xbrl`` base-year numbers into an
intrinsic equity value per share. The inputs are revenue growth, operating margin,
sales-to-capital ratio, cost of capital and failure probability.

Three mutually exclusive stories (``bear``, ``base``, ``bull``) carry probabilities summing
to 1. Each maps to next year's revenue growth bucket (``< 0%``, ``[0%, 10%]``, ``> 10%``).
:func:`score_stories` scores those probabilities with
:mod:`open_familyoffice.evaluation.stats.scoring` (#109) against realised ``sec-xbrl`` revenue.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from open_familyoffice.evaluation.stats import scoring

DATASET = "sec-narrative"
SCENARIOS = ("bear", "base", "bull")
HIGH_GROWTH_YEARS = 5  # Damodaran two-stage DCF: 5 high-growth years then linear fade
DEFAULT_TAX_RATE = 0.25  # fallback when pretax income is missing or non-positive
MAX_TAX_RATE = 0.50  # cap on one-year effective tax spikes
MAX_TERMINAL_GROWTH = 0.15  # upper sanity bound for long-run nominal terminal growth
BULL_THRESHOLD = 0.10  # realised YoY revenue growth > 10% counts as bull outcome (2)
BEAR_THRESHOLD = 0.0  # realised YoY revenue growth < 0% counts as bear outcome (0)
# Point-in-time annual XBRL fields required for the DCF base year and equity bridge (#589).
XBRL_FIELDS = (
    "revenue", "operating_income", "pretax_income", "net_income", "cash",
    "short_term_investments", "long_term_debt", "short_term_debt", "preferred_stock",
    "minority_interest", "shares_diluted", "shares_outstanding",
)  # fmt: skip


@dataclass(frozen=True)
class BaseYear:
    """Point-in-time base-year financial inputs from ``sec-xbrl``.

    Attributes:
        revenue: Trailing fiscal-year revenue in dollars (positive).
        operating_income: Trailing fiscal-year operating income (EBIT) in dollars.
        tax_rate: Effective tax rate in ``[0, MAX_TAX_RATE]``.
        cash: Cash and short-term investments in dollars.
        debt: Total debt (long-term plus short-term) in dollars.
        preferred: Preferred stock carrying value in dollars.
        minority: Minority interest in dollars.
        shares: Diluted (or basic) share count (positive).
    """

    revenue: float
    operating_income: float
    tax_rate: float
    cash: float
    debt: float
    preferred: float
    minority: float
    shares: float


@dataclass(frozen=True)
class StoryInputs:
    """One narrative scenario's Damodaran DCF drivers.

    Attributes:
        name: One of ``bear``, ``base`` or ``bull``.
        probability: Scenario probability in ``[0, 1]``.
        revenue_growth: Annual revenue growth rate during the high-growth stage.
        operating_margin: Target pre-tax operating margin reached by year ``forecast_years``.
        sales_to_capital: Incremental revenue per dollar of reinvested capital (positive).
        cost_of_capital: Discount rate (WACC), strictly above ``terminal_growth``.
        failure_prob: Probability of failure in ``[0, 1)``, scaling going-concern equity.
    """

    name: str
    probability: float
    revenue_growth: float
    operating_margin: float
    sales_to_capital: float
    cost_of_capital: float
    failure_prob: float


@dataclass(frozen=True)
class DCFValuation:
    """Probability-weighted intrinsic value per share across the three stories.

    Attributes:
        expected_value: Probability-weighted intrinsic equity value per share.
        base_value: Intrinsic equity value per share under the ``base`` story alone.
        scenario_values: Intrinsic value per share keyed by scenario name.
        failure_prob: Probability-weighted failure probability across stories.
        p_bull: Probability assigned to the ``bull`` story.
        p_bear: Probability assigned to the ``bear`` story.
    """

    expected_value: float
    base_value: float
    scenario_values: Mapping[str, float]
    failure_prob: float
    p_bull: float
    p_bear: float


def tax_rate(pretax: float | None, net: float | None) -> float:
    """Effective tax rate from filed pretax and net income, bounded to ``[0, MAX_TAX_RATE]``.

    Args:
        pretax: Filed annual pretax income, or None.
        net: Filed annual net income, or None.

    Returns:
        Effective tax rate, or :data:`DEFAULT_TAX_RATE` when pretax is missing or non-positive.

    Examples:
        >>> round(tax_rate(100.0, 79.0), 2), tax_rate(0.0, 10.0)
        (0.21, 0.25)
    """
    if pretax is None or pretax <= 0.0 or net is None:
        return DEFAULT_TAX_RATE
    return min(MAX_TAX_RATE, max(0.0, 1.0 - net / pretax))


def _validate_dcf(
    base: BaseYear, story: StoryInputs, forecast_years: int, terminal_growth: float
) -> None:
    """Check numeric preconditions for :func:`value_per_share`.

    Args:
        base: Base-year XBRL financials.
        story: Scenario DCF drivers.
        forecast_years: Explicit forecast horizon.
        terminal_growth: Perpetual nominal growth rate.

    Raises:
        ValueError: Any precondition fails.
    """
    if base.revenue <= 0.0 or base.shares <= 0.0:
        raise ValueError("base revenue and shares must be positive")
    if forecast_years < 2:
        raise ValueError(f"forecast_years must be at least 2, got {forecast_years}")
    if story.sales_to_capital <= 0.0:
        raise ValueError(f"sales_to_capital must be positive, got {story.sales_to_capital}")
    if story.cost_of_capital <= terminal_growth:
        raise ValueError("cost_of_capital must exceed terminal_growth")
    if not 0.0 <= story.failure_prob < 1.0:
        raise ValueError(f"failure_prob must be in [0, 1), got {story.failure_prob}")


def value_per_share(
    base: BaseYear, story: StoryInputs, forecast_years: int, terminal_growth: float
) -> float:
    """Compute intrinsic equity value per share through Damodaran's fixed two-stage FCFF DCF.

    Years 1 to ``min(5, forecast_years)`` grow revenue at ``story.revenue_growth``; remaining
    years fade growth linearly to ``terminal_growth``. Margin converges linearly to
    ``story.operating_margin``. Terminal value assumes mature ROIC equals WACC.

    Args:
        base: Base-year XBRL financials.
        story: Narrative DCF drivers for one scenario.
        forecast_years: Number of explicit forecast years (>= 2).
        terminal_growth: Perpetual nominal growth rate after year ``forecast_years``.

    Returns:
        Failure-adjusted intrinsic equity value per share (never negative).

    Examples:
        >>> base = BaseYear(100.0, 20.0, 0.25, 10.0, 5.0, 0.0, 0.0, 10.0)
        >>> story = StoryInputs("base", 1.0, 0.08, 0.22, 2.0, 0.09, 0.0)
        >>> round(value_per_share(base, story, 10, 0.025), 2) > 0
        True
    """
    _validate_dcf(base, story, forecast_years, terminal_growth)
    base_margin = base.operating_income / base.revenue
    high_years = min(HIGH_GROWTH_YEARS, forecast_years)
    fade_years = forecast_years - high_years
    revenue, pv_fcff, rate = base.revenue, 0.0, story.cost_of_capital
    # Project revenue, converging operating margin, NOPAT and FCFF across each explicit year.
    for year in range(1, forecast_years + 1):
        growth = (
            story.revenue_growth
            if year <= high_years or fade_years == 0
            else story.revenue_growth
            + ((year - high_years) / fade_years) * (terminal_growth - story.revenue_growth)
        )
        next_rev = max(0.0, revenue * (1.0 + growth))
        margin = base_margin + (year / forecast_years) * (story.operating_margin - base_margin)
        ebit = next_rev * margin
        nopat = ebit * (1.0 - base.tax_rate) if ebit > 0.0 else ebit
        reinvestment = max(0.0, next_rev - revenue) / story.sales_to_capital
        pv_fcff += (nopat - reinvestment) / ((1.0 + rate) ** year)
        revenue = next_rev
    # Mature-firm terminal value: reinvestment rate equals terminal_growth / cost_of_capital.
    term_ebit = revenue * (1.0 + terminal_growth) * story.operating_margin
    term_nopat = term_ebit * (1.0 - base.tax_rate) if term_ebit > 0.0 else term_ebit
    term_val = max(0.0, term_nopat * (1.0 - terminal_growth / rate) / (rate - terminal_growth))
    op_val = pv_fcff + term_val / ((1.0 + rate) ** forecast_years)
    eq_val = max(0.0, op_val + base.cash - base.debt - base.preferred - base.minority)
    return eq_val * (1.0 - story.failure_prob) / base.shares


def expected_value(
    base: BaseYear,
    stories: Sequence[StoryInputs],
    forecast_years: int,
    terminal_growth: float,
) -> DCFValuation | None:
    """Compute probability-weighted DCF value across the three stories.

    Args:
        base: Point-in-time base-year financials.
        stories: Three validated scenarios (``bear``, ``base``, ``bull``).
        forecast_years: Explicit DCF horizon in years.
        terminal_growth: Perpetual nominal growth rate.

    Returns:
        :class:`DCFValuation`, or None if any scenario has ``cost_of_capital <= terminal_growth``.
    """
    values: dict[str, float] = {}
    probs: dict[str, float] = {}
    weighted = 0.0
    weighted_fail = 0.0
    # Evaluate each scenario and accumulate probability-weighted intrinsic value.
    for story in stories:
        if story.cost_of_capital <= terminal_growth:
            return None
        val = value_per_share(base, story, forecast_years, terminal_growth)
        values[story.name] = val
        probs[story.name] = story.probability
        weighted += story.probability * val
        weighted_fail += story.probability * story.failure_prob
    if "base" not in values:
        return None
    return DCFValuation(
        expected_value=weighted,
        base_value=values["base"],
        scenario_values=values,
        failure_prob=weighted_fail,
        p_bull=probs.get("bull", 0.0),
        p_bear=probs.get("bear", 0.0),
    )


def revenue_bucket(growth: float) -> int:
    """Map realised YoY revenue growth to the 3-story outcome index.

    Outcome 0 (bear) is ``growth < 0%``, outcome 1 (base) is ``0% <= growth <= 10%``, and
    outcome 2 (bull) is ``growth > 10%``.

    Args:
        growth: Realised one-year fractional revenue growth, ``(R_{t+1} - R_t) / R_t``.

    Returns:
        Outcome index in ``{0, 1, 2}``.

    Examples:
        >>> revenue_bucket(-0.05), revenue_bucket(0.05), revenue_bucket(0.15)
        (0, 1, 2)
    """
    if growth < BEAR_THRESHOLD:
        return 0
    if growth > BULL_THRESHOLD:
        return 2
    return 1


def score_stories(
    forecasts: Sequence[tuple[tuple[float, float, float], int]],
) -> dict[str, float]:
    """Score multi-story probability forecasts with Brier and log proper scoring rules (#109).

    Compares the model's 3-outcome probability forecasts against a uniform ``(1/3, 1/3, 1/3)``
    baseline using :func:`open_familyoffice.evaluation.stats.scoring.compare`.

    Args:
        forecasts: Sequence of ``((p_bear, p_base, p_bull), outcome_index)`` pairs.

    Returns:
        Dictionary with ``count``, ``brier``, ``log_score``, ``baseline_brier``,
        ``baseline_log``, ``brier_diff`` and ``brier_t``.

    Raises:
        ValueError: ``forecasts`` is empty.

    Examples:
        >>> out = score_stories([((0.1, 0.7, 0.2), 1), ((0.6, 0.3, 0.1), 0)])
        >>> out["count"], out["brier"] < out["baseline_brier"]
        (2.0, True)
    """
    if not forecasts:
        raise ValueError("forecasts must not be empty")
    # Score every event against a uniform baseline using Brier and log losses (#109).
    uniform = (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0)
    briers = [scoring.brier(probs, outcome) for probs, outcome in forecasts]
    logs = [scoring.log_score(probs, outcome) for probs, outcome in forecasts]
    base_briers = [scoring.brier(uniform, outcome) for _, outcome in forecasts]
    base_logs = [scoring.log_score(uniform, outcome) for _, outcome in forecasts]
    brier_mean = statistics.fmean(briers)
    base_brier_mean = statistics.fmean(base_briers)
    try:
        brier_t = scoring.compare(briers, base_briers).statistic
    except ValueError:
        brier_t = math.nan
    return {
        "count": float(len(forecasts)),
        "brier": brier_mean,
        "log_score": statistics.fmean(logs),
        "baseline_brier": base_brier_mean,
        "baseline_log": statistics.fmean(base_logs),
        "brier_diff": brier_mean - base_brier_mean,
        "brier_t": brier_t,
    }
