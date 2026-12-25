"""Friction waterfall, segregated collateral, margin sweep and crisis diagnostics (#652).

Measures cost drag across gross, spread/commission/roll, IBKR financing and
Reg T segregated short collateral. Also evaluates Hurst, Ooi and Pedersen's
(2017) worst-drawdown crisis alpha (Exhibits 6 and 7).
"""

from __future__ import annotations

import math
import statistics
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tsmom_model as tm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.evaluation import harness  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run, simulate  # noqa: E402
from open_familyoffice.units import Source, Strategy  # noqa: E402

ANN_DAYS = 252.0
IBKR_STOCKS = VENUES["ibkr-us-stocks"]
MARGIN_GRID_BPS = (0, 50, 100, 150, 200, 300, 500)
WATERFALL_NAMES = (
    "tsmom-12-full",
    "tsmom-8-nofut",
    "tsmom-6-etfs",
    "tsmom-4-futures",
    "tsmom-12-cap1",
    "tsmom-12-blend1312",
    "tsh-12-full",
)
MARGIN_NAMES = (
    "tsmom-12-full",
    "tsmom-8-nofut",
    "tsmom-12-cap2",
    "tsmom-12-blend1312",
    "tsh-12-full",
)
CRISES = (
    ("dotcom", "Dot-com bust (2000–2002)", "2000-03-01", "2002-10-31"),
    ("gfc", "Global financial crisis (2007–2009)", "2007-10-01", "2009-03-31"),
    ("euro2011", "Euro debt shock (2011)", "2011-05-01", "2011-10-03"),
    ("covid", "COVID crash (Feb–Mar 2020)", "2020-02-01", "2020-03-31"),
    ("bear2022", "2022 rate bear market", "2022-01-01", "2022-10-31"),
    ("tariff2025", "2025 tariff shock (Feb–Apr)", "2025-02-01", "2025-04-30"),
)


def _zero_venue() -> CostModel:
    """Zero-fee, zero-financing venue for gross bill-funded runs."""
    return CostModel(
        "gross",
        lambda _p, _q, _m: 0.0,
        "gross",
        "2026-12-01",
        "checked",
        days_in_year=360,
    )


def _segregated_returns(
    run: Run, *, margin_spread: float = 0.015, short_haircut: float = 0.015
) -> list[float]:
    """Adjust daily returns for Reg T segregated short collateral (#588, #652).

    Under standard ``harness.simulate``, short sale proceeds offset long cash
    outlays (``borrowed = max(L - S - 1, 0)``). Under IBKR Reg T segregation,
    short proceeds cannot finance long purchases. Long borrowing is
    ``max(L - 1, 0)`` and short cash earns ``max(bill - haircut, 0)``.

    Args:
        run: IBKR net Run with daily ``held`` weights and ``bills``.
        margin_spread: Annual margin spread charged on extra long borrowing.
        short_haircut: Annual spread deducted from short cash interest.

    Returns:
        Adjusted daily return series under segregated short collateral.
    """
    out: list[float] = []
    for r, h, b in zip(run.returns, run.held, run.bills, strict=True):
        long_g = sum(w for w in h.values() if w > 0.0)
        short_g = sum(-w for w in h.values() if w < 0.0)
        # Compute extra borrowing beyond net exposure (L - S - 1) under Reg T.
        net_borr = max(long_g - short_g - 1.0, 0.0)
        seg_borr = max(long_g - 1.0, 0.0)
        extra_borr = max(seg_borr - net_borr, 0.0)
        daily_rate = margin_spread / 360.0
        extra_margin = extra_borr * daily_rate
        # Short proceeds locked at broker earn below DTB3 by short_haircut.
        short_drag = short_g * min(b, short_haircut / 360.0)
        out.append(r - extra_margin - short_drag)
    return out


def _gross_market(m: Market) -> Market:
    """Copy of ``m`` with zero quoted spreads and no futures roll days.

    Args:
        m: Base harness Market.
    """
    return replace(
        m,
        spreads={t: {} for t in m.spreads},
        rolls={t: set() for t in m.rolls},
    )


def _replay_policy(
    pol: Callable[[datetime, dict[str, float]], dict[str, float]],
) -> Callable[[datetime, dict[str, float]], dict[str, float]]:
    """Memoize target weights by rebalance timestamp across cost-sensitivity runs.

    Args:
        pol: Underlying harness policy callable.
    """
    memo: dict[datetime, dict[str, float]] = {}

    def cached(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Return memoized targets for ``now`` without recomputing signals.

        Args:
            now: Rebalance timestamp.
            drifted: Current drifted portfolio weights.
        """
        hit = memo.get(now)
        if hit is not None:
            return hit
        ans = pol(now, drifted)
        memo[now] = ans
        return ans

    return cached


def _slice_after(run: Run, start_date: str) -> Run:
    """Slice a Run to timestamps on or after ``start_date``.

    Args:
        run: Input daily Run.
        start_date: Inclusive ISO start date.
    """
    idx = next((i for i, t in enumerate(run.times) if t[:10] >= start_date), len(run.times))
    return replace(
        run,
        times=run.times[idx:],
        returns=run.returns[idx:],
        held=run.held[idx:],
        bills=run.bills[idx:] if run.bills else (),
    )


def _waterfall_row(
    v: tm.Variant,
    r_g: Run,
    r_t: Run,
    r_n: Run,
    risk_fn: Callable[..., dict[str, float]],
) -> dict[str, Any]:
    """Assemble one friction-waterfall row from gross, trade-net and full-net runs.

    Args:
        v: Variant specification.
        r_g: Gross bill-funded Run.
        r_t: Post-spread/roll Run with zero financing.
        r_n: Full IBKR-net Run.
        risk_fn: Risk-metrics helper.
    """
    seg_rets = _segregated_returns(r_n) if v.venue == "ibkr-us-stocks" else list(r_n.returns)
    # Evaluate identical excess-Sharpe and CAGR metrics at each friction stage.
    s_g = risk_fn(r_g.returns, r_g.bills, with_dd_se=False)
    s_t = risk_fn(r_t.returns, r_t.bills, with_dd_se=False)
    s_n = risk_fn(r_n.returns, r_n.bills, with_dd_se=False)
    s_seg = risk_fn(seg_rets, r_n.bills, with_dd_se=False)
    return {
        "experiment": "waterfall",
        "name": v.name,
        "venue": v.venue,
        "start": r_n.times[0][:10],
        "gross_ann": s_g["ann_ret"],
        "gross_sr_ex": s_g["excess_sharpe_ann"],
        "trade_ann": s_t["ann_ret"],
        "trade_sr_ex": s_t["excess_sharpe_ann"],
        "net_ann": s_n["ann_ret"],
        "net_sr_ex": s_n["excess_sharpe_ann"],
        "seg_ann": s_seg["ann_ret"],
        "seg_sr_ex": s_seg["excess_sharpe_ann"],
        "trade_drag_ann": s_g["ann_ret"] - s_t["ann_ret"],
        "fin_drag_ann": s_t["ann_ret"] - s_n["ann_ret"],
        "seg_drag_ann": s_n["ann_ret"] - s_seg["ann_ret"],
    }


def run_waterfall(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    markets: Mapping[str, Market],
    rf_by_day: Mapping[str, float],
    strat_fn: Callable[[tm.Variant], Strategy],
    risk_fn: Callable[..., dict[str, float]],
) -> list[dict[str, Any]]:
    """Decompose friction drag: gross -> trades & rolls -> financing -> segregated.

    Args:
        reg: Loaded registry.
        recs: Stored daily records for all tickers and DTB3.
        markets: Prebuilt Market per variant name.
        rf_by_day: Daily decimal risk-free rates.
        strat_fn: Strategy builder from Variant.
        risk_fn: Risk-metrics helper.

    Returns:
        List of ``waterfall`` rows for ``results.jsonl``.
    """
    gross_v = _zero_venue()
    by_name = {v.name: v for v in tm.VARIANTS}
    rows: list[dict[str, Any]] = []
    # Run each waterfall variant across four progressively stricter friction stages.
    for name in WATERFALL_NAMES:
        v, m = by_name[name], markets[name]
        start = v.start_date or ("2001-09-01" if name == "tsmom-4-futures" else "1994-02-01")
        pol = _replay_policy(
            harness.strategy_policy(reg, strat_fn(v), recs, tm.make_targets(v, rf_by_day))
        )
        base_v = VENUES[v.venue]
        trade_v = replace(base_v, margin_spread=0.0, borrow_fee=0.0)
        r_g = _slice_after(
            simulate(_gross_market(m), pol, gross_v, harness.CAPITAL, "monthly"), start
        )
        r_t = _slice_after(simulate(m, pol, trade_v, harness.CAPITAL, "monthly"), start)
        r_n = _slice_after(simulate(m, pol, base_v, harness.CAPITAL, "monthly"), start)
        rows.append(_waterfall_row(v, r_g, r_t, r_n, risk_fn))
    return rows


def run_margin_grid(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    markets: Mapping[str, Market],
    rf_by_day: Mapping[str, float],
    strat_fn: Callable[[tm.Variant], Strategy],
    risk_fn: Callable[..., dict[str, float]],
) -> list[dict[str, Any]]:
    """Sweep annual margin spread from 0 to 500 bps on key levered variants.

    Args:
        reg: Loaded registry.
        recs: Stored daily records.
        markets: Prebuilt Market per variant name.
        rf_by_day: Daily decimal risk-free rates.
        strat_fn: Strategy builder.
        risk_fn: Risk-metrics helper.

    Returns:
        List of ``margin_grid`` rows for ``results.jsonl``.
    """
    by_name = {v.name: v for v in tm.VARIANTS}
    rows: list[dict[str, Any]] = []
    # Sweep margin spreads while holding trades, spreads and borrow fee constant.
    for name in MARGIN_NAMES:
        v = by_name[name]
        m = markets[name]
        start = v.start_date or "1994-02-01"
        pol = _replay_policy(
            harness.strategy_policy(reg, strat_fn(v), recs, tm.make_targets(v, rf_by_day))
        )
        for bps in MARGIN_GRID_BPS:
            venue = replace(IBKR_STOCKS, margin_spread=bps / 10_000.0)
            run = _slice_after(simulate(m, pol, venue, harness.CAPITAL, "monthly"), start)
            s = risk_fn(run.returns, run.bills, with_dd_se=False)
            rows.append(
                {
                    "experiment": "margin_grid",
                    "name": name,
                    "margin_bps": bps,
                    "ann_ret": s["ann_ret"],
                    "excess_sharpe_ann": s["excess_sharpe_ann"],
                    "sortino_ann": s["sortino_ann"],
                    "max_dd": s["max_dd"],
                }
            )
    return rows


def _window_cum(run: Run, start: str, end: str) -> tuple[float, float]:
    """Compounded return and mean gross exposure inside ``[start, end]``.

    Args:
        run: Daily Run.
        start: Inclusive ISO start date.
        end: Inclusive ISO end date.
    """
    sub = [
        (r, sum(abs(w) for w in h.values()))
        for t, r, h in zip(run.times, run.returns, run.held, strict=True)
        if start <= t[:10] <= end
    ]
    if not sub:
        return 0.0, 0.0
    cum = math.prod(1.0 + r for r, _ in sub) - 1.0
    return cum, statistics.fmean(g for _, g in sub)


def _top_drawdowns(
    times: Sequence[str], returns: Sequence[float], count: int = 10
) -> list[tuple[str, str, float]]:
    """Find the ``count`` largest non-overlapping peak-to-trough drawdowns (Exhibit 6).

    Args:
        times: Daily ISO timestamps.
        returns: Daily return series.
        count: Number of distinct worst drawdowns to extract.

    Returns:
        List of ``(peak_date, trough_date, drawdown_return)`` sorted worst first.
    """
    eq = np.cumprod(1.0 + np.asarray(returns, dtype=float))
    peaks = np.maximum.accumulate(eq)
    dds = eq / peaks - 1.0
    episodes: list[tuple[str, str, float]] = []
    i = 0
    n = len(eq)
    # Segment drawdown episodes between successive all-time equity highs.
    while i < n:
        if dds[i] < 0.0:
            start = max(i - 1, 0)
            j = i
            while j < n and dds[j] < 0.0:
                j += 1
            trough = i + int(np.argmin(dds[i:j]))
            episodes.append((times[start][:10], times[trough][:10], float(dds[trough])))
            i = j
        else:
            i += 1
    episodes.sort(key=lambda e: e[2])
    return episodes[:count]


def run_crises_and_overlays(
    runs: Mapping[str, Run],
    spy_run: Run,
    p6040_run: Run,
    risk_fn: Callable[..., dict[str, float]],
) -> list[dict[str, Any]]:
    """Named crises, Hurst Exhibit 6 worst 60/40 drawdowns and Exhibit 7 80/20 blends.

    Args:
        runs: Mapping from variant name to IBKR net Run.
        spy_run: Buy-and-hold SPY Run.
        p6040_run: Monthly-rebalanced 60% SPY / 40% TLT Run.
        risk_fn: Risk-metrics helper.

    Returns:
        Rows for ``crisis``, ``exhibit6`` and ``exhibit7`` experiments.
    """
    rows: list[dict[str, Any]] = []
    names = ("tsmom-12-full", "tsmom-8-nofut", "tsmom-12-cap1", "tsmom-12-blend1312", "tsh-12-full")
    # Evaluate fixed historical crisis windows across SPY and core TSMOM variants.
    for slug, label, s_date, e_date in CRISES:
        spy_c, _ = _window_cum(spy_run, s_date, e_date)
        p60_c, _ = _window_cum(p6040_run, s_date, e_date)
        row: dict[str, Any] = {
            "experiment": "crisis",
            "crisis": slug,
            "label": label,
            "start": s_date,
            "end": e_date,
            "spy_cum": spy_c,
            "p6040_cum": p60_c,
        }
        for name in names:
            c, g = _window_cum(runs[name], s_date, e_date)
            row[f"{name}_cum"] = c
            row[f"{name}_gross"] = g
        rows.append(row)
    # Hurst et al. (2017) Exhibit 6: 10 worst non-overlapping 60/40 drawdowns.
    worst_10 = _top_drawdowns(p6040_run.times, p6040_run.returns, count=10)
    for rank, (pk, tr, dd) in enumerate(worst_10, start=1):
        row = {
            "experiment": "exhibit6",
            "rank": rank,
            "peak": pk,
            "trough": tr,
            "p6040_dd": dd,
        }
        for name in ("tsmom-12-full", "tsmom-8-nofut", "tsmom-12-cap1", "tsh-12-full"):
            c, _ = _window_cum(runs[name], pk, tr)
            row[f"{name}_cum"] = c
        rows.append(row)
    # Hurst et al. (2017) Exhibit 7: 80% 60/40 + 20% TSMOM portfolio overlay.
    rows.extend(_exhibit7_rows(runs, p6040_run, risk_fn))
    return rows


def _exhibit7_rows(
    runs: Mapping[str, Run],
    p6040_run: Run,
    risk_fn: Callable[..., dict[str, float]],
) -> list[dict[str, Any]]:
    """Compute 60/40 standalone and 80/20 overlay stats on overlapping dates.

    Args:
        runs: Mapping of variant name to IBKR-net Run.
        p6040_run: Monthly 60/40 SPY/TLT Run.
        risk_fn: Risk-metrics helper.
    """
    p60_map = {
        t[:10]: (r, b)
        for t, r, b in zip(p6040_run.times, p6040_run.returns, p6040_run.bills, strict=True)
    }
    # Evaluate standalone 60/40 first, then each 80/20 trend overlay on shared days.
    base_rets = [p60_map[d][0] for d in sorted(p60_map)]
    base_bills = [p60_map[d][1] for d in sorted(p60_map)]
    out: list[dict[str, Any]] = [
        {
            "experiment": "exhibit7",
            "name": "60/40-standalone",
            "weight_trend": 0.0,
            "periods": len(base_rets),
            **risk_fn(base_rets, base_bills, with_dd_se=True),
        }
    ]
    for name in MARGIN_NAMES:
        cand = "tsmom-12-cap1" if name == "tsmom-12-cap2" else name
        t_map = {t[:10]: r for t, r in zip(runs[cand].times, runs[cand].returns, strict=True)}
        days = sorted(set(p60_map) & set(t_map))
        blended = [0.8 * p60_map[d][0] + 0.2 * t_map[d] for d in days]
        bills = [p60_map[d][1] for d in days]
        corr = float(np.corrcoef([p60_map[d][0] for d in days], [t_map[d] for d in days])[0, 1])
        out.append(
            {
                "experiment": "exhibit7",
                "name": f"80-6040-20-{cand}",
                "trend_variant": cand,
                "weight_trend": 0.2,
                "periods": len(days),
                "corr_6040": corr,
                **risk_fn(blended, bills, with_dd_se=True),
            }
        )
    return out
