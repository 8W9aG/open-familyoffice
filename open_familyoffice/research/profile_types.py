"""Data structures for a ticker's quantitative profile (#1706)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.site_parts import graph as site_graph
from open_familyoffice.store.store import Store


@dataclass(frozen=True)
class GapStats:
    """History spacing and gap statistics for a ticker's bar times.

    Attributes:
        median_days: Median calendar days between consecutive bars, or None for < 2 bars.
        threshold_days: Calendar-day threshold above which a gap is counted.
        gap_count: Number of consecutive bar pairs spaced above ``threshold_days``.
        max_gap_days: Longest calendar-day spacing, or None for < 2 bars.
        max_gap_start: ISO date of the bar before the longest gap, or None.
        max_gap_end: ISO date of the bar after the longest gap, or None.
    """

    median_days: float | None
    threshold_days: float
    gap_count: int
    max_gap_days: float | None
    max_gap_start: str | None
    max_gap_end: str | None


@dataclass(frozen=True)
class DrawdownStats:
    """Largest peak-to-trough fall and its recovery time.

    Attributes:
        max_loss: Fractional drawdown in ``[0, 1]`` for returns, or level drop for changes.
        peak_date: ISO date of the peak before the worst fall.
        trough_date: ISO date of the worst trough.
        recovery_days: Calendar days from trough to reclaiming the peak, or None if unrecovered.
    """

    max_loss: float
    peak_date: str
    trough_date: str
    recovery_days: int | None


@dataclass(frozen=True)
class Autocorr:
    """Sample autocorrelation of returns and absolute returns at one lag.

    Attributes:
        lag: Lag in periods.
        returns: Autocorrelation of raw returns/changes, or None if undefined.
        absolute: Autocorrelation of absolute returns/changes, or None if undefined.
        se: Bartlett IID standard error ``1 / sqrt(n)``.
    """

    lag: int
    returns: float | None
    absolute: float | None
    se: float


@dataclass(frozen=True)
class BucketStat:
    """Summary of observations in one calendar bucket (weekday or month).

    Attributes:
        label: Bucket label, such as ``"Mon"`` or ``"Jan"``.
        count: Number of observations in the bucket.
        mean: Sample mean of observations in the bucket.
        se: Standard error of the mean, or None when ``count < 2``.
    """

    label: str
    count: int
    mean: float
    se: float | None


@dataclass(frozen=True)
class ConditionStat:
    """Ticker behaviour in one expanding-window market condition.

    Attributes:
        condition: 1-based condition index (1 is calmest).
        count: Number of labelled periods in this condition.
        share: Fraction of all labelled periods in this condition.
        mean: Mean period return or change.
        se: Standard error of the mean, or None when ``count < 2``.
        volatility: Sample standard deviation of period returns/changes, or None if ``count < 2``.
    """

    condition: int
    count: int
    share: float
    mean: float
    se: float | None
    volatility: float | None


@dataclass(frozen=True)
class BenchmarkStat:
    """Correlation and Newey-West beta against one benchmark ticker.

    Attributes:
        ticker: Benchmark ticker id.
        periods: Overlapping daily observations used.
        correlation: Pearson correlation on aligned observations.
        beta: OLS slope with Newey-West standard error (:func:`betas.beta`).
    """

    ticker: str
    periods: int
    correlation: float
    beta: Estimate


@dataclass(frozen=True)
class GraphEdgeStat:
    """One usable dependency-graph edge touching the ticker.

    Attributes:
        direction: ``"out"`` (ticker helps predict other) or ``"in"`` (other helps predict ticker).
        other: Other node's display label.
        method: Graph builder name (such as ``"granger"`` or ``"pcmci"``).
        lag: Lag of the edge.
        sign: Positive (+1) or negative (-1) effect sign.
        q: False-discovery-rate adjusted q-value.
        frequency: Frequency of the series pair.
    """

    direction: str
    other: str
    method: str
    lag: int
    sign: int
    q: float
    frequency: str


@dataclass(frozen=True)
class Profile:
    """Full quantitative profile for one ticker.

    Attributes:
        ticker: Ticker id.
        tradable: Whether the ticker is tradable.
        series_kind: ``"returns"`` for price total returns, ``"changes"`` for level differences.
        start: ISO date of the first bar.
        end: ISO date of the last bar.
        bars: Number of usable bars.
        periods: Number of returns or changes.
        gaps: Spacing and gap summary.
        annual_return: Annualised compounded return (returns only), or None.
        mean_period: Mean period return or change, or None.
        annual_volatility: Annualised volatility (returns) or period std (changes), or None.
        sharpe_over_bills: Annualised excess Sharpe over DTB3 (returns only), or None.
        used_bills: Whether DTB3 bill rates were present in the store.
        drawdown: Largest peak-to-trough fall and recovery, or None.
        skew: Sample skewness, or None.
        kurtosis: Raw kurtosis (3 for normal), or None.
        tail_lower: Hill lower-tail exponent estimate, or None.
        tail_upper: Hill upper-tail exponent estimate, or None.
        autocorr: Autocorrelations at ``AUTOCORR_LAGS``.
        by_weekday: Mean and SE by day of week.
        by_month: Mean and SE by month of year.
        conditions: Behaviour in each expanding-window market condition.
        benchmarks: Correlations and betas against ``BENCHMARKS``.
        edges: Usable dependency-graph edges touching the ticker.
        history: The series over time for the page's chart (#2433), as (ISO 8601 date,
            value): the growth of 1 in total return for ``"returns"``, or the level for
            ``"changes"``. Empty when the profile has no series.
    """

    ticker: str
    tradable: bool
    series_kind: str
    start: str
    end: str
    bars: int
    periods: int
    gaps: GapStats
    annual_return: float | None
    mean_period: float | None
    annual_volatility: float | None
    sharpe_over_bills: Estimate | None
    used_bills: bool
    drawdown: DrawdownStats | None
    skew: float | None
    kurtosis: float | None
    tail_lower: Estimate | None
    tail_upper: Estimate | None
    autocorr: tuple[Autocorr, ...]
    by_weekday: tuple[BucketStat, ...]
    by_month: tuple[BucketStat, ...]
    conditions: tuple[ConditionStat, ...]
    benchmarks: tuple[BenchmarkStat, ...]
    edges: tuple[GraphEdgeStat, ...]
    history: tuple[tuple[str, float], ...] = ()


@dataclass(frozen=True)
class BuildContext:
    """Shared store data precomputed once across all tickers in a build.

    Attributes:
        store: Store holding daily observations and graph builds.
        at: Reference timestamp for point-in-time reads.
        bills: Stored DTB3 lines.
        condition_times: Timestamps of labelled factor rows, in order.
        condition_labels: Expanding-window condition labels matching ``condition_times``.
        benchmark_returns: Daily excess (or raw) returns by UTC date for each benchmark.
        graph_links: Usable dependency-graph links by ticker id.
    """

    store: Store
    at: datetime
    bills: tuple[dict[str, Any], ...]
    condition_times: tuple[datetime, ...]
    condition_labels: tuple[int | None, ...]
    benchmark_returns: dict[str, dict[date, float]]
    graph_links: dict[str, site_graph.Links]
