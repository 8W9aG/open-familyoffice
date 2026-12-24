"""Quantitative ticker profile computed from a store's daily bars (#1706).

The numbers block is computed here so both ``scripts/ticker_profile.py`` and the site build
share one source of truth. A research agent reads the block and never recomputes it.
"""

from __future__ import annotations

import math
import statistics
from bisect import bisect_right
from collections.abc import Sequence
from datetime import date, datetime
from itertools import pairwise
from typing import Any

from open_familyoffice.costs import cash
from open_familyoffice.data.markets import actions
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.evaluation import betas, conditions
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.graph import graphs
from open_familyoffice.graph.graph_versions import merged
from open_familyoffice.research import profile_stats as stats
from open_familyoffice.research.profile_types import (
    BenchmarkStat,
    BuildContext,
    ConditionStat,
    GraphEdgeStat,
    Profile,
)
from open_familyoffice.schedule import DAILY
from open_familyoffice.site_parts import graph as site_graph
from open_familyoffice.storage import futures_rolls
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Source, Ticker

YEAR_DAYS = 365.25  # calendar days per year for annualisation
BENCHMARKS = ("SPY", "AGG", "GLD", "BTC-USD")  # cross-asset references (#1706)
MIN_BETA_PAIRS = 4  # minimum overlapping observations for correlation and beta


def _factor_labels(
    store: Store, at: datetime, first: int = conditions.FIRST, step: int = conditions.REFIT
) -> tuple[tuple[datetime, ...], tuple[int | None, ...]]:
    """Fit expanding-window market condition labels once on :data:`conditions.FACTORS`.

    Args:
        store: Store containing factor observations.
        at: Point-in-time read timestamp.
        first: Minimum periods before the first condition fit.
        step: Periods between expanding-window refits.

    Returns:
        ``(times, labels)`` where each time has all factor levels known, or empty if too short.
    """
    series = []
    for src in conditions.FACTORS:
        bars = actions.known_at(store.records(src, DAILY), at, BACKFILL.get(src.dataset))
        pts = [(b.time, b.values["value"]) for b in bars if "value" in b.values]
        if not pts:
            return (), ()
        series.append(pts)
    # Forward-fill each factor from known bars only, keeping rows where all factors exist.
    stamps = sorted({t for pts in series for t, _ in pts})
    idx = [0] * len(series)
    latest: list[float | None] = [None] * len(series)
    known_times: list[datetime] = []
    rows: list[list[float]] = []
    for t in stamps:
        for k, pts in enumerate(series):
            while idx[k] < len(pts) and pts[idx[k]][0] <= t:
                latest[k] = pts[idx[k]][1]
                idx[k] += 1
        vals = [v for v in latest if v is not None]
        if len(vals) == len(latest):
            known_times.append(t)
            rows.append(vals)
    if len(rows) < first:
        return (), ()
    return tuple(known_times), tuple(conditions.labels(rows, memory=False, first=first, step=step))


def _daily_excess(
    records: Sequence[dict[str, Any]],
    source: Source,
    at: datetime,
    bills: Sequence[dict[str, Any]],
) -> dict[date, float]:
    """Daily total returns minus DTB3 bill returns (when available), keyed by UTC date.

    Args:
        records: Stored lines of the benchmark ticker.
        source: Benchmark source, for its back-fill delay.
        at: Point-in-time read timestamp.
        bills: Stored DTB3 lines.

    Returns:
        Mapping from UTC calendar date to daily excess (or raw) return.
    """
    rets = actions.total_returns(records, at, BACKFILL.get(source.dataset))
    if not rets:
        return {}
    bar_times = [b.time for b in actions.consistent(records, at, BACKFILL.get(source.dataset))
                 if b.close is not None and b.close > 0]  # fmt: skip
    bill_map = cash.bill_returns(bills, bar_times) if bills else {}
    return {t.date(): r - bill_map.get(t, 0.0) for t, r in rets}


def inputs(registry: Registry, tickers: Sequence[str]) -> list[Source]:
    """The daily series that the profiles of some tickers read (#2433).

    The deploy copies these from the Volume (``scripts/store_from_volume.py``). Then the site
    shows the profile and the chart of each ticker with a research report.

    Args:
        registry: The registry.
        tickers: The tickers' ids. An id that is not a registered ticker adds nothing.

    Returns:
        The bills, the market-condition factors, the benchmarks' prices, then the tickers'
        prices, each once, in that order. A price is the daily one: only hourly bars pick
        another source (:meth:`Ticker.price`).
    """
    found = [cash.RISK_FREE, *conditions.FACTORS]
    for tid in (*BENCHMARKS, *tickers):
        if tid in registry.tickers:
            source = registry.tickers[tid].price(DAILY)  # pragma: no mutate, equivalent: see doc
            found.append(source)
    return list(dict.fromkeys(found))


def context(
    registry: Registry,
    store: Store,
    at: datetime,
    links: dict[str, site_graph.Links] | None = None,
    *,
    first: int = conditions.FIRST,
    step: int = conditions.REFIT,
) -> BuildContext:
    """Build shared context once for profiling one or many tickers.

    Args:
        registry: Loaded registry.
        store: Store containing observations and optional graph builds.
        at: Point-in-time reference timestamp.
        links: Optional precomputed graph links from :func:`site_graph.by_ticker`.
        first: Minimum periods before the first market-condition fit.
        step: Periods between expanding-window condition refits.

    Returns:
        The precomputed :class:`BuildContext`.
    """
    bills = tuple(store.records(cash.RISK_FREE, DAILY))
    cond_times, cond_labels = _factor_labels(store, at, first=first, step=step)
    bench: dict[str, dict[date, float]] = {}
    for b in BENCHMARKS:
        unit = registry.tickers.get(b)
        if unit is None:
            continue
        src = unit.price(DAILY)
        recs = store.records(src, DAILY)
        if recs:
            daily = _daily_excess(recs, src, at, bills)
            if daily:
                bench[b] = daily
    if links is None:
        found = site_graph.nodes(registry, graphs.graph(registry))
        edges = merged(store.builds(graphs.NAME, at))[1]
        links = site_graph.by_ticker(found, site_graph.usable(edges, found))
    return BuildContext(store, at, bills, cond_times, cond_labels, bench, links)


def _by_condition(
    obs_times: Sequence[datetime], values: Sequence[float], ctx: BuildContext
) -> tuple[ConditionStat, ...]:
    """Summarise ticker observations in each expanding-window market condition.

    Args:
        obs_times: Observation end timestamps.
        values: Period returns or changes.
        ctx: Shared build context holding precomputed condition labels.

    Returns:
        One :class:`ConditionStat` per populated condition, calmest first.
    """
    if not ctx.condition_times:
        return ()
    groups: dict[int, list[float]] = {}
    for t, v in zip(obs_times, values, strict=True):
        pos = bisect_right(ctx.condition_times, t) - 1
        if pos >= 0 and (label := ctx.condition_labels[pos]) is not None:
            groups.setdefault(label, []).append(v)
    total = sum(len(vs) for vs in groups.values())
    if not total:
        return ()
    out = []
    for k in sorted(groups):
        vs = groups[k]
        sd = statistics.stdev(vs) if len(vs) > 1 else None
        se = sd / math.sqrt(len(vs)) if sd is not None else None
        out.append(ConditionStat(k + 1, len(vs), len(vs) / total, statistics.fmean(vs), se, sd))
    return tuple(out)


def _vs_benchmarks(
    ticker_id: str,
    obs_times: Sequence[datetime],
    values: Sequence[float],
    bill_map: dict[datetime, float],
    tradable: bool,
    ctx: BuildContext,
) -> tuple[BenchmarkStat, ...]:
    """Correlation and Newey-West beta against :data:`BENCHMARKS`.

    Args:
        ticker_id: The ticker being profiled (skipped if it is itself a benchmark).
        obs_times: Observation end timestamps.
        values: Period returns (tradable) or changes (untradable).
        bill_map: Per-timestamp DTB3 bill returns.
        tradable: Whether ``values`` are total returns (subtracting bills) or raw changes.
        ctx: Shared build context holding benchmark daily returns.

    Returns:
        One :class:`BenchmarkStat` per benchmark with at least :data:`MIN_BETA_PAIRS` overlaps.
    """
    by_day = {
        t.date(): (v - bill_map.get(t, 0.0) if tradable else v)
        for t, v in zip(
            obs_times, values, strict=True
        )  # pragma: no mutate, equivalent: same length
    }
    out = []
    for name in BENCHMARKS:
        if name == ticker_id or name not in ctx.benchmark_returns:
            continue
        bench = ctx.benchmark_returns[name]
        common = sorted(set(by_day) & set(bench))
        if len(common) < MIN_BETA_PAIRS:
            continue
        ys = [by_day[d] for d in common]
        xs = [bench[d] for d in common]
        r = stats.corr(ys, xs)
        if r is None:
            continue
        lags = min(betas.LAGS, len(common) - 1)
        out.append(BenchmarkStat(name, len(common), r, betas.beta(ys, xs, lags)))
    return tuple(out)


def _extract_series(
    ticker: Ticker, records: Sequence[dict[str, Any]], at: datetime
) -> tuple[list[datetime], list[datetime], list[float], list[float], str]:
    """Extract bar times, observation times, returns/changes and levels for ``ticker``.

    Args:
        ticker: The ticker unit.
        records: Stored lines of its primary daily source.
        at: Point-in-time read timestamp.

    Returns:
        ``(bar_times, obs_times, values, levels, series_kind)``, or empty lists if no usable bars.
    """
    delay = BACKFILL.get(ticker.price(DAILY).dataset)
    if ticker.tradable:
        adj = [b for b in actions.consistent(records, at, delay)
               if b.close is not None and b.close > 0]  # fmt: skip
        if adj:
            rets = actions.total_returns(records, at, delay)
            return ([b.time for b in adj], [t for t, _ in rets], [r for _, r in rets],
                    [float(b.close) for b in adj if b.close is not None], "returns")  # fmt: skip
    key = ticker.value_field or "value"  # a series of several fields names the one to read
    bars = [b for b in actions.known_at(records, at, delay) if key in b.values]
    if not bars:
        return [], [], [], [], "changes"  # pragma: no mutate, equivalent: compute returns None
    times = [b.time for b in bars]
    levels = [b.values[key] for b in bars]
    changes = [b - a for a, b in pairwise(levels)]
    return times, times[1:], changes, levels, "changes"


def _performance(
    bar_times: Sequence[datetime],
    obs_times: Sequence[datetime],
    values: Sequence[float],
    series_kind: str,
    bill_map: dict[datetime, float],
) -> tuple[float | None, float | None, float | None, Estimate | None]:
    """Annual return, mean period move, volatility and annualised Sharpe over bills.

    Args:
        bar_times: All usable bar timestamps.
        obs_times: Return/change end timestamps.
        values: Period returns or changes.
        series_kind: ``"returns"`` or ``"changes"``.
        bill_map: Daily bill returns keyed by period end timestamp.

    Returns:
        ``(annual_return, mean_period, annual_volatility, sharpe_over_bills)``.
    """
    if not values:
        return None, None, None, None
    mean_p = statistics.fmean(values)
    years = (bar_times[-1] - bar_times[0]).days / YEAR_DAYS
    if series_kind != "returns":
        vol = statistics.stdev(values) if len(values) > 1 else None
        return None, mean_p, vol, None
    wealth = math.prod(1.0 + r for r in values)
    ann_ret = wealth ** (1.0 / years) - 1.0 if years > 0 and wealth > 0 else None
    ppy = len(values) / years if years > 0 else 0.0
    ann_vol = statistics.stdev(values) * math.sqrt(ppy) if len(values) > 1 and ppy > 0 else None
    sr: Estimate | None = None
    if len(values) > 1 and ppy > 0:
        bills = [bill_map.get(t, 0.0) for t in obs_times]
        est = cash.excess_sharpe(values, bills)
        scale = math.sqrt(ppy)
        sr = Estimate(est.value * scale, None if est.se is None else est.se * scale)
    return ann_ret, mean_p, ann_vol, sr


def _graph_edges(ticker_id: str, links: dict[str, site_graph.Links]) -> tuple[GraphEdgeStat, ...]:
    """Usable dependency-graph edges touching ``ticker_id``.

    Args:
        ticker_id: Ticker id.
        links: Graph links map from :func:`site_graph.by_ticker`.

    Returns:
        Outgoing then incoming :class:`GraphEdgeStat` entries.
    """
    found = links.get(ticker_id)
    if not found:
        return ()
    out = []
    for direction in ("out", "in"):
        for other, edge in found[direction]:
            out.append(GraphEdgeStat(direction, other.label, edge.method, edge.lag, edge.sign,
                                     edge.q, edge.frequency))  # fmt: skip
    return tuple(out)


def _history(
    bar_times: Sequence[datetime],
    obs_times: Sequence[datetime],
    values: Sequence[float],
    levels: Sequence[float],
    series_kind: str,
) -> tuple[tuple[str, float], ...]:
    """The series over time for the chart on a ticker's page (#2433).

    Args:
        bar_times: All usable bar timestamps.
        obs_times: Return or change end timestamps.
        values: Period returns or changes.
        levels: The level at each bar.
        series_kind: ``"returns"`` or ``"changes"``.

    Returns:
        (ISO 8601 date, value) in time order. For ``"returns"``, the value is the growth of 1
        in total return: 1 at the first bar, then the product of the returns to each end
        time. For ``"changes"``, the value is the level at each bar.

    Examples:
        >>> from datetime import datetime
        >>> days = [datetime(2026, 1, d) for d in (1, 2, 3)]
        >>> _history(days, days[1:], [0.1, -0.5], [], "returns")
        (('2026-01-01', 1.0), ('2026-01-02', 1.1), ('2026-01-03', 0.55))
        >>> _history(days, days[1:], [1.0, 2.0], [3.0, 4.0, 6.0], "changes")
        (('2026-01-01', 3.0), ('2026-01-02', 4.0), ('2026-01-03', 6.0))
    """
    if series_kind != "returns":
        return tuple((f"{t:%Y-%m-%d}", levels[i]) for i, t in enumerate(bar_times))
    out, wealth = [(f"{bar_times[0]:%Y-%m-%d}", 1.0)], 1.0
    for i, t in enumerate(obs_times):
        wealth *= 1.0 + values[i]
        out.append((f"{t:%Y-%m-%d}", wealth))
    return tuple(out)


def compute(ticker: Ticker, ctx: BuildContext) -> Profile | None:
    """Compute the full quantitative profile for one ticker from ``ctx``.

    Args:
        ticker: The ticker unit.
        ctx: Precomputed :class:`BuildContext`.

    Returns:
        :class:`Profile`, or None when the store has no usable bars for ``ticker``.
    """
    price = ticker.price(DAILY)  # pragma: no mutate, equivalent: only HOURLY picks another one
    # A future's provider series is back-adjusted at each roll, as in a backtest (#2836, #2910).
    records = futures_rolls.ticker_lines(ticker, ctx.store.records(price, DAILY))
    if not records:
        return None
    bar_times, obs_times, values, levels, kind = _extract_series(ticker, records, ctx.at)
    if not bar_times:
        return None
    bill_map = cash.bill_returns(ctx.bills, bar_times) if kind == "returns" and ctx.bills else {}
    ann_ret, mean_p, ann_vol, sr = _performance(bar_times, obs_times, values, kind, bill_map)
    dd = (
        None
        if not values
        else stats.drawdown_returns(bar_times, values)
        if kind == "returns"
        else stats.drawdown_levels(bar_times, levels)
    )
    skew, kurt, t_lo, t_hi = stats.distribution(values)
    wd, mo = stats.buckets(obs_times, values)
    return Profile(
        ticker.id, ticker.tradable, kind, f"{bar_times[0]:%Y-%m-%d}", f"{bar_times[-1]:%Y-%m-%d}",
        len(bar_times), len(values), stats.gaps(bar_times), ann_ret, mean_p, ann_vol, sr,
        bool(bill_map), dd, skew, kurt, t_lo, t_hi, stats.autocorr(values), wd, mo,
        _by_condition(obs_times, values, ctx),
        _vs_benchmarks(ticker.id, obs_times, values, bill_map, kind == "returns", ctx),
        _graph_edges(ticker.id, ctx.graph_links),
        _history(bar_times, obs_times, values, levels, kind),
    )  # fmt: skip
