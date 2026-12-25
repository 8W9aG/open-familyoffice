"""Run all empirical experiments for the time-series momentum paper (#652).

Reads the 12 free instruments, FRED DTB3 and AQR's TSMOM workbook from a local
scratch store. Writes derived rows to ``papers/time-series-momentum/results.jsonl``.
"""

from __future__ import annotations

import json
import statistics
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tsmom_aqr as ta  # noqa: E402
import tsmom_diagnostics as td  # noqa: E402
import tsmom_model as tm  # noqa: E402

from open_familyoffice import units, withholding
from open_familyoffice.costs import cash, dividend_tax, futures
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.data.markets import fetchers  # noqa: E402
from open_familyoffice.evaluation import harness  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run, Settings, evaluate, simulate  # noqa: E402
from open_familyoffice.evaluation.stats import metrics, overfitting, selection
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source, Strategy  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "time-series-momentum" / "results.jsonl"
DEFAULT_STORE = Path(tempfile.gettempdir()) / "ofo-tsmom"
ANN_DAYS = 252.0
IBKR_STOCKS = VENUES["ibkr-us-stocks"]
ACTIVE_START = "1994-02-01"  # first month after SPY has 12 months of history


def _strategy(v: tm.Variant) -> Strategy:
    """Build an in-memory Strategy unit for one TSMOM variant.

    Args:
        v: Pre-registered variant specification.

    Returns:
        Strategy configured with ``benchmark: cash`` and its declared gross cap.
    """
    return Strategy(
        id=v.name,
        name=v.name,
        description=f"Pre-registered #652 variant {v.name}",
        horizon="monthly",
        status="prelive",
        tickers=v.tickers,
        datasets=(),
        benchmark="cash",
        leverage=v.cap,
    )


_risk_metrics = tm.risk_metrics
_exposure_stats = tm.exposure_stats


def _build_market(
    reg: units.Registry,
    recs: Mapping[Source, list[dict[str, Any]]],
    tickers: Sequence[str],
    at: datetime,
) -> Market:
    """Build a harness Market with UK net dividends, DTB3 bills and futures rolls.

    Args:
        reg: Loaded registry.
        recs: Stored daily records for all tickers and DTB3.
        tickers: Ticker subset for this Market.
        at: Evaluation timestamp.
    """
    firsts = {t: reg.tickers[t].sources[0] for t in tickers}
    delays = {t: fetchers.BACKFILL.get(s.dataset) for t, s in firsts.items()}
    quotes = {t: reg.tickers[t].spread for t in tickers}
    m = harness.market({t: recs[s] for t, s in firsts.items()}, at, delays, quotes)
    sources = {t: withholding.source_of(reg.tickers[t]) for t in tickers}
    m = replace(
        m,
        dividends=dividend_tax.net_dividends(m.dividends, sources, "uk"),
        cash=cash.bill_returns(recs[cash.RISK_FREE], m.times),
        dividend_sources=sources,
    )
    return futures.priced(m, {t: reg.tickers[t].contract for t in tickers})


def _deflate_common(
    runs: Mapping[str, Run],
    spy_run: Run,
    start_date: str,
    label: str,
    names: Sequence[str],
) -> tuple[dict[str, float], dict[str, Any]]:
    """Compute DSR, 12,870-split CSCV PBO and StepM on a common date window.

    Args:
        runs: Variant name to IBKR net Run.
        spy_run: SPY buy-and-hold Run.
        start_date: Inclusive ISO date for common alignment.
        label: Window tag (``balanced12`` or ``full10``).
        names: Variant names included in this trial family.

    Returns:
        Tuple of ``(dsr_by_name, family_summary_row)``.
    """
    sliced = {n: td._slice_after(runs[n], start_date) for n in names}
    shared = sorted(set.intersection(*(set(r.times) for r in sliced.values())))
    spy_idx = {t: i for i, t in enumerate(spy_run.times)}
    shared = [t for t in shared if t in spy_idx]
    matrix: list[list[float]] = []
    for n in names:
        idx = {t: i for i, t in enumerate(sliced[n].times)}
        matrix.append([sliced[n].returns[idx[t]] for t in shared])
    bills = [spy_run.bills[spy_idx[t]] for t in shared]
    spy_r = [spy_run.returns[spy_idx[t]] for t in shared]
    tsh_pos = names.index("tsh-12-full")
    tsh_r = matrix[tsh_pos]
    var_sr = statistics.variance([metrics.sharpe_ratio(r) or 0.0 for r in matrix])
    # Deflate across all pre-registered trials using CSCV PBO and Romano-Wolf StepM.
    t0 = time.perf_counter()
    pbo_res = overfitting.pbo(matrix, s=16)
    pbo_sec = time.perf_counter() - t0
    sm_cash = selection.stepm(matrix, bills, 0.1, 5, 5, reps=1000, seed=0)
    non_tsh = [i for i, n in enumerate(names) if n != "tsh-12-full"]
    sm_tsh_sub = selection.stepm([matrix[i] for i in non_tsh], tsh_r, 0.1, 5, 5, reps=1000, seed=0)
    sm_tsh = [non_tsh[i] for i in sm_tsh_sub]
    sm_spy = selection.stepm(matrix, spy_r, 0.1, 5, 5, reps=1000, seed=0)
    dsr_map = {n: metrics.dsr(matrix[i], len(names), var_sr) for i, n in enumerate(names)}
    summary = {
        "experiment": "family_summary",
        "window": label,
        "start": shared[0][:10],
        "end": shared[-1][:10],
        "periods": len(shared),
        "trials": len(names),
        "sharpe_variance_daily": var_sr,
        "pbo": pbo_res.pbo,
        "pbo_seconds": pbo_sec,
        "stepm_cash_rejected": [names[i] for i in sm_cash],
        "stepm_tsh_rejected": [names[i] for i in sm_tsh],
        "stepm_spy_rejected": [names[i] for i in sm_spy],
        "best_dsr": max(dsr_map.values()),
    }
    return dsr_map, summary


def _passive_vol_run(
    reg: units.Registry, recs: Mapping[Source, list[dict[str, Any]]], m_all: Market
) -> Run:
    """Run Moskowitz et al.'s passive equal-volatility long benchmark.

    Args:
        reg: Loaded registry.
        recs: Stored daily records.
        m_all: Full 12-ticker Market.
    """
    pvol_strat = Strategy(
        id="passive-vol-long",
        name="passive-vol-long",
        description="MOP passive equal-vol long benchmark",
        horizon="monthly",
        status="prelive",
        tickers=tm.ALL_TICKERS,
        datasets=(),
        benchmark="cash",
        leverage=10.0,
    )
    pvol_pol = harness.strategy_policy(
        reg, pvol_strat, recs, tm.make_passive_vol_targets(tm.ALL_TICKERS, 10.0)
    )
    return simulate(m_all, pvol_pol, IBKR_STOCKS, harness.CAPITAL, "monthly")


def _run_benchmarks(
    reg: units.Registry,
    recs: Mapping[Source, list[dict[str, Any]]],
    m_all: Market,
    at: datetime,
) -> tuple[list[dict[str, Any]], Run, Run]:
    """Run SPY, 60/40 SPY/TLT, passive 1/N and MOP passive equal-vol benchmarks.

    Args:
        reg: Loaded registry.
        recs: Stored daily records.
        m_all: Full 12-ticker Market.
        at: Evaluation timestamp.
    """
    m_spy = _build_market(reg, recs, ("SPY",), at)
    m_6040 = _build_market(reg, recs, ("SPY", "TLT"), at)
    spy_run = simulate(m_spy, lambda _n, _w: {"SPY": 1.0}, IBKR_STOCKS, harness.CAPITAL, "monthly")
    p6040_run = simulate(
        m_6040, lambda _n, _w: {"SPY": 0.6, "TLT": 0.4}, IBKR_STOCKS, harness.CAPITAL, "monthly"
    )
    ew_pol = lambda now, _w: {  # noqa: E731
        t: 1.0 / len(act)
        for act in [[k for k in tm.ALL_TICKERS if now in m_all.closes[k]]]
        if act
        for t in act
    }
    ew_long = simulate(m_all, ew_pol, IBKR_STOCKS, harness.CAPITAL, "monthly")
    pvol_run = _passive_vol_run(reg, recs, m_all)
    specs = (
        ("spy-bh-full", spy_run, ACTIVE_START),
        ("spy-bh-balanced", spy_run, tm.BALANCED_START),
        ("60-40-full", p6040_run, "2002-08-01"),
        ("60-40-balanced", p6040_run, tm.BALANCED_START),
        ("passive-1n-full", ew_long, ACTIVE_START),
        ("passive-vol-long-full", pvol_run, ACTIVE_START),
        ("passive-vol-long-balanced", pvol_run, tm.BALANCED_START),
    )
    rows = [
        {
            "experiment": "benchmark",
            "name": name,
            "start": sl.times[0][:10],
            "end": sl.times[-1][:10],
            "periods": len(sl.returns),
            **_risk_metrics(sl.returns, sl.bills),
            **_exposure_stats(sl.held),
        }
        for name, run, s_date in specs
        for sl in (td._slice_after(run, s_date),)
    ]
    return rows, spy_run, p6040_run


def _run_class_sleeves(
    reg: units.Registry,
    recs: Mapping[Source, list[dict[str, Any]]],
    rf_by_day: Mapping[str, float],
    at: datetime,
) -> dict[str, Run]:
    """Run asset-class TSMOM sleeves (EQ, FI, FX) for AQR sub-factor comparison.

    Args:
        reg: Loaded registry.
        recs: Stored daily records.
        rf_by_day: Daily decimal risk-free rates.
        at: Evaluation timestamp.
    """
    out: dict[str, Run] = {}
    for cls_name in ("EQ", "FI", "FX"):
        tickers = tm.ASSET_CLASSES[cls_name]
        v = tm.Variant(f"class-{cls_name}", tickers, "tsmom12", 10.0)
        m = _build_market(reg, recs, tickers, at)
        pol = harness.strategy_policy(reg, _strategy(v), recs, tm.make_targets(v, rf_by_day))
        out[v.name] = simulate(m, pol, IBKR_STOCKS, harness.CAPITAL, "monthly")
    return out


def _run_variants_and_markets(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    rf_by_day: Mapping[str, float],
    at: datetime,
) -> tuple[dict[str, Market], dict[str, Run], dict[str, Any], Run]:
    """Build shared Markets, evaluate all 12 variants and check 4-futures on stocks venue.

    Args:
        reg: Loaded registry.
        recs: Stored daily records.
        rf_by_day: Daily decimal risk-free rates.
        at: Evaluation timestamp.
    """
    m_cache: dict[tuple[str, ...], Market] = {}
    for v in tm.VARIANTS:
        if v.tickers not in m_cache:
            m_cache[v.tickers] = _build_market(reg, recs, v.tickers, at)
    markets = {v.name: m_cache[v.tickers] for v in tm.VARIANTS}
    runs: dict[str, Run] = {}
    evals: dict[str, Any] = {}
    # Run each pre-registered trial through simulate and protocol v5 evaluate.
    for v in tm.VARIANTS:
        strat, tgt, venue = _strategy(v), tm.make_targets(v, rf_by_day), VENUES[v.venue]
        pol = harness.strategy_policy(reg, strat, recs, tgt)
        runs[v.name] = simulate(markets[v.name], pol, venue, harness.CAPITAL, "monthly")
        evals[v.name] = evaluate(
            reg, recs, strat, tgt, at, Settings(venue, "uk", capital=harness.CAPITAL, seed=0)
        )
    v4 = next(v for v in tm.VARIANTS if v.name == "tsmom-4-futures")
    r4_stocks = simulate(
        markets["tsmom-4-futures"],
        harness.strategy_policy(reg, _strategy(v4), recs, tm.make_targets(v4, rf_by_day)),
        IBKR_STOCKS,
        harness.CAPITAL,
        "monthly",
    )
    return markets, runs, evals, r4_stocks


def _run_all_diagnostics(
    reg: units.Registry,
    recs: dict[Source, list[dict[str, Any]]],
    markets: Mapping[str, Market],
    runs: Mapping[str, Run],
    spy_run: Run,
    p6040_run: Run,
    rf_by_day: Mapping[str, float],
    store_root: Path,
    at: datetime,
) -> list[dict[str, Any]]:
    """Run waterfall, margin grid, crises, asset tests, pool scores and AQR checks.

    Args:
        reg: Loaded registry.
        recs: Stored daily records.
        markets: Prebuilt Market per variant.
        runs: Variant IBKR-net Runs.
        spy_run: Buy-and-hold SPY Run.
        p6040_run: Monthly 60/40 SPY/TLT Run.
        rf_by_day: Daily decimal risk-free rates.
        store_root: Local scratch store root.
        at: Evaluation timestamp.
    """
    m_all, v12 = markets["tsmom-12-full"], tm.VARIANTS[0]
    pol12 = harness.strategy_policy(reg, _strategy(v12), recs, tm.make_targets(v12, rf_by_day))
    gross_12 = simulate(
        td._gross_market(m_all), pol12, td._zero_venue(), harness.CAPITAL, "monthly"
    )
    class_runs = _run_class_sleeves(reg, recs, rf_by_day, at)
    spy_act = td._slice_after(spy_run, ACTIVE_START)
    p60_act = td._slice_after(p6040_run, "2002-08-01")
    return (
        td.run_waterfall(reg, recs, markets, rf_by_day, _strategy, _risk_metrics)
        + td.run_margin_grid(reg, recs, markets, rf_by_day, _strategy, _risk_metrics)
        + td.run_crises_and_overlays(runs, spy_act, p60_act, _risk_metrics)
        + ta.run_asset_predictability(m_all, rf_by_day)
        + ta.run_pool_scores(runs, spy_act, p60_act)
        + ta.run_aqr_comparison(store_root / "aqr-tsmom.xlsx", {**runs, **class_runs}, gross_12)
    )


def run_all(store_root: Path = DEFAULT_STORE, out_path: Path = OUT) -> list[dict[str, Any]]:
    """Run all #652 experiments and write ``results.jsonl``.

    Args:
        store_root: Local scratch store holding all 12 tickers, DTB3 and AQR xlsx.
        out_path: Output JSONL file path.
    """
    reg, store = units.load(), Store(store_root)
    # Read all 12 daily price series and DTB3 from the local scratch store.
    recs: dict[Source, list[dict[str, Any]]] = {
        reg.tickers[t].sources[0]: store.records(reg.tickers[t].sources[0], "daily")
        for t in tm.ALL_TICKERS
    }
    recs[cash.RISK_FREE] = store.records(cash.RISK_FREE, "daily")
    rf_by_day = tm.daily_rf_map(recs[cash.RISK_FREE])
    spy_recs = recs[reg.tickers["SPY"].sources[0]]
    at = max(datetime.fromisoformat(r["seen_at"]) for r in spy_recs).astimezone(UTC)
    markets, runs, evals, r4_stocks = _run_variants_and_markets(reg, recs, rf_by_day, at)
    bench_rows, spy_run, p6040_run = _run_benchmarks(reg, recs, markets["tsmom-12-full"], at)
    all_names = [v.name for v in tm.VARIANTS]
    full_names = [n for n in all_names if n not in ("tsmom-4-futures", "tsmom-12-balanced")]
    dsr_bal, fam_bal = _deflate_common(runs, spy_run, tm.BALANCED_START, "balanced12", all_names)
    dsr_full, fam_full = _deflate_common(runs, spy_run, ACTIVE_START, "full10", full_names)
    all_rows = (
        bench_rows
        + _build_variant_rows(runs, evals, dsr_bal, dsr_full, r4_stocks)
        + [fam_bal, fam_full]
        + _run_all_diagnostics(
            reg, recs, markets, runs, spy_run, p6040_run, rf_by_day, store_root, at
        )
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(json.dumps(r) + "\n" for r in all_rows), encoding="utf-8")
    return all_rows


def _one_variant_row(
    v: tm.Variant,
    run: Run,
    ev: Any,
    dsr_bal: float,
    dsr_full: float | None,
) -> dict[str, Any]:
    """Build one serialized ``variant`` row for ``results.jsonl``.

    Args:
        v: Variant specification.
        run: Variant IBKR-net Run.
        ev: Harness Evaluation against cash.
        dsr_bal: 12-trial balanced deflated Sharpe ratio.
        dsr_full: 10-trial full-period deflated Sharpe ratio, or None.
    """
    start = v.start_date or ("2001-09-01" if v.name == "tsmom-4-futures" else ACTIVE_START)
    # Slice each variant to its active start date before computing risk and exposure stats.
    sl = td._slice_after(run, start)
    rm, ex = _risk_metrics(sl.returns, sl.bills), _exposure_stats(sl.held)
    seg = td._segregated_returns(sl) if v.venue == "ibkr-us-stocks" else list(sl.returns)
    seg_rm = _risk_metrics(seg, sl.bills, with_dd_se=False)
    years = len(sl.returns) / ANN_DAYS
    return {
        "experiment": "variant",
        "name": v.name,
        "kind": v.kind,
        "n_tickers": len(v.tickers),
        "cap": v.cap,
        "venue": v.venue,
        "start": sl.times[0][:10],
        "end": sl.times[-1][:10],
        "periods": len(sl.returns),
        "verdict_cash": ev.verdict,
        "dsr_single": ev.metrics["dsr"].value,
        "dsr_bal12": dsr_bal,
        "dsr_full10": dsr_full,
        "costs_ann": (run.costs / harness.CAPITAL) / years,
        "financing_ann": (run.financing / harness.CAPITAL) / years,
        "seg_ann_ret": seg_rm["ann_ret"],
        "seg_excess_sharpe_ann": seg_rm["excess_sharpe_ann"],
        **rm,
        **ex,
    }


def _build_variant_rows(
    runs: Mapping[str, Run],
    evals: Mapping[str, Any],
    dsr_bal: Mapping[str, float],
    dsr_full: Mapping[str, float],
    r4_stocks: Run,
) -> list[dict[str, Any]]:
    """Assemble ``variant`` rows for all 12 trials plus the 4-futures stock-venue check.

    Args:
        runs: Mapping from variant name to IBKR-net Run.
        evals: Mapping from variant name to harness Evaluation.
        dsr_bal: 12-trial balanced DSR values.
        dsr_full: 10-trial full-period DSR values.
        r4_stocks: Four-futures Run simulated on ``ibkr-us-stocks``.
    """
    sl4 = td._slice_after(r4_stocks, "2001-09-01")
    return [
        *(
            _one_variant_row(v, runs[v.name], evals[v.name], dsr_bal[v.name], dsr_full.get(v.name))
            for v in tm.VARIANTS
        ),
        {
            "experiment": "futures_venue_check",
            "name": "tsmom-4-futures-stocks-venue",
            "venue": "ibkr-us-stocks",
            "start": sl4.times[0][:10],
            "end": sl4.times[-1][:10],
            "periods": len(sl4.returns),
            **_risk_metrics(sl4.returns, sl4.bills),
            **_exposure_stats(sl4.held),
        },
    ]


if __name__ == "__main__":
    written = run_all()
    print(f"Wrote {len(written)} rows to {OUT}")
