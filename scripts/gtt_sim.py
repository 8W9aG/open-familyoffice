"""Data loading, ALFRED vintage reconstruction, and simulation helpers for Growth-Trend Timing."""

from __future__ import annotations

import json
import math
import statistics
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats import metrics
from open_familyoffice.store import vintages
from open_familyoffice.store.store import Source, Store

ROOT = Path(__file__).resolve().parents[1]
START_DATE = "1995-01-31"
COST_BPS = 10.0


def load_spy_daily(store: Store) -> tuple[list[str], list[float]]:
    """Load SPY daily dates (YYYY-MM-DD) and total-return closes.

    Args:
        store: Local observation store.
    """
    recs = list(store.records(Source("yahoo-finance", "SPY")))
    by_day: dict[str, float] = {}
    for r in recs:
        vals = r["values"]
        px = vals.get("Adj Close") or vals.get("adjclose") or vals.get("Close") or vals.get("close")
        if px is not None and math.isfinite(px) and px > 0:
            by_day[r["time"][:10]] = float(px)
    days = sorted(by_day)
    return days, [by_day[d] for d in days]


def load_dtb3_daily(store: Store) -> dict[str, float]:
    """Load latest DTB3 annualised rate (fraction) by YYYY-MM-DD.

    Args:
        store: Local observation store.
    """
    recs = list(store.records(Source("fred", "DTB3")))
    by_day: dict[str, tuple[float, float]] = {}
    for r in recs:
        day = r["time"][:10]
        known = float(r["values"].get("known", 0.0))
        val = float(r["values"]["value"]) / 100.0
        if day not in by_day or known >= by_day[day][0]:
            by_day[day] = (known, val)
    return {d: v for d, (_, v) in by_day.items()}


def load_fred_vintages(
    store: Store, symbol: str
) -> tuple[dict[str, float], list[tuple[float, str, float]], str]:
    """Load latest revised values and ALFRED point-in-time vintage records.

    Args:
        store: Local observation store.
        symbol: FRED series identifier.
    """
    raw = list(store.records(Source("fred", symbol)))
    knowns = sorted({float(r["values"]["known"]) for r in raw if "known" in r["values"]})
    first_vintage = datetime.fromtimestamp(knowns[0], tz=UTC).strftime("%Y-%m-%d")
    latest: dict[str, tuple[float, float]] = {}
    pit_records: list[tuple[float, str, float]] = []
    for r in vintages.estimate(raw):
        ym, val, known = r["time"][:7], float(r["values"]["value"]), float(r["values"]["known"])
        pit_records.append((known, ym, val))
        if ym not in latest or known >= latest[ym][0]:
            latest[ym] = (known, val)
    pit_records.sort(key=lambda x: x[0])
    return {ym: v for ym, (_, v) in latest.items()}, pit_records, first_vintage


def precompute_pit_snapshots(
    me_dates: list[str], pit_records: list[tuple[float, str, float]]
) -> list[dict[str, float]]:
    """Build point-in-time series snapshot at every month-end in a single O(N) pass.

    Args:
        me_dates: Sorted month-end dates (YYYY-MM-DD).
        pit_records: Chronological (known_ts, obs_ym, value) tuples.
    """
    snaps: list[dict[str, float]] = []
    seen: dict[str, float] = {}
    ptr, n_rec = 0, len(pit_records)
    for me_day in me_dates:
        as_of_ts = datetime.fromisoformat(f"{me_day}T23:59:59+00:00").timestamp()
        while ptr < n_rec and pit_records[ptr][0] <= as_of_ts:
            _, ym, val = pit_records[ptr]
            seen[ym] = val
            ptr += 1
        snaps.append(dict(seen))
    return snaps


def build_monthly_grid(
    days: list[str], closes: list[float], dtb3: dict[str, float]
) -> dict[str, Any]:
    """Extract month-end trading days, daily SPY returns, and daily T-bill returns.

    Args:
        days: Sorted trading dates.
        closes: Daily total-return closes matching days.
        dtb3: Daily three-month T-bill rates by date.
    """
    month_last = {d[:7]: i for i, d in enumerate(days)}
    # Align month-end trading days with daily SPY and DTB3 returns on one clock.
    months = sorted(month_last)
    me_indices = [month_last[m] for m in months]
    daily_spy, daily_rf, last_rate = [0.0], [0.0], 0.0
    for i in range(1, len(days)):
        if days[i - 1] in dtb3:
            last_rate = dtb3[days[i - 1]]
        daily_spy.append(closes[i] / closes[i - 1] - 1.0)
        dt = (datetime.fromisoformat(days[i]) - datetime.fromisoformat(days[i - 1])).days
        daily_rf.append(last_rate * (dt / 365.0))
    return {
        "days": days,
        "closes": closes,
        "daily_spy": daily_spy,
        "daily_rf": daily_rf,
        "months": months,
        "me_indices": me_indices,
        "me_dates": [days[i] for i in me_indices],
        "me_closes": [closes[i] for i in me_indices],
    }


def _month_shift(ym: str, delta_months: int) -> str:
    """Shift a YYYY-MM string by delta_months.

    Args:
        ym: Base year-month string.
        delta_months: Signed month offset.
    """
    y, m = int(ym[:4]), int(ym[5:7])
    ny, nm = divmod(y * 12 + (m - 1) + delta_months, 12)
    return f"{ny:04d}-{nm + 1:02d}"


def _macro_growth(
    series_map: dict[str, float],
    decision_ym: str,
    lookback: int,
    extra_lag: int,
    revised: bool,
) -> float | None:
    """Compute lookback growth rate for one macro series.

    Args:
        series_map: Available observation-month values.
        decision_ym: Decision month (YYYY-MM).
        lookback: Growth lookback in months.
        extra_lag: Extra publication lag in months.
        revised: Whether to use revised-series lag convention.
    """
    if revised:
        obs_ym = _month_shift(decision_ym, -1 - extra_lag)
    else:
        avail = sorted(series_map)
        idx = len(avail) - 1 - extra_lag
        if idx < 0:
            return None
        obs_ym = avail[idx]
    prev_ym = _month_shift(obs_ym, -lookback)
    if obs_ym in series_map and prev_ym in series_map and series_map[prev_ym] > 0:
        return series_map[obs_ym] / series_map[prev_ym] - 1.0
    return None


def _target_weight(
    mode: str, r_g: float | None, i_g: float | None, trend_up: bool
) -> tuple[bool, float]:
    """Resolve recession flag and target SPY weight for one variant.

    Args:
        mode: Macro-gate mode name.
        r_g: Retail sales growth rate or None.
        i_g: Industrial production growth rate or None.
        trend_up: Whether price exceeds its moving average.
    """
    r_neg, i_neg = (r_g is not None and r_g < 0.0), (i_g is not None and i_g < 0.0)
    if mode == "or":
        rec = r_neg or i_neg
        return rec, (1.0 if (not rec or trend_up) else 0.0)
    if mode == "and":
        rec = r_neg and i_neg
        return rec, (1.0 if (not rec or trend_up) else 0.0)
    if mode == "rrsfs":
        return r_neg, (1.0 if (not r_neg or trend_up) else 0.0)
    if mode == "indpro":
        return i_neg, (1.0 if (not i_neg or trend_up) else 0.0)
    if mode == "none":
        return True, (1.0 if trend_up else 0.0)
    if mode == "macro_only":
        rec = r_neg or i_neg
        return rec, (0.0 if rec else 1.0)
    raise ValueError(f"unknown macro_mode: {mode}")


def simulate_strategy(  # long-function: full daily and monthly simulation loop
    grid: dict[str, Any],
    rrsfs_rev: dict[str, float],
    rrsfs_snaps: list[dict[str, float]],
    indpro_rev: dict[str, float],
    indpro_snaps: list[dict[str, float]],
    *,
    macro_mode: str = "or",
    lookback_months: int = 12,
    sma_months: int = 10,
    extra_lag: int = 0,
    revised_mode: bool = False,
    cash_earns_bills: bool = True,
    cost_bps: float = COST_BPS,
    start_date: str = START_DATE,
) -> dict[str, Any]:
    """Simulate a monthly-rebalanced GTT-family rule at daily and monthly resolution.

    Args:
        grid: Precomputed daily and month-end market grid.
        rrsfs_rev: Revised RRSFS series by observation month.
        rrsfs_snaps: Point-in-time RRSFS snapshots per month-end.
        indpro_rev: Revised INDPRO series by observation month.
        indpro_snaps: Point-in-time INDPRO snapshots per month-end.
        macro_mode: Macro gate mode.
        lookback_months: Macro growth lookback in months.
        sma_months: Price moving-average window in months.
        extra_lag: Extra release lag in months.
        revised_mode: True to read revised series instead of ALFRED vintages.
        cash_earns_bills: True to accrue DTB3 on cash, False for 0% cash.
        cost_bps: One-way switch cost in basis points.
        start_date: Earliest decision date (YYYY-MM-DD).
    """
    days, d_spy_all, d_rf_all = grid["days"], grid["daily_spy"], grid["daily_rf"]
    # Evaluate signals on each month-end close, then compound daily returns across the next month.
    months, me_idx, me_dates, me_closes = (
        grid["months"],
        grid["me_indices"],
        grid["me_dates"],
        grid["me_closes"],
    )
    decisions: list[dict[str, Any]] = []
    for m_i, ym in enumerate(months):
        if me_dates[m_i] < start_date or m_i + 1 >= len(months) or m_i + 1 < sma_months:
            continue
        trend_up = me_closes[m_i] > statistics.fmean(me_closes[m_i + 1 - sma_months : m_i + 1])
        r_map = rrsfs_rev if revised_mode else rrsfs_snaps[m_i]
        i_map = indpro_rev if revised_mode else indpro_snaps[m_i]
        r_g = _macro_growth(r_map, ym, lookback_months, extra_lag, revised_mode)
        i_g = _macro_growth(i_map, ym, lookback_months, extra_lag, revised_mode)
        rec, w = _target_weight(macro_mode, r_g, i_g, trend_up)
        decisions.append(
            {
                "ym": ym,
                "date": me_dates[m_i],
                "me_idx": me_idx[m_i],
                "next_me_idx": me_idx[m_i + 1],
                "recession": rec,
                "trend_up": trend_up,
                "weight": w,
                "rrsfs_g": r_g,
                "indpro_g": i_g,
            }
        )

    d_dates, d_ret, d_rf, d_spy, d_w = [], [], [], [], []
    m_months, m_dates, m_ret, m_rf, m_spy, m_w = [], [], [], [], [], []
    prev_w, switches = 0.0, 0
    for dec in decisions:
        w = dec["weight"]
        traded = abs(w - prev_w)
        if prev_w != w and m_months:
            switches += 1
        cost = traded * (cost_bps / 10_000.0) if m_months else 0.0
        prev_w = w
        eq_s, eq_f, eq_b = 1.0 - cost, 1.0, 1.0
        for idx in range(dec["me_idx"] + 1, dec["next_me_idx"] + 1):
            rs, rf = d_spy_all[idx], d_rf_all[idx]
            rc = rf if cash_earns_bills else 0.0
            rd = w * rs + (1.0 - w) * rc
            if idx == dec["me_idx"] + 1 and cost > 0.0:
                rd = (1.0 - cost) * (1.0 + rd) - 1.0
            d_dates.append(days[idx])
            d_ret.append(rd)
            d_rf.append(rf)
            d_spy.append(rs)
            d_w.append(w)
            eq_s *= 1.0 + (w * rs + (1.0 - w) * rc)
            eq_f *= 1.0 + rf
            eq_b *= 1.0 + rs
        end_i = dec["next_me_idx"]
        m_months.append(days[end_i][:7])
        m_dates.append(days[end_i])
        m_ret.append(eq_s - 1.0)
        m_rf.append(eq_f - 1.0)
        m_spy.append(eq_b - 1.0)
        m_w.append(w)
    return {
        "decisions": decisions,
        "switches": switches,
        "d_dates": d_dates,
        "d_ret": d_ret,
        "d_rf": d_rf,
        "d_spy": d_spy,
        "d_weights": d_w,
        "m_months": m_months,
        "m_dates": m_dates,
        "m_ret": m_ret,
        "m_rf": m_rf,
        "m_spy": m_spy,
        "m_weights": m_w,
    }


def summary_stats(  # long-function: summary metrics and CAPM alpha
    dates: list[str],
    ret: list[float],
    rf: list[float],
    spy: list[float],
    weights: list[float],
    *,
    periods_per_year: int = 252,
    start: str | None = None,
    end: str | None = None,
) -> dict[str, Any]:
    """Compute performance metrics, moments, and CAPM alpha on a date slice.

    Args:
        dates: Period end dates.
        ret: Strategy returns.
        rf: Risk-free bill returns.
        spy: Benchmark SPY returns.
        weights: Equity exposure weights.
        periods_per_year: Annualisation factor (252 daily, 12 monthly).
        start: Optional inclusive start date.
        end: Optional exclusive end date.
    """
    idx = [
        i for i, d in enumerate(dates) if (start is None or d >= start) and (end is None or d < end)
    ]
    # Slice returns to the requested window before computing excess Sharpe and CAPM alpha.
    r, f, s, w = (
        [ret[i] for i in idx],
        [rf[i] for i in idx],
        [spy[i] for i in idx],
        [weights[i] for i in idx],
    )
    ex = [ri - fi for ri, fi in zip(r, f, strict=True)]
    spy_ex = [si - fi for si, fi in zip(s, f, strict=True)]
    n, years = len(r), len(r) / periods_per_year
    cagr = math.prod(1.0 + x for x in r) ** (1.0 / years) - 1.0 if years > 0 else 0.0
    vol = statistics.stdev(r) * math.sqrt(periods_per_year) if n > 1 else 0.0
    raw_sr = (statistics.fmean(r) / statistics.stdev(r)) * math.sqrt(periods_per_year)
    ex_est = metrics.sharpe(ex)
    skew, raw_kurt = metrics.moments(ex)
    x_arr, y_arr = np.asarray(spy_ex, dtype=float), np.asarray(ex, dtype=float)
    vx = float(np.var(x_arr, ddof=0))
    beta = float(np.mean((x_arr - x_arr.mean()) * (y_arr - y_arr.mean()))) / vx if vx > 0 else 0.0
    a_ser = y_arr - beta * x_arr
    lrv_a = metrics.long_run_variance(a_ser.tolist(), lags=min(5, n - 1))
    return {
        "n": n,
        "years": round(years, 2),
        "cagr": cagr,
        "vol": vol,
        "raw_sharpe": raw_sr,
        "excess_sharpe": ex_est.value * math.sqrt(periods_per_year),
        "excess_sharpe_se": ex_est.se * math.sqrt(periods_per_year),
        "spy_excess_sharpe": metrics.sharpe(spy_ex).value * math.sqrt(periods_per_year),
        "max_drawdown": metrics.max_drawdown(r),
        "skew": skew,
        "excess_kurtosis": raw_kurt - 3.0,
        "raw_kurtosis": raw_kurt,
        "lag1_autocorr": metrics.lag1(ex),
        "exposure": statistics.fmean(w),
        "beta": beta,
        "alpha_ann": float(a_ser.mean()) * periods_per_year,
        "alpha_sharpe": (float(a_ser.mean()) / float(a_ser.std(ddof=1)))
        * math.sqrt(periods_per_year)
        if float(a_ser.std(ddof=1)) > 0
        else 0.0,
        "alpha_nw_t": float(a_ser.mean()) / math.sqrt(lrv_a / n) if lrv_a > 0 else 0.0,
    }


def library_sharpe_variance() -> dict[str, Any]:
    """Measure empirical cross-sectional Sharpe-ratio variance across recorded backtests."""
    ann: list[float] = []
    for p in sorted((ROOT / "backtests").glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        sn = data.get("strategy, net", {})
        val = sn.get("sharpe") if isinstance(sn, dict) else None
        if isinstance(val, (int, float)) and math.isfinite(val) and -5.0 < val < 5.0:
            ann.append(float(val))
    var_ann = statistics.variance(ann)
    return {
        "count": len(ann),
        "mean_ann_sharpe": statistics.fmean(ann),
        "std_ann_sharpe": math.sqrt(var_ann),
        "var_ann_sharpe": var_ann,
        "var_monthly_sharpe": var_ann / 12.0,
        "var_daily_sharpe": var_ann / 252.0,
    }


def beta_alpha_series(ret_ex: list[float], bench_ex: list[float]) -> list[float]:
    """Regress out CAPM beta on excess returns, matching verdict.py's StepM input.

    Args:
        ret_ex: Strategy excess returns.
        bench_ex: Benchmark excess returns.
    """
    x, y = np.asarray(bench_ex, dtype=float), np.asarray(ret_ex, dtype=float)
    vx = float(np.var(x, ddof=0))
    beta = float(np.mean((x - x.mean()) * (y - y.mean()))) / vx if vx > 0 else 0.0
    return (y - beta * x).tolist()
