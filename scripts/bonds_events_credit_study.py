"""Compute the recorded results for the ``bonds-hourly-events-credit-equal`` paper (#3011).

Reads the recorded portfolio and member backtests, then writes ``results.jsonl``.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path

import numpy as np
import studentised_gap

from open_familyoffice.evaluation.stats import metrics

ROOT = Path(__file__).resolve().parents[1]
UNIT = "bonds-hourly-events-credit-equal"
PRIOR = "bonds-hourly-events-credit-minvar"
MEMBERS = ("fomc-window-tlt", "tlt-auction-intraday-pressure", "vwehx-lending-standards-level")
PAPER = ROOT / "papers" / UNIT
OUT = PAPER / "results.jsonl"
SEED = 0
BOOT_DRAWS = 5000
DAILY_BLOCK, MONTHLY_BLOCK = 63, 6
DAILY_PPY, MONTHLY_PPY = 252, 12
PAPER_TRADE_CONST = 6.18  # 6.18 / S^2 years at 5% one-sided, 80% power
IBKR_MARGIN_SPREAD = 0.015  # 1.50% a year over the bill rate for borrowed capital

DAILY_SPANS = (
    ("1980-2026", "1980-01-01", "2027-01-01"),
    ("1980-1990", "1980-01-01", "1990-07-03"),
    ("1990-2026", "1990-07-03", "2027-01-01"),
    ("1990-2002", "1990-07-03", "2002-07-30"),
    ("2002-2026", "2002-07-30", "2027-01-01"),
    ("2002-2013", "2002-07-30", "2014-01-01"),
    ("2014-2026", "2014-01-01", "2027-01-01"),
)
MONTHLY_SPANS = (
    ("1980-2026", "1980-01", "2027-01"),
    ("1990-2026", "1990-07", "2027-01"),
    ("2002-2026", "2002-08", "2027-01"),
    ("2002-2013", "2002-08", "2014-01"),
    ("2014-2026", "2014-01", "2027-01"),
)
RISK_SPANS_DAILY = tuple(s for s in DAILY_SPANS if s[0] not in ("1980-1990", "1990-2002"))
RISK_SPANS_MONTHLY = tuple(s for s in MONTHLY_SPANS if s[0] != "2002-2013")


def _load(rel: str) -> dict:
    """Load a JSON file relative to the repository root.

    Args:
        rel: Relative path from the repository root.
    """
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _aggregate(
    times: list[str],
    series: dict[str, np.ndarray],
    key_fn: Callable[[str], str],
) -> tuple[list[str], dict[str, np.ndarray]]:
    """Compound per-bar returns into daily or monthly buckets.

    Args:
        times: ISO timestamp strings for each bar.
        series: Mapping from series name to per-bar return array.
        key_fn: Function mapping a timestamp string to its bucket key.
    """
    buckets: dict[str, dict[str, float]] = defaultdict(lambda: {k: 1.0 for k in series})
    order: list[str] = []
    seen: set[str] = set()
    for i, ts in enumerate(times):
        key = key_fn(ts)
        if key not in seen:
            seen.add(key)
            order.append(key)
        bucket = buckets[key]
        for name, arr in series.items():
            bucket[name] *= 1.0 + float(arr[i])
    return order, {name: np.array([buckets[k][name] - 1.0 for k in order]) for name in series}


def _summary(returns: np.ndarray, bills: np.ndarray, ppy: int) -> dict[str, float]:
    """Compute annualised summary statistics for one return series.

    Args:
        returns: Period returns.
        bills: Period Treasury bill returns.
        ppy: Periods per year.
    """
    ex = returns - bills
    ex_std = float(np.std(ex, ddof=1))
    sr = float(np.mean(ex) / ex_std * math.sqrt(ppy)) if ex_std > 0 else 0.0
    wealth = np.cumprod(1.0 + returns)
    dd = float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0))
    cagr = float(wealth[-1] ** (ppy / len(returns)) - 1.0)
    ac1 = float(np.corrcoef(ex[:-1], ex[1:])[0, 1]) if len(ex) > 2 and ex_std > 0 else 0.0
    return {
        "cagr": cagr,
        "vol": float(np.std(returns, ddof=1) * math.sqrt(ppy)),
        "ex_vol": ex_std * math.sqrt(ppy),
        "sharpe": sr,
        "max_drawdown": dd,
        "ac1": ac1,
        "total": float(wealth[-1] - 1.0),
    }


def _nw_mean_t(diff: np.ndarray, lags: int, ppy: int) -> tuple[float, float, float]:
    """Compute annualised mean, Newey-West standard error, and t-statistic.

    Args:
        diff: Period return differences.
        lags: Number of Bartlett lags.
        ppy: Periods per year.
    """
    mu = float(np.mean(diff))
    resid = diff - mu
    var = float(np.sum(resid**2))
    for lag in range(1, lags + 1):
        var += 2.0 * (1.0 - lag / (lags + 1.0)) * float(np.sum(resid[lag:] * resid[:-lag]))
    se = math.sqrt(max(var, 0.0)) / len(diff)
    return mu * ppy, se * ppy, (mu / se if se > 0 else 0.0)


def _nw_ols(y: np.ndarray, x: np.ndarray, lags: int, ppy: int) -> dict[str, float]:
    """Run OLS of y on [1, x] with Newey-West HAC standard errors.

    Args:
        y: Dependent excess return array.
        x: Benchmark excess return array.
        lags: Number of Bartlett lags.
        ppy: Periods per year.
    """
    design = np.column_stack([np.ones(len(y)), x])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    resid = y - design @ beta
    xtx_inv = np.linalg.inv(design.T @ design)
    meat = (design * (resid[:, None] ** 2)).T @ design
    for lag in range(1, lags + 1):
        weight = 1.0 - lag / (lags + 1.0)
        gamma = (design[lag:] * (resid[lag:] * resid[:-lag])[:, None]).T @ design[:-lag]
        meat += weight * (gamma + gamma.T)
    se = np.sqrt(np.maximum(np.diag(xtx_inv @ meat @ xtx_inv), 0.0))
    r2 = float(1.0 - np.sum(resid**2) / np.sum((y - np.mean(y)) ** 2))
    return {
        "alpha_yr": float(beta[0] * ppy),
        "alpha_se": float(se[0] * ppy),
        "alpha_t": float(beta[0] / se[0]),
        "beta": float(beta[1]),
        "beta_se": float(se[1]),
        "r2": r2,
    }


def _boot_sr_diff(
    r1: np.ndarray,
    r2: np.ndarray,
    bills: np.ndarray,
    ppy: int,
    block_len: int,
) -> dict[str, float]:
    """Paired circular block bootstrap for the annualised Sharpe ratio difference.

    Args:
        r1: Strategy return array.
        r2: Benchmark return array.
        bills: Bill return array.
        ppy: Periods per year.
        block_len: Circular block length.

    Returns:
        The difference, its 95% percentile interval, the share of draws at or below zero, and
        the two-sided p-value of Ledoit and Wolf's studentised test in the same blocks (#4022).
    """
    rng = np.random.default_rng(SEED)
    ex1, ex2 = r1 - bills, r2 - bills
    n = len(ex1)
    obs = float(
        (np.mean(ex1) / np.std(ex1, ddof=1) - np.mean(ex2) / np.std(ex2, ddof=1)) * math.sqrt(ppy)
    )
    n_blocks = math.ceil(n / block_len)
    diffs = np.empty(BOOT_DRAWS)
    for b in range(BOOT_DRAWS):
        # Circularly wrap blocks so serial correlation is preserved without edge bias.
        starts = rng.integers(0, n, size=n_blocks)
        idx = np.concatenate([(np.arange(s, s + block_len) % n) for s in starts])[:n]
        e1, e2 = ex1[idx], ex2[idx]
        s1 = (
            float(np.mean(e1) / np.std(e1, ddof=1) * math.sqrt(ppy))
            if np.std(e1, ddof=1) > 0
            else 0.0
        )
        s2 = (
            float(np.mean(e2) / np.std(e2, ddof=1) * math.sqrt(ppy))
            if np.std(e2, ddof=1) > 0
            else 0.0
        )
        diffs[b] = s1 - s2
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {
        "sr_diff": obs,
        "ci_lo": float(lo),
        "ci_hi": float(hi),
        "p_le_0": float(np.mean(diffs <= 0.0)),
        "p_studentised": studentised_gap.p_value(ex1, ex2, block_len),
    }


def _risk_matched_row(  # long-function: vol scaling, bootstrap, and OLS together
    freq: str,
    label: str,
    keys: list[str],
    ser: dict[str, np.ndarray],
    lo: str,
    hi: str,
    ppy: int,
    block_len: int,
) -> dict:
    """Compute risk-matched comparisons, bootstrap, and regression for one span.

    Args:
        freq: ``daily`` or ``monthly``.
        label: Span label.
        keys: Period keys.
        ser: Aggregated return series dictionary.
        lo: Inclusive start key.
        hi: Exclusive end key.
        ppy: Periods per year.
        block_len: Circular block length.
    """
    mask = np.array([lo <= k < hi for k in keys])
    r1, r2, rf = ser["eq"][mask], ser["bh"][mask], ser["bills"][mask]
    ex1, ex2 = r1 - rf, r2 - rf
    # Scale both benchmark down and book up to compare drawdowns and excess at matched risk.
    k_up = float(np.std(ex2, ddof=1) / np.std(ex1, ddof=1))
    bh_dn, eq_up = rf + ex2 / k_up, rf + k_up * ex1
    lags = int(4 * (len(r1) / 100.0) ** (2.0 / 9.0))
    mean_diff_yr, se_diff_yr, t_diff = _nw_mean_t(eq_up - r2, lags, ppy)
    years = len(r1) / ppy
    w_bhdn, w_equp = np.cumprod(1.0 + bh_dn), np.cumprod(1.0 + eq_up)
    margin_drag_lb = max(k_up / 3.0 - 1.0, 0.0) * 0.5134 * IBKR_MARGIN_SPREAD
    return {
        "kind": "risk_matched",
        "freq": freq,
        "span": label,
        "periods": int(mask.sum()),
        "k_up": k_up,
        "k_dn": 1.0 / k_up,
        "eq_cagr": float(np.prod(1.0 + r1) ** (1.0 / years) - 1.0),
        "bh_cagr": float(np.prod(1.0 + r2) ** (1.0 / years) - 1.0),
        "bh_dn_cagr": float(w_bhdn[-1] ** (1.0 / years) - 1.0),
        "bh_dn_dd": float(np.min(w_bhdn / np.maximum.accumulate(w_bhdn) - 1.0)),
        "eq_up_cagr": float(w_equp[-1] ** (1.0 / years) - 1.0),
        "eq_up_dd": float(np.min(w_equp / np.maximum.accumulate(w_equp) - 1.0)),
        "diff_up_yr": mean_diff_yr,
        "diff_up_se": se_diff_yr,
        "diff_up_t": t_diff,
        "margin_drag_lb": margin_drag_lb,
        **_boot_sr_diff(r1, r2, rf, ppy, block_len),
        **_nw_ols(ex1, ex2, lags, ppy),
    }


def _member_rows(  # long-function: standalone records, correlations, overlap, contributions
    times: list[str],
    bills: np.ndarray,
    members: dict[str, np.ndarray],
    d_keys: list[str],
    d_ser: dict[str, np.ndarray],
) -> list[dict]:
    """Build member-level statistics, correlations, overlap, and era contributions.

    Args:
        times: Per-bar timestamps.
        bills: Per-bar bill returns.
        members: Member per-bar return arrays on the portfolio grid.
        d_keys: Daily date keys.
        d_ser: Daily aggregated return arrays.
    """
    rows: list[dict] = []
    for name in MEMBERS:
        rec = _load(f"backtests/{name}.json")
        rows.append(
            {
                "kind": "member_record",
                "member": name,
                "verdict": rec["verdict"],
                "start": rec["start"][:10],
                "end": rec["end"][:10],
                "periods": rec["periods"],
                "cagr": rec["strategy, net"]["a year"],
                "vol": rec["strategy, net"]["volatility"],
                "sharpe": rec["strategy, net"]["sharpe"],
                "max_drawdown": rec["strategy, net"]["max drawdown"],
                "dsr": rec["metrics"]["dsr"],
                "time_in_market": rec["metrics"]["time in market"],
                "mean_gross_exposure": rec["metrics"]["mean gross exposure"],
            }
        )
    idx_02 = np.array([t >= "2002-07-30" for t in times])
    ex_m = {k: members[k] - bills for k in MEMBERS}
    corr_h = np.corrcoef(np.column_stack([ex_m[k][idx_02] for k in MEMBERS]), rowvar=False)
    d_idx_02 = np.array([d >= "2002-07-30" for d in d_keys])
    corr_d = np.corrcoef(
        np.column_stack([(d_ser[k] - d_ser["bills"])[d_idx_02] for k in MEMBERS]), rowvar=False
    )
    active = {k: np.abs(ex_m[k][idx_02]) > 1e-12 for k in MEMBERS}
    n_act = (
        active[MEMBERS[0]].astype(int)
        + active[MEMBERS[1]].astype(int)
        + active[MEMBERS[2]].astype(int)
    )
    pairs = ("fomc_auction", "fomc_credit", "auction_credit")
    h_vals = (float(corr_h[0, 1]), float(corr_h[0, 2]), float(corr_h[1, 2]))
    d_vals = (float(corr_d[0, 1]), float(corr_d[0, 2]), float(corr_d[1, 2]))
    rows.append(
        {
            "kind": "overlap",
            "bars_2002_2026": int(idx_02.sum()),
            "days_2002_2026": int(d_idx_02.sum()),
            "hourly_corr": dict(zip(pairs, h_vals, strict=True)),
            "daily_corr": dict(zip(pairs, d_vals, strict=True)),
            "active_bars_share": {k: float(active[k].mean()) for k in MEMBERS},
            "simultaneous_share": {str(c): float((n_act == c).mean()) for c in range(4)},
            "simultaneous_bars": {str(c): int((n_act == c).sum()) for c in range(4)},
            "fomc_auction_overlap_bars": int((active[MEMBERS[0]] & active[MEMBERS[1]]).sum()),
            "fomc_auction_overlap_share": float((active[MEMBERS[0]] & active[MEMBERS[1]]).mean()),
        }
    )
    for label, lo, hi in (("1990-2002", "1990-07-03", "2002-07-30"), *RISK_SPANS_DAILY):
        mask = np.array([lo <= d < hi for d in d_keys])
        c = {k: float(np.mean((d_ser[k] - d_ser["bills"])[mask]) * 84.0) for k in MEMBERS}
        ex_yr = float(np.mean((d_ser["eq"] - d_ser["bills"])[mask]) * DAILY_PPY)
        rows.append(
            {"kind": "contributions", "span": label, "portfolio_excess_yr": ex_yr,
             "sum_member_thirds_yr": float(sum(c.values())), "members": c}
        )  # fmt: skip
    return rows


def _path_rows(m_keys: list[str], m_ser: dict[str, np.ndarray]) -> list[dict]:
    """Build monthly wealth and drawdown paths for Figure 1 and Figure 3.

    Args:
        m_keys: Ordered month keys (``YYYY-MM``).
        m_ser: Monthly aggregated return arrays.
    """
    r_eq, r_bh, r_mv, rf = m_ser["eq"], m_ser["bh"], m_ser["mv"], m_ser["bills"]
    # Match monthly excess volatility so Figure 1 compares drawdowns on equal footing.
    k_up = float(np.std(r_bh - rf, ddof=1) / np.std(r_eq - rf, ddof=1))
    paths = {
        "eq": r_eq,
        "bh": r_bh,
        "mv": r_mv,
        "bh_dn": rf + (r_bh - rf) / k_up,
        "eq_up": rf + (r_eq - rf) * k_up,
    }
    wealth = {k: np.cumprod(1.0 + v) for k, v in paths.items()}
    dd = {k: w / np.maximum.accumulate(w) - 1.0 for k, w in wealth.items()}
    return [
        {
            "kind": "path",
            "month": month,
            **{k: round(float(wealth[k][i]), 6) for k in paths},
            **{f"{k}_dd": round(float(dd[k][i]), 6) for k in paths},
        }
        for i, month in enumerate(m_keys)
    ]


def main() -> None:  # long-function: orchestrates all recorded JSONL rows in one deterministic pass
    """Compute all results and write ``results.jsonl``."""
    eq, mv = _load(f"backtests/portfolios/{UNIT}.json"), _load(f"backtests/portfolios/{PRIOR}.json")
    times = [row[0] for row in eq["series"]]
    r_eq = np.array([row[1] for row in eq["series"]], dtype=float)
    r_bh = np.array([row[2] for row in eq["series"]], dtype=float)
    r_mv = np.array([row[1] for row in mv["series"]], dtype=float)
    bills = np.array(eq["bills"], dtype=float)
    members = {k: np.array(eq["members"][k], dtype=float) for k in MEMBERS}
    # Compound mixed daily-then-hourly bars into daily and monthly returns before testing.
    all_series = {"eq": r_eq, "bh": r_bh, "mv": r_mv, "bills": bills, **members}
    d_keys, d_ser = _aggregate(times, all_series, lambda t: t[:10])
    m_keys, m_ser = _aggregate(times, all_series, lambda t: t[:7])

    ex_eq, ex_mv, ex_bh = r_eq - bills, r_mv - bills, r_bh - bills
    sr_eq_bar = float(np.mean(ex_eq) / np.std(ex_eq, ddof=1))
    sr_mv_bar = float(np.mean(ex_mv) / np.std(ex_mv, ddof=1))
    sr_bh_bar = float(np.mean(ex_bh) / np.std(ex_bh, ddof=1))
    trial_var_bar = float(np.var([sr_eq_bar, sr_mv_bar], ddof=1))
    ex_eq_d, ex_mv_d = d_ser["eq"] - d_ser["bills"], d_ser["mv"] - d_ser["bills"]
    trial_var_d = float(
        np.var(
            [
                np.mean(ex_eq_d) / np.std(ex_eq_d, ddof=1),
                np.mean(ex_mv_d) / np.std(ex_mv_d, ddof=1),
            ],
            ddof=1,
        )
    )

    m_keys_map = (
        ("dsr", "dsr"),
        ("costs", "costs"),
        ("turnover", "turnover"),
        ("mean_gross_exposure", "mean gross exposure"),
    )
    rows: list[dict] = [
        {
            "kind": "record",
            "unit": UNIT,
            "verdict": eq["verdict"],
            "start": eq["start"],
            "end": eq["end"],
            "periods": eq["periods"],
            "days": len(d_keys),
            "months": len(m_keys),
            "strategy_net": eq["strategy, net"],
            "buy_and_hold": eq["buy and hold"],
            "minvar_net": mv["strategy, net"],
            "minvar_verdict": mv["verdict"],
            "minvar_metrics": {k: mv["metrics"][m] for k, m in m_keys_map},
            "metrics": {
                "dsr_recorded_1trial": eq["metrics"]["dsr"],
                "dsr_2trials_bar": float(metrics.dsr(ex_eq, 2, trial_var_bar)),
                "psr_1trial_daily": float(metrics.psr(ex_eq_d, 0.0)),
                "dsr_2trials_daily": float(metrics.dsr(ex_eq_d, 2, trial_var_d)),
                "sharpe_excess_bar": sr_eq_bar,
                "bh_sharpe_excess_bar": sr_bh_bar,
                "sharpe_diff_bar": sr_eq_bar - sr_bh_bar,
                "mean_excess_bar": float(np.mean(r_eq - r_bh)),
                "costs": eq["metrics"]["costs"],
                "turnover": eq["metrics"]["turnover"],
                "mean_gross_exposure": eq["metrics"]["mean gross exposure"],
                "time_in_market": eq["metrics"]["time in market"],
                "capital_efficiency": eq["metrics"]["capital efficiency"],
                "exposure_null_p": eq["metrics"]["exposure null p-value"],
                "beta_benchmark": eq["metrics"]["beta, benchmark"],
                "beta_market": eq["metrics"]["beta, market"],
                "corr_eq_mv_bar": float(np.corrcoef(ex_eq, ex_mv)[0, 1]),
                "corr_eq_mv_daily": float(np.corrcoef(ex_eq_d, ex_mv_d)[0, 1]),
            },
            "factors": eq["factors"],
            "contributions_bar": eq["contributions"],
        }
    ]

    names = ("eq", "bh", "mv", *MEMBERS)
    for freq, spans, keys, ser, ppy in (
        ("daily", DAILY_SPANS, d_keys, d_ser, DAILY_PPY),
        ("monthly", MONTHLY_SPANS, m_keys, m_ser, MONTHLY_PPY),
    ):
        for label, lo, hi in spans:
            mask = np.array([lo <= k < hi for k in keys])
            s = {n: _summary(ser[n][mask], ser["bills"][mask], ppy) for n in names}
            rows.append(
                {"kind": "span", "freq": freq, "span": label, "periods": int(mask.sum()),
                 "series": s}
            )  # fmt: skip

    for label, lo, hi in RISK_SPANS_DAILY:
        rows.append(
            _risk_matched_row("daily", label, d_keys, d_ser, lo, hi, DAILY_PPY, DAILY_BLOCK)
        )
    for label, lo, hi in RISK_SPANS_MONTHLY:
        rows.append(
            _risk_matched_row("monthly", label, m_keys, m_ser, lo, hi, MONTHLY_PPY, MONTHLY_BLOCK)
        )
    rows.extend(_member_rows(times, bills, members, d_keys, d_ser))

    m_by = {
        r["span"]: r["series"]["eq"]["sharpe"]
        for r in rows
        if r["kind"] == "span" and r["freq"] == "monthly"
    }
    rows.append(
        {
            "kind": "paper_trade",
            "constant": PAPER_TRADE_CONST,
            "years": {
                "headline_daily_sr": PAPER_TRADE_CONST / (eq["strategy, net"]["sharpe"] ** 2),
                "monthly_1980_2026_sr": PAPER_TRADE_CONST / (m_by["1980-2026"] ** 2),
                "monthly_2002_2026_sr": PAPER_TRADE_CONST / (m_by["2002-2026"] ** 2),
                "monthly_2014_2026_sr": PAPER_TRADE_CONST / (m_by["2014-2026"] ** 2),
                "half_monthly_1980_2026_sr": PAPER_TRADE_CONST / ((m_by["1980-2026"] / 2.0) ** 2),
            },
        }
    )
    rows.extend(_path_rows(m_keys, m_ser))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
