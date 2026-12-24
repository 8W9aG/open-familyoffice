"""Diagnostic decompositions for the volatility-managed SPY paper (#605).

Provides the friction waterfall (gross -> spread/fee -> margin -> tax), the
margin-spread sensitivity grid (0 to 500 bps), and the five historical crisis
drawdown windows.
"""

from __future__ import annotations

import math
import statistics
import sys
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import volspy_model as vm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import cash, dividend_tax  # noqa: E402
from open_familyoffice.costs.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.evaluation import harness  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run, simulate  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402
from open_familyoffice.units import Source, Strategy  # noqa: E402

ANN_DAYS = 252.0
IBKR = VENUES["ibkr-us-stocks"]
MARGIN_GRID_BPS = (0, 50, 100, 150, 200, 300, 500)
WATERFALL_NAMES = (
    "inv-var-cap1",
    "inv-var-cap1.5",
    "inv-var-cap2",
    "inv-var-uncapped",
    "inv-vol-cap1.5",
    "expanding-cap5",
    "cowy-mix",
)
MARGIN_NAMES = (
    "inv-var-cap1.5",
    "inv-var-cap2",
    "inv-var-uncapped",
    "inv-vol-cap1.5",
    "expanding-cap5",
)
CRISES = (
    ("dotcom", "Dot-com bust (2000–2002)", "2000-03-01", "2002-10-31"),
    ("gfc", "Global financial crisis (2007–2009)", "2007-10-01", "2009-03-31"),
    ("covid", "COVID crash (Feb–Mar 2020)", "2020-02-01", "2020-03-31"),
    ("bear2022", "2022 rate bear market", "2022-01-01", "2022-10-31"),
    ("tariff2025", "2025 tariff shock (Feb–Apr)", "2025-02-01", "2025-04-30"),
)


def _waterfall_row(
    v: vm.Variant,
    r_g: Run,
    r_t: Run,
    r_n: Run,
    spy_run: Run,
    risk_fn: Callable[..., dict[str, float]],
) -> dict[str, Any]:
    """Assemble one friction-waterfall row from gross, trade-net and full-net runs.

    Args:
        v: Variant specification.
        r_g: Gross run (bill funding only).
        r_t: Trade-cost run (spread and fee, zero margin spread).
        r_n: Full IBKR net run (150 bps margin spread).
        spy_run: Buy-and-hold SPY run for UK dividend-tax delta.
        risk_fn: Risk-metrics helper.

    Returns:
        Serializable waterfall dictionary.
    """
    s_g = risk_fn(r_g.returns, r_g.bills, with_dd_se=False)
    s_t = risk_fn(r_t.returns, r_t.bills, with_dd_se=False)
    s_n = risk_fn(r_n.returns, r_n.bills, with_dd_se=False)
    # Exclude UK dividend tax when a variant goes short (matches harness._excess).
    tax = (
        dividend_tax.total("uk", r_n.trades, r_n.dividends)
        - dividend_tax.total("uk", spy_run.trades, spy_run.dividends)
        if not r_n.short
        else 0.0
    )
    return {
        "experiment": "waterfall",
        "name": v.name,
        "cap": v.cap,
        "gross_ann": s_g["ann_ret"],
        "gross_sr_ex": s_g["excess_sharpe_ann"],
        "trade_ann": s_t["ann_ret"],
        "trade_sr_ex": s_t["excess_sharpe_ann"],
        "net_ann": s_n["ann_ret"],
        "net_sr_ex": s_n["excess_sharpe_ann"],
        "trade_drag_ann": s_g["ann_ret"] - s_t["ann_ret"],
        "margin_drag_ann": s_t["ann_ret"] - s_n["ann_ret"],
        "tax_extra_ann": (tax / harness.CAPITAL) / (len(r_n.returns) / ANN_DAYS),
    }


def run_waterfall(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    m: Market,
    spy_run: Run,
    strat_fn: Callable[[str, float], Strategy],
    risk_fn: Callable[..., dict[str, float]],
) -> list[dict[str, Any]]:
    """Decompose friction drag (gross -> spread/fee -> margin -> tax) on key SPY variants.

    Args:
        reg: Loaded registry.
        recs: Stored SPY and DTB3 lines.
        m: Shared SPY Market.
        spy_run: Buy-and-hold SPY run.
        strat_fn: Builder for one SPY Strategy unit.
        risk_fn: Risk-metrics helper.

    Returns:
        Waterfall result rows.
    """
    rows: list[dict[str, Any]] = []
    bill_lines = recs[cash.RISK_FREE]
    zero_m = replace(m, spreads={"SPY": {}})
    free_v: CostModel = replace(IBKR, fee=lambda *_a: 0.0, margin_spread=0.0, borrow_fee=0.0)
    trade_v: CostModel = replace(IBKR, margin_spread=0.0)
    by_name = {v.name: v for v in vm.VARIANTS}
    # Step from gross (bill funding only) to trade costs to full IBKR margin spread.
    for name in WATERFALL_NAMES:
        v = by_name[name]
        pol = harness.strategy_policy(
            reg, strat_fn(v.name, v.cap), recs, vm.make_targets(v, bill_lines)
        )
        r_g = simulate(zero_m, pol, free_v, harness.CAPITAL, "monthly")
        r_t = simulate(m, pol, trade_v, harness.CAPITAL, "monthly")
        r_n = simulate(m, pol, IBKR, harness.CAPITAL, "monthly")
        rows.append(_waterfall_row(v, r_g, r_t, r_n, spy_run, risk_fn))
    return rows


def run_margin_grid(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    m: Market,
    strat_fn: Callable[[str, float], Strategy],
    risk_fn: Callable[..., dict[str, float]],
) -> list[dict[str, Any]]:
    """Measure return, excess Sharpe, Sortino and drawdown across margin spreads.

    Args:
        reg: Loaded registry.
        recs: Stored SPY and DTB3 lines.
        m: Shared SPY Market.
        strat_fn: Builder for one SPY Strategy unit.
        risk_fn: Risk-metrics helper.

    Returns:
        Margin-grid result rows.
    """
    rows: list[dict[str, Any]] = []
    bill_lines = recs[cash.RISK_FREE]
    by_name = {v.name: v for v in vm.VARIANTS}
    # Sweep financing spread from 0 to 500 bps while holding spreads and fees fixed.
    for name in MARGIN_NAMES:
        v = by_name[name]
        pol = harness.strategy_policy(
            reg, strat_fn(v.name, v.cap), recs, vm.make_targets(v, bill_lines)
        )
        for bps in MARGIN_GRID_BPS:
            run = simulate(
                m, pol, replace(IBKR, margin_spread=bps / 10_000.0), harness.CAPITAL, "monthly"
            )
            rm = risk_fn(run.returns, run.bills, with_dd_se=False)
            rows.append(
                {
                    "experiment": "margin_grid",
                    "name": name,
                    "margin_bps": bps,
                    "ann_ret": rm["ann_ret"],
                    "excess_sharpe_ann": rm["excess_sharpe_ann"],
                    "sortino_ann": rm["sortino_ann"],
                    "max_dd": rm["max_dd"],
                }
            )
    return rows


def run_crises(runs: dict[str, Run], spy_run: Run) -> list[dict[str, Any]]:
    """Measure crisis-window cumulative returns and drawdowns across major market shocks.

    Args:
        runs: Variant name to IBKR net Run.
        spy_run: Buy-and-hold SPY run.

    Returns:
        Crisis result rows for SPY buy-and-hold and selected variants.
    """
    rows: list[dict[str, Any]] = []
    series = {"spy-buy-and-hold": spy_run, **{k: runs[k] for k in WATERFALL_NAMES}}
    # Slice exact date ranges so every variant faces the same shock trading days.
    for slug, label, start_s, end_s in CRISES:
        for name, run in series.items():
            idx = [i for i, t in enumerate(run.times) if start_s <= t[:10] <= end_s]
            rets: Sequence[float] = [run.returns[i] for i in idx]
            ws = [abs(run.held[i].get("SPY", 0.0)) for i in idx]
            rows.append(
                {
                    "experiment": "crisis",
                    "crisis": slug,
                    "label": label,
                    "name": name,
                    "days": len(rets),
                    "cum_ret": math.prod(1.0 + r for r in rets) - 1.0,
                    "max_dd": metrics.max_drawdown(rets),
                    "mean_gross": statistics.fmean(ws),
                }
            )
    return rows
