"""Statistical and family helpers for ``futures_risk_parity_commodities_study.py`` (#2967)."""

from __future__ import annotations

import json
import math
import random
import re
from datetime import date
from pathlib import Path

import numpy as np

from open_familyoffice.evaluation.stats.bootstrap import circular_batch
from open_familyoffice.evaluation.stats.independence import sharpe_variance
from open_familyoffice.evaluation.stats.metrics import dsr, psr
from open_familyoffice.evaluation.stats.selection import stepm
from open_familyoffice.evaluation.verdict import FWER, alphas
from open_familyoffice.families import aligned

ROOT = Path(__file__).resolve().parents[1]
UNIT = "futures-risk-parity-commodities"
FAMILY_UNITS = (
    "futures-risk-parity-commodities",
    "futures-risk-parity-commodities-vol-target",
    "futures-risk-parity-vol-target",
    "futures-risk-parity-unlevered",
    "futures-risk-parity-slow-weights",
    "futures-risk-parity-trend-filter",
    "futures-risk-parity-broad-commodities",
)
PERIODS_A_YEAR = 252


def parse_after_tax(checks: list[dict]) -> tuple[float, float]:
    """Extract protocol-11 after-tax Sharpe difference and mean excess.

    Args:
        checks: List of harness check dictionaries.

    Returns:
        Tuple of ``(daily_sharpe_diff, daily_mean_excess)``.
    """
    reason = next(c["reason"] for c in checks if c["name"] == "excess after costs and tax")
    m_sr = re.search(r"by ([+-]?[0-9.]+) a period", reason)
    m_ex = re.search(r"benchmark is ([+-]?[0-9.]+) a period", reason)
    return (float(m_sr.group(1)) if m_sr else math.nan, float(m_ex.group(1)) if m_ex else math.nan)


def summary_stats(rets: np.ndarray, bills: np.ndarray, days: list[date]) -> dict:
    """Compute annualized return, volatility, Sharpe, and max drawdown.

    Args:
        rets: Daily net return array.
        bills: Daily Treasury bill return array.
        days: Calendar dates matching ``rets``.

    Returns:
        Dictionary of summary performance metrics.
    """
    ex = rets - bills
    # Compound daily net returns to locate the peak-to-trough drawdown window.
    yrs = max((days[-1] - days[0]).days / 365.25, 1e-9)
    w = np.cumprod(1.0 + rets)
    sd = float(np.std(ex, ddof=1))
    sr = float(np.mean(ex) / sd * math.sqrt(PERIODS_A_YEAR)) if sd > 0 else 0.0
    dd = w / np.maximum.accumulate(w) - 1.0
    ti = int(np.argmin(dd))
    pi = int(np.argmax(w[: ti + 1]))
    return {
        "n": len(rets),
        "years": round(yrs, 4),
        "total": float(w[-1] - 1.0),
        "cagr": float(w[-1] ** (1.0 / yrs) - 1.0),
        "vol": float(np.std(rets, ddof=1) * math.sqrt(PERIODS_A_YEAR)),
        "sharpe": sr,
        "max_dd": float(dd[ti]),
        "dd_peak": days[pi].isoformat(),
        "dd_trough": days[ti].isoformat(),
        "mean_daily_excess": float(np.mean(ex)),
    }


def monthly_compound(
    rets: np.ndarray, bills: np.ndarray, days: list[date]
) -> tuple[np.ndarray, np.ndarray]:
    """Compound daily returns and bills to calendar-month returns.

    Args:
        rets: Daily return array.
        bills: Daily bill return array.
        days: Calendar dates matching ``rets``.

    Returns:
        Tuple of ``(monthly_rets, monthly_bills)``.
    """
    mr, mb, cur, ar, ab = [], [], days[0].strftime("%Y-%m"), 1.0, 1.0
    for r, b, d in zip(rets, bills, days, strict=True):
        key = d.strftime("%Y-%m")
        if key != cur:
            mr.append(ar - 1.0)
            mb.append(ab - 1.0)
            cur, ar, ab = key, 1.0, 1.0
        ar *= 1.0 + float(r)
        ab *= 1.0 + float(b)
    mr.append(ar - 1.0)
    mb.append(ab - 1.0)
    return np.array(mr), np.array(mb)


def nw_tstat(x: np.ndarray, lags: int = 10) -> float:
    """Compute Newey-West HAC t-statistic of the mean.

    Args:
        x: Return difference series.
        lags: Bartlett kernel truncation lag.

    Returns:
        Newey-West t-statistic.
    """
    n, mu = len(x), float(np.mean(x))
    u = x - mu
    var = float(np.dot(u, u) / n)
    for lag in range(1, min(lags, n - 1) + 1):
        var += 2.0 * (1.0 - lag / (lags + 1.0)) * float(np.dot(u[lag:], u[:-lag]) / n)
    return mu / math.sqrt(max(var, 1e-30) / n)


def paired_boot(ex_a: np.ndarray, ex_b: np.ndarray, block: int, draws: int, ppy: int) -> dict:
    """Paired circular block bootstrap for annualized Sharpe difference.

    Args:
        ex_a: Excess returns of series A.
        ex_b: Excess returns of series B.
        block: Circular block length.
        draws: Number of bootstrap replicates.
        ppy: Annualization factor (252 or 12).

    Returns:
        Dictionary with point estimate, 95% CI, and ``P(delta_sr <= 0)``.
    """
    sc = math.sqrt(ppy)
    # Resample both excess series with identical circular blocks to preserve correlation.
    sr_a = float(np.mean(ex_a) / np.std(ex_a, ddof=1) * sc)
    sr_b = float(np.mean(ex_b) / np.std(ex_b, ddof=1) * sc)
    idx = np.asarray(circular_batch(len(ex_a), block, draws, random.Random(0)), dtype=np.int64)
    sa, sb = ex_a[idx], ex_b[idx]
    diffs = (
        np.mean(sa, axis=1) / np.std(sa, axis=1, ddof=1)
        - np.mean(sb, axis=1) / np.std(sb, axis=1, ddof=1)
    ) * sc
    return {
        "sr_a": sr_a,
        "sr_b": sr_b,
        "delta_sr": sr_a - sr_b,
        "ci_low": float(np.quantile(diffs, 0.025)),
        "ci_high": float(np.quantile(diffs, 0.975)),
        "p_le_zero": float(np.mean(diffs <= 0.0)),
        "se": float(np.std(diffs, ddof=1)),
        "block": block,
        "draws": draws,
    }


def lo_autocorr(excess: np.ndarray) -> dict:
    """Compute sample autocorrelations, Ljung-Box Q, and Lo (2002) scaling.

    Args:
        excess: Daily excess return array.

    Returns:
        Dictionary with autocorrelations and Lo (2002) variance-ratio factors.
    """
    n, u = len(excess), excess - np.mean(excess)
    denom = float(np.dot(u, u))
    rhos = [float(np.dot(u[k:], u[:-k]) / denom) for k in range(1, 11)]
    lb_q = n * (n + 2) * sum((r * r) / (n - k) for k, r in enumerate(rhos, start=1))
    iid_sr = float(np.mean(excess) / np.std(excess, ddof=1) * math.sqrt(PERIODS_A_YEAR))
    eta, lo_sr = {}, {}
    for q in (5, 10, 21):
        sub = [float(np.dot(u[k:], u[:-k]) / denom) for k in range(1, q)]
        s = 1.0 + 2.0 * sum((1.0 - k / q) * r for k, r in enumerate(sub, 1))
        fac = 1.0 / math.sqrt(max(s, 1e-9))
        eta[f"q{q}"], lo_sr[f"q{q}"] = fac, iid_sr * fac
    return {
        "kind": "autocorr",
        "rhos_1_to_10": rhos,
        "lb_q10": lb_q,
        "iid_sharpe": iid_sr,
        "lo_eta": eta,
        "lo_sharpe": lo_sr,
    }


def build_family_rows() -> tuple[list[dict], dict[str, dict]]:
    """Build ``family`` rows for all seven trials and return loaded records.

    Returns:
        Tuple of ``(family_rows, records_by_name)``.
    """
    records = {u: json.loads((ROOT / "backtests" / f"{u}.json").read_text()) for u in FAMILY_UNITS}
    # Extract protocol-11 after-tax Sharpe gap and cost share for every family trial.
    rows = []
    for name in FAMILY_UNITS:
        r = records[name]
        sr_tax, ex_tax = parse_after_tax(r["checks"])
        speed = next(c["reason"] for c in r["checks"] if c["name"] == "trading speed")
        rows.append(
            {
                "kind": "family",
                "strategy": name,
                "verdict": r["verdict"],
                "start": r["start"][:10],
                "end": r["end"][:10],
                "periods": r["periods"],
                "gross_exposure": r["metrics"]["mean gross exposure"],
                "cagr": r["strategy, net"]["a year"],
                "vol": r["strategy, net"]["volatility"],
                "sharpe": r["strategy, net"]["sharpe"],
                "bench_sharpe": r["buy and hold"]["sharpe"],
                "max_dd": r["strategy, net"]["max drawdown"],
                "turnover_annual": r["metrics"]["turnover"] * PERIODS_A_YEAR,
                "costs_share_sharpe": float(speed.split("take ")[1].split("%")[0]) / 100.0,
                "dsr": r["metrics"]["dsr"],
                "after_tax_sharpe_diff_daily": sr_tax,
                "after_tax_sharpe_diff_annual": sr_tax * math.sqrt(PERIODS_A_YEAR),
                "after_tax_mean_excess_daily": ex_tax,
                "oos_before_sharpe": r["out of sample"]["before"]["sharpe"],
                "oos_before_bench": r["out of sample"]["before"]["benchmark sharpe"],
                "oos_after_sharpe": r["out of sample"]["after"]["sharpe"],
                "oos_after_bench": r["out of sample"]["after"]["benchmark sharpe"],
            }
        )
    return rows, records


def build_stepm_dsr(records: dict[str, dict]) -> list[dict]:  # long-function: StepM & DSR grid
    """Run StepM stability checks and DSR sensitivity matching harness alignment.

    Args:
        records: Dictionary of loaded backtest records for all family units.

    Returns:
        List of ``stepm_*`` and ``dsr_trials`` JSONL rows.
    """
    rec0 = records[UNIT]
    # Align family trials on the rule's dates to replicate the harness StepM test exactly.
    times = [row[0] for row in rec0["series"]]
    bench, bills = [row[2] for row in rec0["series"]], list(rec0["bills"])
    al = [aligned(times, [(r[0], r[1]) for r in records[u]["series"]]) for u in FAMILY_UNITS]
    ar = alphas(al, bench, cash=False, bills=bills)
    z0 = [0.0] * len(times)
    out: list[dict] = []
    for fwer in (FWER, 0.05):
        p = sum(0 in stepm(ar, z0, fwer, 5, 5, reps=500, seed=s) for s in range(10))
        out.append(
            {"kind": "stepm_seed", "fwer": fwer, "seeds": 10, "passes": p, "block": 5, "lags": 5}
        )
    for blk, lgs in ((1, 0), (5, 5), (10, 5), (20, 5), (40, 10), (63, 15)):
        p10 = 0 in stepm(ar, z0, FWER, blk, lgs, reps=1000, seed=0)
        p05 = 0 in stepm(ar, z0, 0.05, blk, lgs, reps=1000, seed=0)
        out.append(
            {"kind": "stepm_grid", "block": blk, "lags": lgs, "pass_10": p10, "pass_05": p05}
        )
    iso = [t[:10] for t in times]
    splits = (
        ("2001-2010", [i for i, d in enumerate(iso) if int(d[:4]) <= 2010]),
        ("2011-2026", [i for i, d in enumerate(iso) if int(d[:4]) >= 2011]),
        ("2020-2026", [i for i, d in enumerate(iso) if int(d[:4]) >= 2020]),
        ("from_2001-09-25", [i for i, d in enumerate(iso) if d >= "2001-09-25"]),
        ("excl_2001-09-14", [i for i, d in enumerate(iso) if d != "2001-09-14"]),
    )
    for lbl, idx in splits:
        sa = alphas(
            [[r[i] for i in idx] for r in al],
            [bench[i] for i in idx],
            cash=False,
            bills=[bills[i] for i in idx],
        )
        ok = 0 in stepm(sa, [0.0] * len(idx), FWER, 5, 5, reps=1000, seed=0)
        out.append({"kind": "stepm_split", "span": lbl, "n": len(idx), "pass_10": ok})
    for yr in (2001, 2008, 2009, 2010, 2011, 2020, 2022, 2025):
        idx = [i for i, d in enumerate(iso) if int(d[:4]) != yr]
        sa = alphas(
            [[r[i] for i in idx] for r in al],
            [bench[i] for i in idx],
            cash=False,
            bills=[bills[i] for i in idx],
        )
        ok = 0 in stepm(sa, [0.0] * len(idx), FWER, 5, 5, reps=500, seed=0)
        out.append({"kind": "stepm_loyo", "dropped_year": yr, "pass_10": ok})
    ex_rows = [[r - b for r, b in zip(row, bills, strict=True)] for row in al]
    sv = sharpe_variance(ex_rows)
    out.append({"kind": "dsr_trials", "trials": 1, "dsr": float(psr(ex_rows[0], 0.0))})
    for nt in (4, 7, 10, 20, 50):
        out.append({"kind": "dsr_trials", "trials": nt, "dsr": float(dsr(ex_rows[0], nt, sv))})
    return out
