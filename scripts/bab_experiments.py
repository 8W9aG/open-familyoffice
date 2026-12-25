"""Run the Betting Against Beta (BAB) backtest experiments (#588).

Tests BAB and Novy-Marx and Velikov variants across five universes.
Runs on the harness, trial ledger and decision rule v5 (#961).

Raw price data stay in a scratch store outside the repository. Only derived
results are written to ``papers/betting-against-beta/results.jsonl``.

Usage::

    uv run python scripts/bab_experiments.py --store /tmp/ofo-bab-daily
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import statistics
import sys
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import bab_model as bm  # noqa: E402
import bab_trials as bt  # noqa: E402

from open_familyoffice import units, withholding  # noqa: E402
from open_familyoffice.costs import cash, dividend_tax  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.data.markets.actions import basis  # noqa: E402
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS  # noqa: E402
from open_familyoffice.evaluation import benchmarks, betas  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL, Market, Run, Settings, market, simulate  # noqa: E402
from open_familyoffice.evaluation.harness_checks import _excess  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

OUT = ROOT / "papers" / "betting-against-beta" / "results.jsonl"
END = datetime(2026, 9, 30, 23, 59, tzinfo=UTC)  # latest French library & AQR date

COUNTRIES = (
    "EWA",
    "EWC",
    "EWG",
    "EWH",
    "EWI",
    "EWJ",
    "EWL",
    "EWN",
    "EWP",
    "EWQ",
    "EWS",
    "EWU",
    "EWW",
    "EWY",
    "EWZ",
    "SPY",
)
SECTORS = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
TREASURIES = ("SHY", "IEI", "IEF", "TLH", "TLT")
BONDS_ALL = ("SHY", "IEI", "IEF", "TLH", "TLT", "LQD", "HYG")
COST_GRID = (
    (0.000, 0.000), (0.005, 0.002), (0.015, 0.002), (0.030, 0.002),
    (0.015, 0.005), (0.015, 0.010), (0.015, 0.020), (0.015, 0.050),
)  # fmt: skip


def sp100_tickers() -> tuple[str, ...]:
    """Read the 101 current S&P 100 tickers from ``registry/README.md``.

    Returns:
        Tuple of 101 ticker ids.
    """
    readme = (units.REGISTRY / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Universes", 1)[1].split("\n## ", 1)[0]
    return tuple(section.split("```text", 1)[1].split("```", 1)[0].split())


def pull_all(store: Store, tickers: Sequence[str]) -> None:
    """Fetch any missing daily Yahoo, FRED, French and AQR series into ``store``.

    Args:
        store: Scratch data store.
        tickers: All Yahoo ticker symbols required across universes.
    """
    wanted: list[tuple[Source, str]] = [
        (Source("french-library", "ff3.Mkt-RF"), "daily"),
        (Source("french-library", "ff3.RF"), "daily"),
        (Source("aqr-data-library", "bab.USA"), "monthly"),
        (cash.RISK_FREE, "daily"),
        (Source("fred", "VIXCLS"), "daily"),
        (Source("fred", "BAA10Y"), "daily"),
        *((Source("yahoo-finance", t), "daily") for t in dict.fromkeys(tickers)),
    ]
    missing = [(s, h) for s, h in wanted if not store.records(s, "daily")]
    if not missing:
        return

    # Fetch missing series concurrently to keep downloads fast.
    now = datetime.now(UTC)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for src, bars in pool.map(
            lambda item: (item[0], list(FETCHERS[item[0].dataset](item[0].symbol, item[1], None))),
            missing,
        ):
            if bars:
                store.record(src, bars, now, "daily")


def load_factor_series(store: Store, source: Source) -> list[tuple[date, float]]:
    """Load a numeric factor series as sorted ``(date, value)`` pairs up to :data:`END`.

    Args:
        store: Data store.
        source: Dataset and symbol.

    Returns:
        Sorted ``(date, value)`` pairs.
    """
    bars = basis(store.records(source, "daily"), END, BACKFILL.get(source.dataset))
    pairs = [
        (datetime.fromisoformat(b.time).date(), float(b.values["value"]))
        for b in bars
        if "value" in b.values
    ]
    return sorted(pairs)


def build_universe(
    store: Store,
    registry: units.Registry,
    tickers: Sequence[str],
    *,
    bond_market: bool = False,
    since: str = "1992-01-01",
) -> tuple[Market, dict[str, np.ndarray], np.ndarray, list[date]]:
    """Build a harness ``Market`` and aligned daily excess return arrays.

    Args:
        store: Data store.
        registry: Project registry (supplies quoted spreads where registered).
        tickers: Universe tickers.
        bond_market: Use equal-weighted universe excess return as the market factor.
        since: Earliest ISO date kept so modern benchmarks and VIX overlap cleanly.

    Returns:
        Harness ``Market``, per-ticker excess returns, market excess return, and dates.
    """
    raw = {
        t: [
            r for r in store.records(Source("yahoo-finance", t), "daily") if r["time"][:10] >= since
        ]
        for t in tickers
    }
    delays = dict.fromkeys(tickers, BACKFILL.get("yahoo-finance"))
    quotes = {t: registry.tickers[t].spread if t in registry.tickers else None for t in tickers}
    m = market(raw, END, delays, quotes)
    sources = dict.fromkeys(tickers, withholding.US)  # US stocks: the S&P 100 and its index fund
    bills = cash.bill_returns(store.records(cash.RISK_FREE, "daily"), m.times)
    m = replace(
        m,
        dividends=dividend_tax.net_dividends(m.dividends, sources, "uk"),
        cash=bills,
        dividend_sources=sources,
    )
    dates, rets = bm.daily_returns(m, tickers)
    # Match equity universes with Fama-French daily RF/Mkt-RF; bonds with DTB3 & EW basket.
    if bond_market:
        rf = np.array([m.cash.get(t, 0.0) for t in m.times[1:]], dtype=float)
        excess = {t: rets[t] - rf for t in tickers}
        mkt = np.nanmean(np.vstack([excess[t] for t in tickers]), axis=0)
    else:
        rf_map = dict(load_factor_series(store, Source("french-library", "ff3.RF")))
        mkt_map = dict(load_factor_series(store, Source("french-library", "ff3.Mkt-RF")))
        rf = np.array([rf_map.get(d, np.nan) for d in dates], dtype=float)
        mkt = np.array([mkt_map.get(d, np.nan) for d in dates], dtype=float)
        excess = {t: rets[t] - rf for t in tickers}
    return m, excess, mkt, dates


def _realised_betas(
    net: Run, bills: Sequence[float], mkt: np.ndarray, start: int
) -> dict[str, float | None]:
    """Realised overall, down-market and up-market betas against the universe factor.

    Args:
        net: Trimmed net BAB run.
        bills: Daily bill returns.
        mkt: Universe market excess return array.
        start: Active start index in ``mkt``.

    Returns:
        Dictionary of beta estimates and standard errors.
    """
    mkt_a = mkt[start:]
    ok = np.isfinite(mkt_a)
    y_ex = [net.returns[i] - bills[i] for i in range(len(net.returns)) if ok[i]]
    x_mkt = [float(mkt_a[i]) for i in range(len(net.returns)) if ok[i]]
    b_all = betas.beta(y_ex, x_mkt, 5)
    b_down, b_up = betas.split(y_ex, x_mkt, 5)
    return {
        "beta_mkt": b_all.value,
        "beta_mkt_se": b_all.se,
        "beta_down": b_down.value,
        "beta_down_se": b_down.se,
        "beta_up": b_up.value,
        "beta_up_se": b_up.se,
    }


def run_baseline_universe(
    universe: str,
    tickers: Sequence[str],
    m: Market,
    excess: dict[str, np.ndarray],
    mkt: np.ndarray,
    comp_run_full: Run,
    *,
    competitor_name: str,
) -> tuple[dict[str, Any], Run, Run, int, dict[datetime, dict[str, float]]]:
    """Experiment 1: baseline FP BAB gross vs net and competitor comparison.

    Args:
        universe: Universe slug.
        tickers: Tickers in the universe.
        m: Harness market.
        excess: Per-ticker daily excess returns.
        mkt: Daily market excess returns.
        comp_run_full: Full-span run of the market's main competitor (SPY or AGG).
        competitor_name: Name of the market competitor.

    Returns:
        Result row, trimmed net IBKR run, trimmed cash run, active start index, schedule.
    """
    ibkr = VENUES["ibkr-us-stocks"]
    schedule, spreads = bm.precompute_schedule(m, tickers, excess, mkt, bt.TRIAL_SPECS[0])
    gross_full = bt.simulate_bab(m, schedule, bt.FREE)
    trade_full = bt.simulate_bab(m, schedule, replace(ibkr, margin_spread=0.0, borrow_fee=0.0))
    net_full = bt.simulate_bab(m, schedule, ibkr)
    cash_full = simulate(m, benchmarks.hold_cash(), bt.FREE, CAPITAL)
    start, years = bt.active_slice(net_full)
    gross, trade, net = (
        bt.trim_run(gross_full, start),
        bt.trim_run(trade_full, start),
        bt.trim_run(net_full, start),
    )
    cash_r, comp_r = bt.trim_run(cash_full, start), bt.trim_run(comp_run_full, start)
    bills = net.bills or (0.0,) * len(net.returns)
    # Segregated retail collateral checks (50bp rebate haircut and 0% retail rebate).
    seg_inst = bm.segregated_returns(net, m.times[start:], ibkr.margin_spread, 0.005)
    seg_zero = bm.segregated_returns(
        net, m.times[start:], ibkr.margin_spread, 0.0, zero_rebate=True
    )
    per_year = len(net.returns) / years
    row: dict[str, Any] = {
        "experiment": "baseline", "universe": universe, "tickers": len(tickers),
        "start": net.times[0][:10], "end": net.times[-1][:10],
        "periods": len(net.returns), "years": round(years, 2),
        "turnover_ann": net.turnover * per_year,
        "mean_beta_spread": statistics.fmean(spreads) if spreads else 0.0,
        "competitor": competitor_name,
        "competitor_sharpe": bm.annual_stats(comp_r.returns, bills, years)["sharpe_excess"],
        "competitor_excess_ann": _excess(net, comp_r, Settings(ibkr)) * per_year,
        **_realised_betas(net, bills, mkt, start),
        "gross": bm.annual_stats(gross.returns, bills, years),
        "after_spreads": bm.annual_stats(trade.returns, bills, years),
        "net_ibkr": bm.annual_stats(net.returns, bills, years),
        "seg_rebate_50bp": bm.annual_stats(seg_inst, bills, years),
        "seg_zero_rebate": bm.annual_stats(seg_zero, bills, years),
        "leverage": bt.leverage_stats(net),
        "verdict_single": bt.judge_trial(f"bab-{universe}", net, cash_r, Settings(ibkr), END),
    }  # fmt: skip
    return row, net, cash_r, start, schedule


def run_cost_grid(
    universe: str,
    m: Market,
    schedule: dict[datetime, dict[str, float]],
    start: int,
    cash_r: Run,
) -> list[dict[str, Any]]:
    """Experiment 2: sensitivity to margin spread and borrow fee.

    Args:
        universe: Universe slug.
        m: Market.
        schedule: Precomputed monthly baseline schedule.
        start: Active period start index.
        cash_r: Trimmed cash benchmark run.

    Returns:
        List of cost-grid result rows.
    """
    ibkr = VENUES["ibkr-us-stocks"]
    bills = cash_r.bills or (0.0,) * len(cash_r.returns)
    years = max(
        (datetime.fromisoformat(cash_r.times[-1]) - datetime.fromisoformat(cash_r.times[0])).days
        / bt.YEAR_DAYS,
        1.0 / 12.0,
    )
    rows: list[dict[str, Any]] = []
    # Sweep margin spread at default borrow fee, and borrow fee at default margin spread.
    for margin_sp, borrow_f in COST_GRID:
        model = replace(ibkr, margin_spread=margin_sp, borrow_fee=borrow_f)
        run = bt.trim_run(bt.simulate_bab(m, schedule, model), start)
        st = bm.annual_stats(run.returns, bills, years)
        st_seg = bm.annual_stats(
            bm.segregated_returns(run, m.times[start:], margin_sp, 0.005), bills, years
        )
        rows.append(
            {
                "experiment": "cost_grid",
                "universe": universe,
                "margin_spread": margin_sp,
                "borrow_fee": borrow_f,
                "net_excess_ann": st["excess_ann"],
                "net_sharpe": st["sharpe_excess"],
                "net_t_stat": st["t_stat_nw"],
                "seg_excess_ann": st_seg["excess_ann"],
                "seg_sharpe": st_seg["sharpe_excess"],
                "seg_t_stat": st_seg["t_stat_nw"],
            }
        )
    return rows


def _competitor_run(
    registry: units.Registry,
    comp_name: str,
    comp_raw: list[dict[str, Any]],
    m: Market,
) -> Run:
    """Simulate buy-and-hold of a universe's main competitor on ``m.times``.

    Args:
        registry: Project registry.
        comp_name: Competitor ticker id (``SPY`` or ``AGG``).
        comp_raw: Stored daily lines for the competitor.
        m: Universe market.

    Returns:
        Simulated buy-and-hold run on ``m.times``.
    """
    ibkr = VENUES["ibkr-us-stocks"]
    if comp_name in m.closes:
        return simulate(m, benchmarks.buy_and_hold([comp_name]), ibkr, CAPITAL)
    comp_src = registry.tickers[comp_name].sources[0]
    cm = benchmarks.aligned_market(
        registry, {comp_src: comp_raw}, comp_name, m, END, Settings(ibkr)
    )
    if cm is None:
        raise ValueError(f"missing competitor series for {comp_name}")
    return simulate(cm, benchmarks.buy_and_hold([comp_name]), ibkr, CAPITAL)


def run_aqr_check(
    aqr_pairs: Sequence[tuple[date, float]], sp100_gross: Run, sp100_net: Run
) -> list[dict[str, Any]]:
    """Experiment 5: compare Yahoo large-cap US BAB with AQR's published ``bab.USA``.

    Args:
        aqr_pairs: Sorted ``(date, return)`` pairs from ``aqr-data-library/bab.USA``.
        sp100_gross: Trimmed gross S&P 100 BAB run.
        sp100_net: Trimmed net S&P 100 BAB run.

    Returns:
        Pre-2010 vs post-2010 AQR comparison rows.
    """
    aqr = {d.strftime("%Y-%m"): v for d, v in aqr_pairs}
    bills = sp100_gross.bills or (0.0,) * len(sp100_gross.returns)
    mg = dict(
        bm.compound_monthly(
            sp100_gross.times, [r - b for r, b in zip(sp100_gross.returns, bills, strict=True)]
        )
    )
    mn = dict(
        bm.compound_monthly(
            sp100_net.times, [r - b for r, b in zip(sp100_net.returns, bills, strict=True)]
        )
    )
    periods = (
        ("full_aqr_1931_2009", "1931-01", "2009-12"),
        ("post_pub_aqr_2010_2026", "2010-01", "2026-09"),
        ("overlap_pre_2010", "1997-01", "2009-12"),
        ("overlap_post_2010", "2010-01", "2026-09"),
        ("overlap_all", "1997-01", "2026-09"),
    )
    # Split at December 2010 (NBER working paper release date).
    return [_aqr_row(label, lo, hi, aqr, mg, mn) for label, lo, hi in periods]


def _aqr_row(
    label: str, lo: str, hi: str, aqr: dict[str, float], mg: dict[str, float], mn: dict[str, float]
) -> dict[str, Any]:
    """One sub-period comparison row between AQR ``bab.USA`` and S&P 100 BAB.

    Args:
        label: Period label.
        lo: Start ``YYYY-MM``.
        hi: End ``YYYY-MM``.
        aqr: Monthly AQR BAB returns.
        mg: Monthly gross S&P 100 BAB excess returns.
        mn: Monthly net S&P 100 BAB excess returns.

    Returns:
        Summary dictionary for ``results.jsonl``.
    """
    if label.startswith("full_aqr") or label.startswith("post_pub_aqr"):
        vals = [v for ym, v in sorted(aqr.items()) if lo <= ym <= hi]
        mean_m, sd_m = statistics.fmean(vals), statistics.pstdev(vals)
        sr = mean_m / sd_m * math.sqrt(12) if sd_m else 0.0
        return {
            "experiment": "aqr_check", "period": label, "months": len(vals),
            "aqr_mean_monthly": mean_m, "aqr_sharpe": sr,
        }  # fmt: skip
    months = sorted(ym for ym in mg if ym in aqr and lo <= ym <= hi)
    va, vg, vn = [aqr[ym] for ym in months], [mg[ym] for ym in months], [mn[ym] for ym in months]
    return {
        "experiment": "aqr_check", "period": label, "months": len(months),
        "aqr_mean_monthly": statistics.fmean(va),
        "aqr_sharpe": statistics.fmean(va) / statistics.pstdev(va) * math.sqrt(12),
        "sp100_gross_mean_monthly": statistics.fmean(vg),
        "sp100_gross_sharpe": statistics.fmean(vg) / statistics.pstdev(vg) * math.sqrt(12),
        "sp100_net_mean_monthly": statistics.fmean(vn),
        "sp100_net_sharpe": statistics.fmean(vn) / statistics.pstdev(vn) * math.sqrt(12),
        "corr_aqr_sp100": float(np.corrcoef(va, vg)[0, 1]) if len(months) > 2 else 0.0,
    }  # fmt: skip


def run_all(store_root: Path, out_path: Path = OUT) -> list[dict[str, Any]]:
    """Run all five pre-registered BAB experiments and write ``results.jsonl``.

    Args:
        store_root: Scratch folder for downloaded series and the trial ledger.
        out_path: Output JSONL file path.

    Returns:
        All recorded result dictionaries.
    """
    registry, sp100 = units.load(), sp100_tickers()
    store = Store(store_root)
    pull_all(store, (*COUNTRIES, *SECTORS, *BONDS_ALL, "AGG", *sp100))
    vix_pairs = load_factor_series(store, Source("fred", "VIXCLS"))
    aqr_pairs = load_factor_series(store, Source("aqr-data-library", "bab.USA"))
    spy_raw = store.records(Source("yahoo-finance", "SPY"), "daily")
    agg_raw = store.records(Source("yahoo-finance", "AGG"), "daily")
    universes = (
        ("countries", COUNTRIES, False, "SPY", spy_raw),
        ("sectors", SECTORS, False, "SPY", spy_raw),
        ("treasuries", TREASURIES, True, "AGG", agg_raw),
        ("bonds_all", BONDS_ALL, True, "AGG", agg_raw),
        ("sp100", sp100, False, "SPY", spy_raw),
    )
    results: list[dict[str, Any]] = []
    sp100_runs: tuple[Run, Run] | None = None
    # Execute Experiments 1–4 for each universe, then Experiment 5 against AQR.
    for uname, tickers, is_bond, comp_name, comp_raw in universes:
        m, ex, mkt, _ = build_universe(store, registry, tickers, bond_market=is_bond)
        comp_run = _competitor_run(registry, comp_name, comp_raw, m)
        base_row, net_r, cash_r, start, sched = run_baseline_universe(
            uname, tickers, m, ex, mkt, comp_run, competitor_name=comp_name
        )
        results.append(base_row)
        results.extend(run_cost_grid(uname, m, sched, start, cash_r))
        results.extend(bt.run_construction_trials(store, uname, tickers, m, ex, mkt, END))
        results.extend(bt.run_regimes(uname, net_r, mkt, start, vix_pairs))
        if uname == "sp100":
            sp100_runs = (bt.trim_run(bt.simulate_bab(m, sched, bt.FREE), start), net_r)
    if sp100_runs is not None:
        results.extend(run_aqr_check(aqr_pairs, sp100_runs[0], sp100_runs[1]))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(json.dumps(r) + "\n" for r in results), encoding="utf-8")
    return results


def main() -> None:  # pragma: no cover (network pull and full backtest)
    """CLI entry point for the BAB experiment suite."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True, help="scratch store folder")
    parser.add_argument("--out", type=Path, default=OUT, help="output results.jsonl path")
    args = parser.parse_args()
    rows = run_all(args.store, args.out)
    print(f"wrote {len(rows)} result rows to {args.out}")


if __name__ == "__main__":  # pragma: no cover
    main()
