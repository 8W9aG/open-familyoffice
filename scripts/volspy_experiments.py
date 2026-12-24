"""Run all empirical experiments for the volatility-managed SPY paper (#605).

Reads SPY, DTB3, ff3.Mkt-RF and ff3.RF from a local scratch store.
Writes derived result rows to ``papers/volatility-managed-spy/results.jsonl``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
import tempfile
import time
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import volspy_diagnostics as vd  # noqa: E402
import volspy_french as vf  # noqa: E402
import volspy_model as vm  # noqa: E402

from open_familyoffice import units, withholding
from open_familyoffice.costs import cash, dividend_tax
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.data.markets import fetchers  # noqa: E402
from open_familyoffice.evaluation import harness, verdict  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run, Settings, evaluate, simulate  # noqa: E402
from open_familyoffice.evaluation.stats import metrics, overfitting, selection
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source, Strategy  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "volatility-managed-spy" / "results.jsonl"
DEFAULT_STORE = Path(tempfile.gettempdir()) / "ofo-volspy"
ANN_DAYS = 252.0
IBKR = VENUES["ibkr-us-stocks"]


def _spy_strategy(name: str, cap: float, benchmark: str | None = None) -> Strategy:
    """Build an in-memory Strategy unit for one SPY variant.

    Args:
        name: Variant slug.
        cap: Declared gross exposure cap (at least 1).
        benchmark: Optional named benchmark (``None`` for SPY buy-and-hold, or ``"cash"``).

    Returns:
        Strategy unit wired to SPY on a monthly horizon.
    """
    return Strategy(
        id=name,
        name=name,
        description=f"Pre-registered #605 variant {name}",
        horizon="monthly",
        status="prelive",
        tickers=("SPY",),
        datasets=(),
        benchmark=benchmark,
        leverage=cap,
    )


def _risk_metrics(
    returns: Sequence[float], bills: Sequence[float], *, with_dd_se: bool = True
) -> dict[str, float]:
    """Annualised return, volatility, Sharpe, Sortino (HAC SE) and max drawdown (bootstrap SE).

    Args:
        returns: Daily period returns.
        bills: Daily bill returns on the same periods.
        with_dd_se: Whether to compute circular-block bootstrap SE for max drawdown.

    Returns:
        Dictionary of annualised return, volatility, ratios and standard errors.
    """
    n = len(returns)
    total = math.prod(1.0 + r for r in returns) - 1.0
    ann_ret = (1.0 + total) ** (ANN_DAYS / n) - 1.0
    ann_vol = statistics.stdev(returns) * math.sqrt(ANN_DAYS)
    sr_est = metrics.sharpe(returns)
    sr_ex = cash.excess_sharpe(returns, bills)
    sort_est = metrics.sortino(returns)
    # Circular-block bootstrap captures serial dependence in drawdown intervals.
    if with_dd_se:
        dd_est = metrics.bootstrapped(metrics.max_drawdown, returns, block=21, reps=300, seed=0)
        max_dd, max_dd_se = dd_est.value, dd_est.se or 0.0
    else:
        max_dd, max_dd_se = metrics.max_drawdown(returns), 0.0
    scale = math.sqrt(ANN_DAYS)
    return {
        "ann_ret": ann_ret,
        "ann_vol": ann_vol,
        "sharpe_ann": sr_est.value * scale,
        "sharpe_se_ann": (sr_est.se or 0.0) * scale,
        "excess_sharpe_ann": sr_ex.value * scale,
        "excess_sharpe_se_ann": (sr_ex.se or 0.0) * scale,
        "sortino_ann": sort_est.value * scale,
        "sortino_se_ann": (sort_est.se or 0.0) * scale,
        "max_dd": max_dd,
        "max_dd_se": max_dd_se,
    }


def _weight_stats(held: Sequence[dict[str, float]]) -> dict[str, float]:
    """Distribution of daily SPY weights and monthly rebalance turnover.

    Args:
        held: Daily held weight mappings from ``Run.held``.

    Returns:
        Median, 90th, 99th, max and mean absolute weight, share above 1 and monthly turnover.
    """
    ws = np.array([abs(h.get("SPY", 0.0)) for h in held], dtype=float)
    signed = np.array([h.get("SPY", 0.0) for h in held], dtype=float)
    dw = np.abs(np.diff(signed))
    return {
        "w_p50": float(np.percentile(ws, 50)),
        "w_p90": float(np.percentile(ws, 90)),
        "w_p99": float(np.percentile(ws, 99)),
        "w_max": float(ws.max()),
        "mean_gross": float(ws.mean()),
        "share_levered": float(np.mean(ws > 1.0)),
        "monthly_turnover": float(dw.sum() / (len(ws) / 21.0)),
    }


def _build_market(
    reg: units.Registry, recs: dict[Source, list[dict[str, Any]]], at: datetime
) -> Market:
    """Build the SPY harness Market object once for reuse across sensitivity runs.

    Args:
        reg: Loaded registry.
        recs: Stored daily SPY and DTB3 lines.
        at: Evaluation timestamp.

    Returns:
        Harness Market with net UK dividends and DTB3 bill returns.
    """
    spy_src = reg.tickers["SPY"].sources[0]
    m = harness.market(
        {"SPY": recs[spy_src]},
        at,
        {"SPY": fetchers.BACKFILL.get(spy_src.dataset)},
        {"SPY": reg.tickers["SPY"].spread},
    )
    return replace(
        m,
        dividends=dividend_tax.net_dividends(m.dividends, {"SPY": withholding.US}, "uk"),
        cash=cash.bill_returns(recs[cash.RISK_FREE], m.times),
        dividend_sources={"SPY": withholding.US},
    )


def _exposure_matched(spy_run: Run, mean_gross: float) -> dict[str, float]:
    """Compare a variant against holding SPY at its own mean gross exposure plus bills.

    Args:
        spy_run: Buy-and-hold SPY run on the same dates.
        mean_gross: The variant's mean gross exposure.

    Returns:
        Annualised return, excess Sharpe and max drawdown of the exposure-matched mix.
    """
    rets = [
        mean_gross * r + (1.0 - mean_gross) * b
        for r, b in zip(spy_run.returns, spy_run.bills, strict=True)
    ]
    return _risk_metrics(rets, spy_run.bills, with_dd_se=False)


def _cash_verdict(
    variant: vm.Variant, run: Run, cash_run: Run, at: datetime, settings: Settings
) -> Any:
    """Judge one run against the cash benchmark under protocol v5.

    Args:
        variant: Variant specification.
        run: Variant's IBKR net run.
        cash_run: Cash benchmark run on identical dates.
        at: Evaluation timestamp.
        settings: Harness settings.

    Returns:
        Verdict Evaluation against cash.
    """
    ex_cash = harness._excess(run, cash_run, settings)
    # Apply the same protocol v5 verdict rules against Treasury bills instead of SPY.
    return verdict.judge(
        verdict.Case(
            "strategies",
            variant.name,
            at.isoformat(),
            run.times[0],
            run.times[-1],
            [list(run.returns)],
            0,
            0.0,
            cash_run.returns,
            ex_cash,
            True,
            seed=settings.seed,
            lags=5,
            block=5,
            exposure=verdict.mean_gross(run.held),
            cash_benchmark=True,
        )
    )


def _variant_row(
    idx: int,
    variant: vm.Variant,
    run: Run,
    spy_run: Run,
    ev_bh: Any,
    ev_cash: Any,
    family: tuple[float, float, list[int], list[int]],
) -> dict[str, Any]:
    """Assemble one ``spy_variant`` row with risk metrics, deflation and tax delta.

    Args:
        idx: Trial index within ``VARIANTS``.
        variant: Variant specification.
        run: Variant's IBKR net run.
        spy_run: SPY buy-and-hold run.
        ev_bh: Evaluation against SPY buy-and-hold.
        ev_cash: Evaluation against cash.
        family: ``(var_sr, pbo_val, stepm_bh, stepm_cash)`` across all 12 trials.

    Returns:
        Serializable dictionary for ``results.jsonl``.
    """
    var_sr, pbo_val, stepm_bh, stepm_cash = family
    rm = _risk_metrics(run.returns, run.bills)
    ws = _weight_stats(run.held)
    em = _exposure_matched(spy_run, ws["mean_gross"])
    years = len(run.returns) / ANN_DAYS
    tax_extra = (
        dividend_tax.total("uk", run.trades, run.dividends)
        - dividend_tax.total("uk", spy_run.trades, spy_run.dividends)
        if not run.short
        else 0.0
    )
    # Record both single-trial and 12-trial deflated ratios alongside exposure-matched SPY.
    return {
        "experiment": "spy_variant",
        "name": variant.name,
        "kind": variant.kind,
        "cap": variant.cap,
        "verdict_bh": ev_bh.verdict,
        "verdict_cash": ev_cash.verdict,
        "dsr_single": ev_bh.metrics["dsr"].value,
        "dsr_family12": metrics.dsr(run.returns, len(vm.VARIANTS), var_sr),
        "stepm_bh_12": idx in stepm_bh,
        "stepm_cash_12": idx in stepm_cash,
        "pbo_family12": pbo_val,
        "costs_pct": run.costs / harness.CAPITAL,
        "financing_pct": run.financing / harness.CAPITAL,
        "financing_ann": (run.financing / harness.CAPITAL) / years,
        "tax_extra_ann": (tax_extra / harness.CAPITAL) / years,
        "excess_bh_ann": (statistics.fmean(run.returns) - statistics.fmean(spy_run.returns))
        * ANN_DAYS,
        "excess_em_ann": rm["ann_ret"] - em["ann_ret"],
        "em_sharpe_ann": em["excess_sharpe_ann"],
        "short": run.short,
        **rm,
        **ws,
    }


def _deflate_family(
    runs: dict[str, Run], spy_run: Run, evals_bh: dict[str, Any]
) -> tuple[tuple[float, float, list[int], list[int]], dict[str, Any]]:
    """Compute family-level PBO, StepM and Sharpe variance across all 12 SPY variants.

    Args:
        runs: Variant name to IBKR net Run.
        spy_run: Buy-and-hold SPY run.
        evals_bh: Variant name to buy-and-hold Evaluation.

    Returns:
        Tuple of ``(var_sr, pbo_val, stepm_bh, stepm_cash)`` and the ``family_summary`` row.
    """
    matrix = [list(runs[v.name].returns) for v in vm.VARIANTS]
    var_sr = statistics.variance([metrics.sharpe_ratio(r) or 0.0 for r in matrix])
    # Deflate across all 12 pre-registered variants using CSCV PBO and Romano-Wolf StepM.
    t0 = time.perf_counter()
    pbo_res = overfitting.pbo(matrix, s=16)
    pbo_sec = time.perf_counter() - t0
    stepm_bh = selection.stepm(matrix, list(spy_run.returns), 0.1, 5, 5, reps=1000, seed=0)
    stepm_cash = selection.stepm(matrix, list(spy_run.bills), 0.1, 5, 5, reps=1000, seed=0)
    summary = {
        "experiment": "family_summary",
        "trials": len(vm.VARIANTS),
        "sharpe_variance_daily": var_sr,
        "pbo": pbo_res.pbo,
        "pbo_seconds": pbo_sec,
        "stepm_bh_rejected": [vm.VARIANTS[i].name for i in stepm_bh],
        "stepm_cash_rejected": [vm.VARIANTS[i].name for i in stepm_cash],
        "best_dsr_single": max(evals_bh[v.name].metrics["dsr"].value for v in vm.VARIANTS),
        "best_dsr_family12": max(
            metrics.dsr(runs[v.name].returns, len(vm.VARIANTS), var_sr) for v in vm.VARIANTS
        ),
    }
    return (var_sr, pbo_res.pbo, stepm_bh, stepm_cash), summary


def _run_spy_variants(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    m: Market,
    at: datetime,
) -> tuple[list[dict[str, Any]], dict[str, Run], Run]:
    """Run all 12 pre-registered SPY variants through the harness and deflate the family.

    Args:
        reg: Loaded registry.
        recs: Stored SPY and DTB3 lines.
        m: Shared SPY Market.
        at: Evaluation timestamp.

    Returns:
        Result rows, map of variant name to IBKR net Run, and the SPY buy-and-hold Run.
    """
    settings = Settings(IBKR, "uk", capital=harness.CAPITAL, seed=0)
    bill_lines = recs[cash.RISK_FREE]
    spy_run = simulate(m, lambda _n, _w: {"SPY": 1.0}, IBKR, harness.CAPITAL, "monthly")
    cash_run = simulate(m, lambda _n, _w: {}, IBKR, harness.CAPITAL, "monthly")
    rows: list[dict[str, Any]] = [
        {
            "experiment": "spy_bh",
            "name": "spy-buy-and-hold",
            "start": spy_run.times[0][:10],
            "end": spy_run.times[-1][:10],
            "periods": len(spy_run.returns),
            **_risk_metrics(spy_run.returns, spy_run.bills),
            **_weight_stats(spy_run.held),
        }
    ]
    runs, evals_bh, evals_cash = {}, {}, {}
    # Evaluate every variant in the pre-registered 12-trial family under IBKR costs.
    for variant in vm.VARIANTS:
        strat = _spy_strategy(variant.name, variant.cap, None)
        tgt = vm.make_targets(variant, bill_lines)
        pol = harness.strategy_policy(reg, strat, recs, tgt, settings.feed)
        runs[variant.name] = simulate(m, pol, IBKR, harness.CAPITAL, "monthly")
        evals_bh[variant.name] = evaluate(reg, recs, strat, tgt, at, settings)
        evals_cash[variant.name] = _cash_verdict(
            variant, runs[variant.name], cash_run, at, settings
        )
    fam, summary = _deflate_family(runs, spy_run, evals_bh)
    for i, v in enumerate(vm.VARIANTS):
        rows.append(
            _variant_row(i, v, runs[v.name], spy_run, evals_bh[v.name], evals_cash[v.name], fam)
        )
    rows.append(summary)
    return rows, runs, spy_run


def run_all(store_root: Path = DEFAULT_STORE, out_path: Path = OUT) -> list[dict[str, Any]]:
    """Run all #605 experiments and write ``results.jsonl``.

    Args:
        store_root: Local scratch store holding SPY, DTB3 and ff3 daily series.
        out_path: Output JSONL file path.

    Returns:
        Every generated result row.
    """
    reg = units.load()
    store = Store(store_root)
    spy_src = reg.tickers["SPY"].sources[0]
    recs = {
        spy_src: store.records(spy_src, "daily"),
        cash.RISK_FREE: store.records(cash.RISK_FREE, "daily"),
    }
    at = max(datetime.fromisoformat(r["seen_at"]) for r in recs[spy_src]).astimezone(UTC)
    # Build the SPY market once, then run variants, diagnostics and the 1926-2026 replication.
    m = _build_market(reg, recs, at)
    spy_rows, runs, spy_run = _run_spy_variants(reg, recs, m, at)
    all_rows = (
        spy_rows
        + vd.run_waterfall(reg, recs, m, spy_run, _spy_strategy, _risk_metrics)
        + vd.run_margin_grid(reg, recs, m, _spy_strategy, _risk_metrics)
        + vd.run_crises(runs, spy_run)
        + vf.run_french_experiments(
            store.records(Source("french-library", "ff3.Mkt-RF"), "daily"),
            store.records(Source("french-library", "ff3.RF"), "daily"),
        )
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(json.dumps(r) + "\n" for r in all_rows), encoding="utf-8")
    return all_rows


if __name__ == "__main__":
    written = run_all()
    print(f"Wrote {len(written)} rows to {OUT}")
