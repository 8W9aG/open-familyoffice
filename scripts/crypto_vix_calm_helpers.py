"""Statistical and aggregation helpers for the crypto-vix-calm paper."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from open_familyoffice.evaluation.stats import metrics

PER_YEAR = 365.0
SQRT_YEAR = math.sqrt(PER_YEAR)
Z_POWER_80 = 1.6448536269514722 + 0.8416212335729143
EULER_GAMMA = 0.5772156649015329


def norm_cdf(x: float) -> float:
    """Return the standard normal cumulative distribution function at x.

    Args:
        x: Standard normal z-score.
    """
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:  # long-function: Acklam normal quantile rational approximation
    """Return the Acklam approximation of the standard normal quantile.

    Args:
        p: Probability strictly between 0 and 1.
    """
    a = (
        -39.69683028665376,
        220.9460984245205,
        -275.9285104469687,
        138.3577518672690,
        -30.66479806614716,
        2.506628277459239,
    )
    b = (
        -54.47609879822406,
        161.5858368580409,
        -155.6989798598866,
        66.80131188771972,
        -13.28068155288572,
    )
    c = (
        -0.007784894002430293,
        -0.3223964580411365,
        -2.400758277161838,
        -2.549732539343734,
        4.374664141464968,
        2.938163982698783,
    )
    d = (0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416)
    # Rational polynomial split into lower tail, central region, and upper tail.
    pl, ph = 0.02425, 1.0 - 0.02425
    if p < pl:
        q = math.sqrt(-2.0 * math.log(p))
        num = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q) + c[5]
        den = ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q) + 1.0
        return num / den
    if p <= ph:
        q = p - 0.5
        r = q * q
        num = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q
        den = (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r) + 1.0
        return num / den
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    num = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q) + c[5]
    den = ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q) + 1.0
    return -num / den


def dsr_value(
    sr_daily: float, n: int, skew: float, kurt: float, n_trials: int, sr_std_daily: float
) -> float:
    """Compute Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio.

    Args:
        sr_daily: Observed daily Sharpe ratio over bills.
        n: Number of daily observations.
        skew: Sample skewness of daily excess returns.
        kurt: Sample kurtosis (non-excess, normal = 3) of daily excess returns.
        n_trials: Effective number of independent trials.
        sr_std_daily: Cross-sectional standard deviation of daily Sharpe ratios.
    """
    if n_trials <= 1 or sr_std_daily <= 0.0:
        sr0 = 0.0
    else:
        z1 = norm_ppf(1.0 - 1.0 / n_trials)
        z2 = norm_ppf(1.0 - 1.0 / (n_trials * math.e))
        sr0 = sr_std_daily * ((1.0 - EULER_GAMMA) * z1 + EULER_GAMMA * z2)
    denom = math.sqrt(
        max(1e-12, 1.0 - skew * sr_daily + ((kurt - 1.0) / 4.0) * sr_daily * sr_daily)
    )
    z = (sr_daily - sr0) * math.sqrt(max(1, n - 1)) / denom
    return norm_cdf(z)


def moments(x: np.ndarray) -> tuple[float, float, float]:
    """Return (skewness, kurtosis, lag1_autocorr) of a 1D return array.

    Args:
        x: 1D numpy array of returns.
    """
    m = float(np.mean(x))
    s = float(np.std(x, ddof=1))
    if s <= 0.0 or len(x) < 4:
        return 0.0, 3.0, 0.0
    z = (x - m) / s
    skew = float(np.mean(z**3))
    kurt = float(np.mean(z**4))
    ac1 = float(np.corrcoef(x[:-1], x[1:])[0, 1]) if len(x) > 2 else 0.0
    return skew, kurt, ac1


def summarize_series(  # long-function: computes 16 summary metrics
    r: np.ndarray, bills: np.ndarray
) -> dict[str, Any]:
    """Compute performance metrics for a daily return series over bills.

    Args:
        r: Daily gross or net return array.
        bills: Daily three-month Treasury bill return array.
    """
    # Excess returns over bills drive both naive and Lo-adjusted Sharpe ratios.
    es = r - bills
    n = len(r)
    wealth = float(np.prod(1.0 + r))
    years = n / PER_YEAR
    cagr = wealth ** (1.0 / years) - 1.0 if years > 0 else 0.0
    vol = float(np.std(r, ddof=1) * SQRT_YEAR) if n > 1 else 0.0
    es_std = float(np.std(es, ddof=1)) if n > 1 else 0.0
    sr_daily = float(np.mean(es) / es_std) if es_std > 0 else 0.0
    sr_naive = sr_daily * SQRT_YEAR
    sr_raw = float(np.mean(r) / np.std(r, ddof=1) * SQRT_YEAR) if vol > 0 else 0.0
    es_list = es.tolist()
    eta = float(metrics.annual(es_list, int(PER_YEAR))) if n > 2 else SQRT_YEAR
    sr_lo = float(metrics.sharpe(es_list).value * eta) if n > 2 else sr_naive
    down = np.minimum(es, 0.0)
    down_std = float(np.sqrt(np.mean(down**2)) * SQRT_YEAR)
    sortino = float(np.mean(es) * PER_YEAR / down_std) if down_std > 0 else 0.0
    # Compute drawdown from cumulative wealth and Lo's autocorrelation adjustment.
    eq = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float(np.min(eq / peak - 1.0)) if n > 0 else 0.0
    skew, kurt, ac1 = moments(es)
    lo_se = math.sqrt((1.0 + 0.5 * sr_naive * sr_naive) / max(1e-6, years))
    return {
        "n": n,
        "wealth": wealth,
        "cagr": cagr,
        "vol": vol,
        "sharpe_daily": sr_daily,
        "sharpe_naive": sr_naive,
        "sharpe_lo": sr_lo,
        "sharpe_raw": sr_raw,
        "sortino": sortino,
        "max_dd": mdd,
        "mean_daily_excess": float(np.mean(es)),
        "skew": skew,
        "kurt": kurt,
        "lag1_ac": ac1,
        "eta": eta,
        "lo_se": lo_se,
    }


def newey_west_t(diff: np.ndarray, lags: int = 10) -> tuple[float, float]:
    """Compute the Newey-West HAC t-statistic and two-sided normal p-value.

    Args:
        diff: Daily return difference series.
        lags: Bartlett kernel lag truncation.
    """
    n = len(diff)
    mu = float(np.mean(diff))
    xc = diff - mu
    var_lr = float(np.dot(xc, xc) / n)
    for lag in range(1, min(lags, n - 1) + 1):
        w = 1.0 - lag / (lags + 1.0)
        var_lr += 2.0 * w * float(np.dot(xc[lag:], xc[:-lag]) / n)
    t_stat = mu / math.sqrt(max(1e-18, var_lr / n))
    return t_stat, 2.0 * (1.0 - norm_cdf(abs(t_stat)))


def circular_block_bootstrap_diff(
    es_a: np.ndarray, es_b: np.ndarray, block: int = 30, draws: int = 5000, seed: int = 0
) -> dict[str, float]:
    """Paired circular-block bootstrap for annualized Sharpe ratio difference.

    Args:
        es_a: Excess daily returns of strategy A.
        es_b: Excess daily returns of strategy B.
        block: Circular block length in days.
        draws: Number of bootstrap replicates.
        seed: Random number generator seed.
    """
    # Draw paired circular blocks so serial dependence and cross-correlation stay intact.
    n = len(es_a)
    rng = np.random.default_rng(seed)
    n_blocks = math.ceil(n / block)
    offsets = np.arange(block)
    diffs = np.empty(draws, dtype=float)
    # Resample paired blocks with wrap-around to keep serial dependence intact.
    for i in range(draws):
        starts = rng.integers(0, n, size=n_blocks)
        idx = (starts[:, None] + offsets[None, :]).ravel()[:n] % n
        a_s, b_s = es_a[idx], es_b[idx]
        diffs[i] = float(np.mean(a_s) / np.std(a_s, ddof=1) * SQRT_YEAR) - float(
            np.mean(b_s) / np.std(b_s, ddof=1) * SQRT_YEAR
        )
    obs = float(np.mean(es_a) / np.std(es_a, ddof=1) * SQRT_YEAR) - float(
        np.mean(es_b) / np.std(es_b, ddof=1) * SQRT_YEAR
    )
    return {
        "diff": obs,
        "ci_lo": float(np.percentile(diffs, 2.5)),
        "ci_hi": float(np.percentile(diffs, 97.5)),
        "p_le_zero": float(np.mean(diffs <= 0.0)),
    }


def build_trades_and_spells(  # long-function: enumerates trades and out-of-market spells
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    trades: list[list[int]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return records for every inclusive in-market trade and out-of-market spell.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        trades: Inclusive [start, end] index pairs from the backtest JSON.
    """
    # Partition the daily timeline into inclusive in-market trades and cash spells.
    n = len(dates)
    trade_rows: list[dict[str, Any]] = []
    spell_rows: list[dict[str, Any]] = []

    def make_row(kind: str, idx: int, a: int, b: int) -> dict[str, Any]:
        """Build a trade or spell summary row.

        Args:
            kind: Row kind ('trade' or 'spell').
            idx: 1-based sequence index.
            a: Inclusive start index.
            b: Inclusive end index.
        """
        return {
            "kind": kind,
            "index": idx,
            "start": dates[a],
            "end": dates[b],
            "days": b - a + 1,
            "strat_ret": float(np.prod(1.0 + strat[a : b + 1]) - 1.0),
            "bench_ret": float(np.prod(1.0 + bench[a : b + 1]) - 1.0),
            "bills_ret": float(np.prod(1.0 + bills[a : b + 1]) - 1.0),
        }

    # Walk the sorted inclusive trade spans and record every cash gap between them.
    prev_end = -1
    for idx, (a, b) in enumerate(trades, start=1):
        if a > prev_end + 1:
            spell_rows.append(make_row("spell", len(spell_rows) + 1, prev_end + 1, a - 1))
        trade_rows.append(make_row("trade", idx, a, b))
        prev_end = b
    if prev_end < n - 1:
        spell_rows.append(make_row("spell", len(spell_rows) + 1, prev_end + 1, n - 1))
    return trade_rows, spell_rows


def build_monthly_and_placebo(  # long-function: monthly regimes, permutations, and shifts
    dates: list[str],
    strat: np.ndarray,
    bench: np.ndarray,
    bills: np.ndarray,
    in_mkt: np.ndarray,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    """Compute monthly regime splits, permutation tests, and random/shifted gate placebos.

    Args:
        dates: Daily ISO date strings.
        strat: Strategy daily returns.
        bench: Benchmark daily returns.
        bills: Daily Treasury bill returns.
        in_mkt: Boolean in-market mask.
    """
    # Aggregate daily returns by calendar month to match the monthly gate cadence.
    months = sorted({dt[:7] for dt in dates})
    m_rows: list[dict[str, Any]] = []
    for ym in months:
        idx = [i for i, dt in enumerate(dates) if dt[:7] == ym]
        frac = float(np.mean(in_mkt[idx]))
        s_r = float(np.prod(1.0 + strat[idx]) - 1.0)
        b_r = float(np.prod(1.0 + bench[idx]) - 1.0)
        f_r = float(np.prod(1.0 + bills[idx]) - 1.0)
        m_rows.append(
            {
                "kind": "monthly_regime",
                "month": ym,
                "days": len(idx),
                "in_frac": frac,
                "state": "in" if frac >= 0.5 else "out",
                "strat_ret": s_r,
                "bench_ret": b_r,
                "bills_ret": f_r,
                "bench_excess": b_r - f_r,
            }
        )
    summaries: list[dict[str, Any]] = []
    rng = np.random.default_rng(1)
    for wname, pred in [
        ("full", lambda _ym: True),
        ("pre_2020", lambda ym: ym < "2020-01"),
        ("post_2020", lambda ym: ym >= "2020-01"),
        ("pre_iyer", lambda ym: ym <= "2022-01"),
        ("post_iyer", lambda ym: ym > "2022-01"),
    ]:
        sub = [r for r in m_rows if pred(r["month"])]
        ex = np.array([r["bench_excess"] for r in sub], dtype=float)
        st = np.array([r["state"] == "in" for r in sub], dtype=bool)
        b_in, b_out = ex[st], ex[~st]
        gap = float(b_in.mean() - b_out.mean())
        welch = gap / math.sqrt(b_in.var(ddof=1) / len(b_in) + b_out.var(ddof=1) / len(b_out))
        n_in = int(st.sum())
        perm_ge = sum(
            1
            for _ in range(2000)
            if float(ex[(p := rng.permutation(len(ex)))[:n_in]].mean() - ex[p[n_in:]].mean()) >= gap
        )
        shift_ge = 1 + sum(
            1
            for sh in range(1, len(ex))
            if float(ex[(s := np.roll(st, sh))].mean() - ex[~s].mean()) >= gap
        )
        summaries.append(
            {
                "kind": "monthly_summary",
                "window": wname,
                "months": len(sub),
                "in_months": n_in,
                "out_months": len(sub) - n_in,
                "in_mean": float(b_in.mean()),
                "in_median": float(np.median(b_in)),
                "out_mean": float(b_out.mean()),
                "out_median": float(np.median(b_out)),
                "gap": gap,
                "welch_t": welch,
                "perm_p": perm_ge / 2000.0,
                "shift_p": shift_ge / len(ex),
            }
        )
    # Run random monthly permutations and circular shifts to test gate timing.
    b_arr = np.array([r["bench_ret"] for r in m_rows], dtype=float)
    f_arr = np.array([r["bills_ret"] for r in m_rows], dtype=float)
    st_all = np.array([r["state"] == "in" for r in m_rows], dtype=bool)
    n_m, n_in_all = len(m_rows), int(st_all.sum())
    obs_m = np.where(st_all, b_arr, f_arr) - f_arr
    obs_sr = float(obs_m.mean() / obs_m.std(ddof=1) * math.sqrt(12.0))
    ctrl_m = (n_in_all / n_m) * b_arr + (1.0 - n_in_all / n_m) * f_arr
    ctrl_w = float(np.prod(1.0 + ctrl_m))
    obs_w_ratio = float(np.prod(1.0 + np.where(st_all, b_arr, f_arr)) / ctrl_w)
    rng_p = np.random.default_rng(1)
    rand_srs, rand_wr = np.empty(2000, dtype=float), np.empty(2000, dtype=float)
    for i in range(2000):
        mask = np.zeros(n_m, dtype=bool)
        mask[rng_p.choice(n_m, size=n_in_all, replace=False)] = True
        r_m = np.where(mask, b_arr, f_arr)
        ex_m = r_m - f_arr
        rand_srs[i] = float(ex_m.mean() / ex_m.std(ddof=1) * math.sqrt(12.0))
        rand_wr[i] = float(np.prod(1.0 + r_m) / ctrl_w)
    shift_srs = [
        float(
            (ex_s := np.where(np.roll(st_all, sh), b_arr, f_arr) - f_arr).mean()
            / ex_s.std(ddof=1)
            * math.sqrt(12.0)
        )
        for sh in range(1, n_m)
    ]
    shift_ge_obs = sum(1 for v in shift_srs if v >= obs_sr)
    placebo_summary = {
        "kind": "placebo_summary",
        "months": n_m,
        "in_months": n_in_all,
        "obs_monthly_sharpe": obs_sr,
        "obs_wealth_ratio": obs_w_ratio,
        "rand_median": float(np.median(rand_srs)),
        "rand_p5": float(np.percentile(rand_srs, 5)),
        "rand_p95": float(np.percentile(rand_srs, 95)),
        "rand_p_ge_obs": float(np.mean(rand_srs >= obs_sr)),
        "rand_wr_p_ge_obs": float(np.mean(rand_wr >= obs_w_ratio)),
        "shift_count": n_m - 1,
        "shift_ge_obs": shift_ge_obs,
        "shift_p": (shift_ge_obs + 1) / n_m,
        "shift_max": float(max(shift_srs)),
        "shift_values": [round(v, 4) for v in shift_srs],
    }
    counts, edges = np.histogram(rand_srs, bins=24, range=(0.3, 1.8))
    hist_rows = [
        {
            "kind": "placebo_hist",
            "x0": float(edges[i]),
            "x1": float(edges[i + 1]),
            "count": int(counts[i]),
        }
        for i in range(len(counts))
    ]
    return m_rows, summaries, placebo_summary, hist_rows
