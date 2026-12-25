"""Metric and portfolio summary helpers for ``scripts/graph_multileg_sprt_study.py`` (#3039)."""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.evaluation.harness import Run
from open_familyoffice.research.graph_motifs import (
    MultiLegMotif,
    extract_common_drivers,
    extract_lead_lag_pairs,
    extract_mediator_chains,
    load_usable_edges,
    tradable_ticker_map,
)
from open_familyoffice.units import Registry

DateMap = dict[str, tuple[float, float, float, float]]
BUILD_DATE = date(2020, 1, 1)
PER_YEAR_DAILY = 252.0
GRAPH_CACHE = Path.home() / ".cache" / "open-familyoffice" / "graphs" / "all-2020-01-01.jsonl"
QUOTAS = {"lead_lag": 10, "common_driver": 5, "mediator_chain": 5}


def select_study_motifs(registry: Registry) -> list[MultiLegMotif]:
    """Deterministically select the 20 pre-registered motifs from all-2020-01-01.jsonl.

    Args:
        registry: Loaded unit registry.
    """
    edges = load_usable_edges(GRAPH_CACHE, method="granger", frequency="daily")
    tmap = tradable_ticker_map(registry)
    # Exclude mutual funds with trading restrictions and identical-underlying ETF/future pairs.
    excluded = {"VWEHX"}
    same_underlying = {
        frozenset(("GC", "GLD")),
        frozenset(("SI", "SLV")),
        frozenset(("EURUSD", "6E")),
        frozenset(("CHFUSD", "USDCHF")),
    }
    selected: list[MultiLegMotif] = []
    for kind, fn in (
        ("lead_lag", extract_lead_lag_pairs),
        ("common_driver", extract_common_drivers),
        ("mediator_chain", extract_mediator_chains),
    ):
        cands = [
            m
            for m in fn(edges, tmap, limit=80)
            if m.target_ticker not in excluded
            and m.hedge_ticker not in excluded
            and frozenset((m.target_ticker, m.hedge_ticker)) not in same_underlying
        ]
        selected.extend(cands[: QUOTAS[kind]])
    return selected


def placebo_stats(
    real_sr: float, real_mdd: float, r_srs: Sequence[float], r_mdds: Sequence[float], count_key: str
) -> dict[str, Any]:
    """Summarize random-timing placebo distribution against the real arm.

    Args:
        real_sr: Observed Sharpe ratio of the real SPRT arm.
        real_mdd: Observed maximum drawdown of the real SPRT arm.
        r_srs: Sharpe ratios across the random-timing controls.
        r_mdds: Maximum drawdowns across the random-timing controls.
        count_key: Output dictionary key for the control count.
    """
    if not r_srs:
        return {count_key: 0}
    n = len(r_srs)
    return {
        count_key: n,
        "median_sharpe": round(float(np.median(r_srs)), 4),
        "p05_sharpe": round(float(np.percentile(r_srs, 5)), 4),
        "p95_sharpe": round(float(np.percentile(r_srs, 95)), 4),
        "p_value_sharpe": round((1 + sum(s >= real_sr for s in r_srs)) / (1 + n), 4),
        "median_mdd": round(float(np.median(r_mdds)), 6),
        "p_value_mdd": round((1 + sum(d >= real_mdd for d in r_mdds)) / (1 + n), 4),
    }


def period_turnovers(held: Sequence[Mapping[str, float]]) -> list[float]:
    """Compute per-period one-way turnover directly from held weights.

    Args:
        held: Sequence of held weight mappings per period.
    """
    out: list[float] = []
    prev: Mapping[str, float] = {}
    for h in held:
        out.append(sum(abs(h.get(t, 0.0) - prev.get(t, 0.0)) for t in set(h) | set(prev)))
        prev = h
    return out


def summarize(
    rets: Sequence[float],
    bills: Sequence[float],
    turns: Sequence[float],
    grosses: Sequence[float],
) -> dict[str, Any]:
    """Compute net-of-cost Sharpe, Sortino, MDD, turnover, mean gross, and capital efficiency.

    Args:
        rets: Period net returns.
        bills: Period three-month bill returns.
        turns: Period one-way turnovers.
        grosses: Period gross exposures.
    """
    excess = [r - b for r, b in zip(rets, bills, strict=True)]
    n = len(rets)
    years = n / PER_YEAR_DAILY
    # Track equity peak and downside deviation to report MDD and Sortino alongside Sharpe.
    eq, peak, mdd = 1.0, 1.0, 0.0
    for r in rets:
        eq *= 1.0 + r
        peak = max(peak, eq)
        mdd = min(mdd, eq / peak - 1.0)
    cagr = (eq ** (1.0 / years) - 1.0) if eq > 0.0 and years > 0.0 else -1.0
    mean_ex = statistics.fmean(excess) if excess else 0.0
    sd_ex = statistics.stdev(excess) if len(excess) > 1 else 0.0
    sharpe = (mean_ex / sd_ex * math.sqrt(PER_YEAR_DAILY)) if sd_ex > 1e-12 else 0.0
    down = [min(0.0, e) for e in excess]
    dsd = math.sqrt(sum(x * x for x in down) / len(down)) if down else 0.0
    sortino = (mean_ex / dsd * math.sqrt(PER_YEAR_DAILY)) if dsd > 1e-12 else 0.0
    gross = statistics.fmean(grosses) if grosses else 0.0
    ann_turn = (sum(turns) / years) if years > 0.0 else 0.0
    cap_eff = (mean_ex * PER_YEAR_DAILY / gross) if gross > 1e-6 else 0.0
    return {
        "periods": n,
        "cagr": round(cagr, 6),
        "volatility": round(sd_ex * math.sqrt(PER_YEAR_DAILY), 6),
        "sharpe": round(sharpe, 4),
        "sortino": round(sortino, 4),
        "max_drawdown": round(mdd, 6),
        "turnover": round(ann_turn, 4),
        "mean_gross": round(gross, 4),
        "capital_efficiency": round(cap_eff, 4),
    }


def run_to_date_map(run: Run, times: Sequence[datetime]) -> DateMap:
    """Map each post-build period end ISO date to (net_ret, bill_ret, turnover, gross).

    Args:
        run: Completed harness simulation run.
        times: Market timestamps aligned with ``run``.
    """
    turns = period_turnovers(run.held)
    return {
        times[i + 1].date().isoformat(): (
            r,
            run.bills[i],
            turns[i],
            sum(abs(w) for w in run.held[i].values()),
        )
        for i, r in enumerate(run.returns)
        if times[i + 1].date() > BUILD_DATE
    }


def metrics_from_map(dmap: Mapping[str, tuple[float, float, float, float]]) -> dict[str, Any]:
    """Compute metrics from a date -> (net, bill, turn, gross) map.

    Args:
        dmap: Mapping from ISO date strings to period metric tuples.
    """
    ordered = [dmap[k] for k in sorted(dmap)]
    return summarize(
        [x[0] for x in ordered],
        [x[1] for x in ordered],
        [x[2] for x in ordered],
        [x[3] for x in ordered],
    )


def portfolio_metrics(sleeves: Sequence[DateMap]) -> dict[str, Any]:
    """Equal-weighted cross-motif portfolio metrics over shared post-build dates.

    Args:
        sleeves: Sequence of per-motif post-build date maps.
    """
    all_dates = sorted({d for s in sleeves for d in s})
    rets, bills, turns, grosses = [], [], [], []
    for d in all_dates:
        active = [s[d] for s in sleeves if d in s]
        if active:
            k = len(active)
            rets.append(sum(x[0] for x in active) / k)
            bills.append(sum(x[1] for x in active) / k)
            turns.append(sum(x[2] for x in active) / k)
            grosses.append(sum(x[3] for x in active) / k)
    return summarize(rets, bills, turns, grosses)
