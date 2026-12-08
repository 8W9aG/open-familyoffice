"""Summary, event-study, subgroup, and quarterly wealth analysis for #812."""

from __future__ import annotations

import math
import statistics
from collections import defaultdict
from statistics import NormalDist
from typing import Any

import numpy as np
from market_psychology_data import EMOTION_ORDER, EMOTION_SPECS, EmotionData, MarketData

LONG_EMOTIONS = ("fear", "anger", "disgust", "sadness", "surprise")
ND = NormalDist()


def nw_se(xs: list[float], lag: int | None = None) -> float:
    """Compute the Newey-West HAC standard error of the sample mean.

    Args:
        xs: Time-ordered sample observations.
        lag: Bartlett truncation lag, or ``None`` for the Newey-West plug-in rule.

    Returns:
        The HAC standard error, or ``nan`` when fewer than two observations exist.
    """
    n = len(xs)
    if n < 2:
        return math.nan
    arr = np.asarray(xs, dtype=float)
    d = arr - float(arr.mean())
    if lag is None:
        lag = int(math.floor(4.0 * (n / 100.0) ** (2.0 / 9.0)))
    var = float(np.dot(d, d) / n)
    for k in range(1, min(lag, n - 1) + 1):
        w = 1.0 - k / (lag + 1.0)
        var += 2.0 * w * float(np.dot(d[k:], d[:-k]) / n)
    return math.sqrt(max(var, 0.0) / n)


def mean_hac(xs: list[float], side: str = "two", lag: int | None = None) -> dict[str, Any]:
    """Compute mean, Newey-West HAC standard error, t-stat, p-value, and 95% CI.

    Args:
        xs: Time-ordered sample observations.
        side: Test direction: ``"two"``, ``"pos"``, or ``"neg"``.
        lag: Bartlett truncation lag, or ``None`` for plug-in lag.

    Returns:
        Dictionary of summary inference statistics.
    """
    n = len(xs)
    if n < 2:
        return {"n": n, "mean": math.nan, "se": math.nan, "t": math.nan, "p": math.nan}
    mu, se = float(np.mean(xs)), nw_se(xs, lag=lag)
    t = mu / se if se > 0 else 0.0
    p = (
        1.0 - ND.cdf(t)
        if side == "pos"
        else (ND.cdf(t) if side == "neg" else 2.0 * (1.0 - ND.cdf(abs(t))))
    )
    half = 1.959963984540054 * se
    return {"n": n, "mean": mu, "se": se, "t": t, "p": p, "ci95": [mu - half, mu + half]}


def _corr_matrix(cols: dict[str, list[float]], keys: list[str]) -> dict[str, dict[str, float]]:
    """Build a nested Pearson correlation dictionary for ``keys``.

    Args:
        cols: Mapping from column names to equal-length numeric lists.
        keys: Ordered column names to correlate.

    Returns:
        Nested mapping ``corr[k1][k2]``.
    """
    mat = np.corrcoef([cols[k] for k in keys])
    return {k1: {k2: float(mat[i, j]) for j, k2 in enumerate(keys)} for i, k1 in enumerate(keys)}


def _rank_slice(rows: list[dict[str, Any]], emo: str) -> list[dict[str, Any]]:
    """Extract compact ticker-mean records from a ranked slice.

    Args:
        rows: Ordered ticker profiles.
        emo: Emotion key.

    Returns:
        List of ``{ticker, mean, days}`` dictionaries.
    """
    return [
        {"ticker": p["ticker"], "mean": p["means"][emo], "days": p["mention_days"]} for p in rows
    ]


def summarize_emotions(
    emo_data: EmotionData,
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, dict[str, float]],
    dict[str, dict[str, float]],
]:
    """Compute per-emotion summaries, revealed boredom ranking, and correlation matrices.

    Args:
        emo_data: Aggregated GDELT emotion data.

    Returns:
        Tuple of ``(emotion_summaries, most_boring, daily_corr, wiki_corr)``.
    """
    well = [p for p in emo_data.ticker_profiles if p["mention_days"] >= 200]
    summaries: list[dict[str, Any]] = []
    # Restrict cross-ticker rankings to well-covered equities (>= 200 mention-days).
    for e in EMOTION_ORDER:
        arr = np.asarray(emo_data.pooled_cols[e], dtype=float)
        tk_means = [p["means"][e] for p in well if math.isfinite(p["means"][e])]
        ranked = sorted(well, key=lambda p: p["means"][e], reverse=True)
        summaries.append(
            {
                "emotion": e,
                "pooled_mean": float(arr.mean()),
                "pooled_sd": float(arr.std(ddof=1)),
                "pooled_median": float(np.median(arr)),
                "pooled_p95": float(np.percentile(arr, 95)),
                "ticker_mean_sd": float(statistics.stdev(tk_means)),
                "total_jumps": sum(p["jumps"][e] for p in emo_data.ticker_profiles),
                "top5": _rank_slice(ranked[:5], e),
                "bottom5": _rank_slice(ranked[-5:], e),
            }
        )
    valid = [p for p in emo_data.ticker_profiles if math.isfinite(p["realised_vol"])]
    by_m = {p["ticker"]: i for i, p in enumerate(sorted(valid, key=lambda p: p["mention_days"]))}
    by_v = {p["ticker"]: i for i, p in enumerate(sorted(valid, key=lambda p: p["realised_vol"]))}
    bored = sorted(valid, key=lambda p: by_m[p["ticker"]] + by_v[p["ticker"]])[:8]
    keys = ("ticker", "name", "mention_days", "mean_daily_mentions", "realised_vol")
    most_boring = [{k: p[k] for k in keys} for p in bored]
    corr_keys = [*EMOTION_ORDER, "log_mentions", "lm_negative", "lm_positive", "lm_uncertainty"]
    wiki_keys = [*EMOTION_ORDER, "log_mentions", "log_wiki", "abn_wiki"]
    return (
        summaries,
        most_boring,
        _corr_matrix(emo_data.pooled_cols, corr_keys),
        _corr_matrix(emo_data.pooled_wiki_cols, wiki_keys),
    )


def _window_abnormal(
    mkt: MarketData, ticker: str, p_idx: int, step: int, horizon: int
) -> float | None:
    """Compute cumulative ticker return minus 1/N over a pre- or post-jump window.

    Args:
        mkt: Loaded market returns and calendar.
        ticker: Equity symbol.
        p_idx: Index of the first public trading bar in ``mkt.cal_dates``.
        step: Direction of the window (``-1`` for pre-jump, ``+1`` for post-jump).
        horizon: Window length in trading days.

    Returns:
        Cumulative abnormal return, or ``None`` if any day lacks data.
    """
    indices = [p_idx + step * j for j in range(1, horizon + 1)]
    if any(i < 0 or i >= len(mkt.cal_dates) for i in indices):
        return None
    dates = [mkt.cal_dates[i] for i in indices]
    if not all(d in mkt.tk_ret[ticker] for d in dates):
        return None
    c_tk = math.prod(1.0 + mkt.tk_ret[ticker][d] for d in dates) - 1.0
    c_ew = math.prod(1.0 + mkt.ew_ret[d] for d in dates) - 1.0
    return c_tk - c_ew


def run_event_study(mkt: MarketData, emo_data: EmotionData) -> list[dict[str, Any]]:
    """Run date-portfolio pre-jump and post-jump abnormal-return tests per emotion.

    Args:
        mkt: Loaded market returns and calendar.
        emo_data: Aggregated jump events.

    Returns:
        One event-study summary row per emotion.
    """
    rows: list[dict[str, Any]] = []
    specs = (
        ("pre_1d", -1, 1),
        ("pre_5d", -1, 5),
        ("post_1d", 1, 1),
        ("post_5d", 1, 5),
        ("post_21d", 1, 21),
    )
    lags = {"pre_1d": None, "pre_5d": 5, "post_1d": None, "post_5d": 5, "post_21d": 21}
    # Aggregate events by public date first so concurrent tickers do not inflate t-statistics.
    for emo, side in EMOTION_SPECS:
        buckets: dict[str, dict[str, list[float]]] = {k: defaultdict(list) for k in lags}
        for _, pub_day, t in emo_data.jump_events[emo]:
            if pub_day not in mkt.date_to_i:
                continue
            p_idx = mkt.date_to_i[pub_day]
            for name, step, horizon in specs:
                if (val := _window_abnormal(mkt, t, p_idx, step, horizon)) is not None:
                    buckets[name][pub_day].append(val)
        row: dict[str, Any] = {
            "emotion": emo,
            "expected_sign": side,
            "total_events": len(emo_data.jump_events[emo]),
        }
        for name, lag in lags.items():
            ordered = [statistics.fmean(buckets[name][d]) for d in sorted(buckets[name])]
            row[name] = mean_hac(ordered, side="two", lag=lag)
        rows.append(row)
    return rows


def _tercile_bucket_row(
    grp_name: str,
    grp_emos: tuple[str, ...],
    tname: str,
    tset: set[str],
    bound: list[int],
    mkt: MarketData,
    emo_data: EmotionData,
) -> dict[str, Any]:
    """Compute one coverage-tercile subgroup row over a group of emotions.

    Args:
        grp_name: Group identifier.
        grp_emos: Emotions pooled into the group.
        tname: Tercile name (``"low"``, ``"mid"``, or ``"high"``).
        tset: Tickers belonging to this tercile.
        bound: ``[min_days, max_days, count]`` summary of the tercile.
        mkt: Loaded market returns and calendar.
        emo_data: Aggregated jump events.

    Returns:
        Subgroup summary dictionary for this group and tercile.
    """
    p5_d: dict[str, list[float]] = defaultdict(list)
    p21_d: dict[str, list[float]] = defaultdict(list)
    # Date-portfolio average events within each coverage bucket before HAC inference.
    for emo in grp_emos:
        for _, pub_day, t in emo_data.jump_events[emo]:
            if t not in tset or pub_day not in mkt.date_to_i:
                continue
            p_idx = mkt.date_to_i[pub_day]
            if (v5 := _window_abnormal(mkt, t, p_idx, 1, 5)) is not None:
                p5_d[pub_day].append(v5)
            if (v21 := _window_abnormal(mkt, t, p_idx, 1, 21)) is not None:
                p21_d[pub_day].append(v21)
    s5 = [statistics.fmean(p5_d[d]) for d in sorted(p5_d)]
    s21 = [statistics.fmean(p21_d[d]) for d in sorted(p21_d)]
    return {
        "split": "coverage_tercile",
        "group": grp_name,
        "bucket": tname,
        "bounds": bound,
        "post_5d": mean_hac(s5, side="two", lag=5),
        "post_21d": mean_hac(s21, side="two", lag=21),
    }


def _coverage_tercile_subgroups(mkt: MarketData, emo_data: EmotionData) -> list[dict[str, Any]]:
    """Compute exploratory post-jump abnormal returns by news-coverage tercile.

    Args:
        mkt: Loaded market returns and calendar.
        emo_data: Aggregated emotion profiles and jump events.

    Returns:
        List of coverage-tercile subgroup rows.
    """
    jumpable = sorted(
        [p for p in emo_data.ticker_profiles if p["can_jump"]], key=lambda p: p["mention_days"]
    )
    n_j = len(jumpable)
    # Split jump-eligible tickers into equal coverage terciles by total mention-days.
    terciles = {
        "low": {p["ticker"] for p in jumpable[: n_j // 3]},
        "mid": {p["ticker"] for p in jumpable[n_j // 3 : 2 * n_j // 3]},
        "high": {p["ticker"] for p in jumpable[2 * n_j // 3 :]},
    }
    days_map = emo_data.emotion_days_by_ticker
    bounds = {
        k: [min(days_map[t] for t in s), max(days_map[t] for t in s), len(s)]
        for k, s in terciles.items()
    }
    groups = (
        ("negative_4", ("fear", "anger", "disgust", "sadness")),
        ("positive_2", ("joy", "anticipation")),
    )
    return [
        _tercile_bucket_row(grp_name, grp_emos, tname, tset, bounds[tname], mkt, emo_data)
        for grp_name, grp_emos in groups
        for tname, tset in terciles.items()
    ]


def _vix_split(
    grp_name: str,
    sids: list[str],
    common_d: list[str],
    vix_med: float,
    mkt: MarketData,
    gross_daily: dict[str, dict[str, float]],
    net_daily: dict[str, dict[str, float]],
) -> list[dict[str, Any]]:
    """Split one strategy basket by prior-day VIX median.

    Args:
        grp_name: Basket label.
        sids: Strategy identifiers in the basket.
        common_d: Common trading dates across ``sids``.
        vix_med: Median prior-day VIX over the 5-day sample.
        mkt: Loaded market returns and VIX series.
        gross_daily: Daily zero-cost strategy returns.
        net_daily: Daily net strategy returns.

    Returns:
        Two VIX-regime subgroup rows (``low_vix`` and ``high_vix``).
    """
    is_long = "long" in grp_name
    out: list[dict[str, Any]] = []
    # Match each basket against long 1/N or short 1/N plus bill collateral.
    for regime in ("low_vix", "high_vix"):
        days = [
            d
            for d in common_d
            if math.isfinite(v := mkt.vix_prev.get(d, math.nan))
            and ((regime == "low_vix" and v <= vix_med) or (regime == "high_vix" and v > vix_med))
        ]
        bench = {
            d: (mkt.ew_ret[d] if is_long else -mkt.ew_ret[d] + mkt.bt_bills_by_date.get(d, 0.0))
            for d in days
        }
        g_ex = [statistics.fmean(gross_daily[s][d] for s in sids) - bench[d] for d in days]
        n_ex = [statistics.fmean(net_daily[s][d] for s in sids) - bench[d] for d in days]
        out.append(
            {
                "split": "vix_regime",
                "group": grp_name,
                "bucket": regime,
                "vix_median": vix_med,
                "gross_vs_ew_day": mean_hac(g_ex, side="two"),
                "net_vs_ew_day": mean_hac(n_ex, side="two"),
            }
        )
    return out


def _year_split(
    grp_name: str,
    sids: list[str],
    common_d: list[str],
    mkt: MarketData,
    gross_daily: dict[str, dict[str, float]],
    net_daily: dict[str, dict[str, float]],
) -> list[dict[str, Any]]:
    """Split one strategy basket by calendar year (2023 to 2026).

    Args:
        grp_name: Basket label.
        sids: Strategy identifiers in the basket.
        common_d: Common trading dates across ``sids``.
        mkt: Loaded market returns and SPY returns.
        gross_daily: Daily zero-cost strategy returns.
        net_daily: Daily net strategy returns.

    Returns:
        Four calendar-year subgroup rows.
    """
    is_long = "long" in grp_name
    out: list[dict[str, Any]] = []
    # Evaluate excess daily returns against both 1/N and SPY inside each calendar year.
    for yr in ("2023", "2024", "2025", "2026"):
        days = [d for d in common_d if d.startswith(yr)]
        bench = {
            d: (mkt.ew_ret[d] if is_long else -mkt.ew_ret[d] + mkt.bt_bills_by_date.get(d, 0.0))
            for d in days
        }
        gm = [statistics.fmean(gross_daily[s][d] for s in sids) for d in days]
        nm = [statistics.fmean(net_daily[s][d] for s in sids) for d in days]
        out.append(
            {
                "split": "calendar_year",
                "group": grp_name,
                "bucket": yr,
                "gross_vs_ew_day": mean_hac(
                    [g - bench[d] for g, d in zip(gm, days, strict=True)], side="two"
                ),
                "net_vs_ew_day": mean_hac(
                    [n - bench[d] for n, d in zip(nm, days, strict=True)], side="two"
                ),
                "gross_vs_spy_day": mean_hac(
                    [g - mkt.bt_spy_by_date[d] for g, d in zip(gm, days, strict=True)], side="two"
                ),
                "net_vs_spy_day": mean_hac(
                    [n - mkt.bt_spy_by_date[d] for n, d in zip(nm, days, strict=True)], side="two"
                ),
            }
        )
    return out


def run_subgroups(
    mkt: MarketData,
    emo_data: EmotionData,
    gross_daily: dict[str, dict[str, float]],
    net_daily: dict[str, dict[str, float]],
) -> tuple[list[dict[str, Any]], float]:
    """Compute exploratory splits by coverage tercile, VIX regime, and calendar year.

    Args:
        mkt: Loaded market returns and VIX series.
        emo_data: Aggregated jump events.
        gross_daily: Daily zero-cost strategy return series.
        net_daily: Daily net strategy return series.

    Returns:
        Tuple of ``(subgroup_rows, vix_median)``.
    """
    out = _coverage_tercile_subgroups(mkt, emo_data)
    vix_vals = [
        mkt.vix_prev[d] for d in mkt.bt_dates_5d if math.isfinite(mkt.vix_prev.get(d, math.nan))
    ]
    vix_med = statistics.median(vix_vals) if vix_vals else math.nan
    baskets = (
        ("long_21d_5", [f"emotion-{e}-jump-21d" for e in LONG_EMOTIONS]),
        ("long_5d_5", [f"emotion-{e}-jump-5d" for e in LONG_EMOTIONS]),
        ("short_21d_2", ["emotion-joy-jump-21d", "emotion-anticipation-jump-21d"]),
    )
    for grp_name, sids in baskets:
        common_d = sorted(set.intersection(*(set(gross_daily[s]) for s in sids)))
        out.extend(_vix_split(grp_name, sids, common_d, vix_med, mkt, gross_daily, net_daily))
        out.extend(_year_split(grp_name, sids, common_d, mkt, gross_daily, net_daily))
    return out, vix_med


def _q_label(d: str) -> str:
    """Return the calendar quarter label ``YYYY-QN`` for an ISO date string.

    Args:
        d: ISO date string ``YYYY-MM-DD``.

    Returns:
        Quarter label such as ``"2023-Q2"``.
    """
    return f"{d[:4]}-Q{(int(d[5:7]) - 1) // 3 + 1}"


def build_quarterly_wealth(
    mkt: MarketData,
    gross_daily: dict[str, dict[str, float]],
    net_daily: dict[str, dict[str, float]],
) -> tuple[list[dict[str, Any]], list[str]]:
    """Compute quarter-by-quarter cumulative wealth for the five long strategies vs 1/N.

    Args:
        mkt: Loaded market returns and SPY returns.
        gross_daily: Daily zero-cost strategy return series.
        net_daily: Daily net strategy return series.

    Returns:
        Tuple of ``(buildup_rows, common_dates)``.
    """
    long5 = [f"emotion-{e}-jump-5d" for e in LONG_EMOTIONS]
    long21 = [f"emotion-{e}-jump-21d" for e in LONG_EMOTIONS]
    common = sorted(set.intersection(*(set(gross_daily[s]) for s in [*long5, *long21])))
    eq_g5 = eq_n5 = eq_g21 = eq_n21 = eq_ew = eq_spy = 1.0
    rows: list[dict[str, Any]] = []
    # Record compounded wealth at the close of every calendar quarter for the animated figure.
    for i, d in enumerate(common):
        eq_g5 *= 1.0 + statistics.fmean(gross_daily[s][d] for s in long5)
        eq_n5 *= 1.0 + statistics.fmean(net_daily[s][d] for s in long5)
        eq_g21 *= 1.0 + statistics.fmean(gross_daily[s][d] for s in long21)
        eq_n21 *= 1.0 + statistics.fmean(net_daily[s][d] for s in long21)
        eq_ew *= 1.0 + mkt.ew_ret[d]
        eq_spy *= 1.0 + mkt.bt_spy_by_date[d]
        if i == len(common) - 1 or _q_label(common[i + 1]) != _q_label(d):
            rows.append(
                {
                    "quarter": _q_label(d),
                    "date": d,
                    "days": i + 1,
                    "gross_5d": eq_g5 - 1.0,
                    "net_5d": eq_n5 - 1.0,
                    "gross_21d": eq_g21 - 1.0,
                    "net_21d": eq_n21 - 1.0,
                    "ew_132": eq_ew - 1.0,
                    "spy": eq_spy - 1.0,
                    "gross_5d_vs_ew": eq_g5 / eq_ew - 1.0,
                    "net_5d_vs_ew": eq_n5 / eq_ew - 1.0,
                    "gross_21d_vs_ew": eq_g21 / eq_ew - 1.0,
                    "net_21d_vs_ew": eq_n21 / eq_ew - 1.0,
                }
            )
    return rows, common
