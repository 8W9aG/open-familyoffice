"""Empirical study for #812 (Market psychology: news emotions and stock returns).

Writes ``papers/market-psychology/results.jsonl`` from the shared local cache and the 14
recorded pre-registered backtests in ``backtests/emotion-*.json``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from market_psychology_analysis import (  # noqa: E402
    build_quarterly_wealth,
    mean_hac,
    run_event_study,
    run_subgroups,
    summarize_emotions,
)
from market_psychology_data import (  # noqa: E402
    EMOTION_SPECS,
    REPO,
    EmotionData,
    MarketData,
    load_emotion_data,
    load_market_data,
)

OUT = REPO / "papers" / "market-psychology" / "results.jsonl"


def _extract_net_row(
    bt: dict[str, Any], sid: str, emo: str, hold: int, side: str
) -> dict[str, Any]:
    """Extract summary net metrics from a recorded backtest JSON file.

    Args:
        bt: Parsed backtest JSON dictionary.
        sid: Strategy identifier.
        emo: Emotion name.
        hold: Holding window in trading days.
        side: Strategy direction (``"long"`` or ``"short"``).

    Returns:
        Flattened net-performance summary dictionary.
    """
    s, b, m = bt["strategy, net"], bt["buy and hold"], bt["metrics"]
    # Flatten backtest fields into a compact schema for paper tables and diagnostics.
    ff5 = bt["factors"]["FF5 + momentum"]
    checks = {c["name"]: c for c in bt["checks"]}
    return {
        "strategy": sid,
        "emotion": emo,
        "hold": hold,
        "side": side,
        "start": bt["start"][:10],
        "end": bt["end"][:10],
        "periods": bt["periods"],
        "verdict": bt["verdict"],
        "total": s["total"],
        "annual": s["a year"],
        "spy_annual": b["a year"],
        "volatility": s["volatility"],
        "sharpe": s["sharpe"],
        "spy_sharpe": b["sharpe"],
        "max_drawdown": s["max drawdown"],
        "spy_max_drawdown": b["max drawdown"],
        "costs": m["costs"],
        "turnover": m["turnover"],
        "exposure": m["mean gross exposure"],
        "time_in_market": m["time in market"],
        "capital_efficiency": m["capital efficiency"],
        "dsr": m["dsr"],
        "beta": m["beta, benchmark"],
        "excess_vs_spy_day": m["excess over competitor"],
        "ff5_alpha": ff5["alpha"][0],
        "ff5_alpha_se": ff5["alpha"][1],
        "ff5_r2": ff5["r2"],
        "stepm_passed": checks["StepM"]["passed"],
        "trading_speed_reason": checks["trading speed"]["reason"],
    }


def _replay_gross_series(
    bt: dict[str, Any], emo: str, hold: int, side: str, mkt: MarketData, emo_data: EmotionData
) -> tuple[dict[str, float], list[float], list[float], list[float], list[int], list[float]]:
    """Replay one strategy at zero trading cost over its exact backtest calendar.

    Args:
        bt: Parsed backtest JSON dictionary.
        emo: Emotion name.
        hold: Holding window in trading days.
        side: Strategy direction (``"long"`` or ``"short"``).
        mkt: Loaded market returns and calendar.
        emo_data: Aggregated jump tables.

    Returns:
        Tuple of ``(gross_map, g_rets, g_ex_spy, g_ex_ew, held_counts, turns)``.
    """
    end_dates = [r[0][:10] for r in bt["series"]]
    bills = bt["bills"]
    g_rets, g_ex_spy, g_ex_ew, held_n, turns = [], [], [], [], []
    prev_w: dict[str, float] = {}
    g_map: dict[str, float] = {}
    sign_mult = 1.0 if side == "long" else -1.0
    # Decide positions at the prior close from jumps public inside the trailing hold window.
    for k, d_end in enumerate(end_dates):
        idx = mkt.date_to_i[d_end]
        triggered: set[str] = set()
        for wi in range(max(0, idx - hold), idx):
            triggered.update(emo_data.jumps_by_emo_date[emo].get(mkt.cal_dates[wi], ()))
        active = [t for t in triggered if d_end in mkt.tk_ret[t]]
        held_n.append(len(active))
        bill = bills[k]
        if active:
            w = sign_mult / len(active)
            cur_w = {t: w for t in active}
            stock_r = statistics.fmean(mkt.tk_ret[t][d_end] for t in active)
            r_gross = stock_r if side == "long" else (-stock_r + bill)
        else:
            cur_w, r_gross = {}, bill
        turns.append(
            sum(abs(cur_w.get(t, 0.0) - prev_w.get(t, 0.0)) for t in set(cur_w) | set(prev_w))
        )
        prev_w = cur_w
        g_rets.append(r_gross)
        g_map[d_end] = r_gross
        g_ex_spy.append(r_gross - bt["series"][k][2])
        ew_bench = mkt.ew_ret[d_end] if side == "long" else (-mkt.ew_ret[d_end] + bill)
        g_ex_ew.append(r_gross - ew_bench)
    return g_map, g_rets, g_ex_spy, g_ex_ew, held_n, turns


def _compound_stats(
    rets: list[float], bills: list[float], years: float
) -> tuple[float, float, float, float]:
    """Return total return, annualised return, annual Sharpe, and max drawdown.

    Args:
        rets: Daily strategy returns.
        bills: Matched daily Treasury bill returns.
        years: Elapsed calendar years in the span.

    Returns:
        Tuple of ``(total, annual, sharpe, max_drawdown)``.
    """
    eq, peak, max_dd = 1.0, 1.0, 0.0
    for r in rets:
        eq *= 1.0 + r
        peak = max(peak, eq)
        max_dd = min(max_dd, eq / peak - 1.0)
    ex = [r - bl for r, bl in zip(rets, bills, strict=True)]
    sd = statistics.stdev(ex)
    sh = statistics.fmean(ex) / sd * math.sqrt(252.0) if sd > 0 else 0.0
    return eq - 1.0, eq ** (1.0 / years) - 1.0, sh, max_dd


def _summarize_gross_row(
    bt: dict[str, Any],
    sid: str,
    emo: str,
    hold: int,
    side: str,
    mkt: MarketData,
    replay: tuple[dict[str, float], list[float], list[float], list[float], list[int], list[float]],
) -> dict[str, Any]:
    """Compute annualised gross metrics, drawdown, and HAC tests over 1/N and SPY.

    Args:
        bt: Parsed backtest JSON dictionary.
        sid: Strategy identifier.
        emo: Emotion name.
        hold: Holding window in trading days.
        side: Strategy direction (``"long"`` or ``"short"``).
        mkt: Loaded market returns and calendar.
        replay: Output tuple from ``_replay_gross_series``.

    Returns:
        Summary dictionary of zero-cost metrics and HAC comparisons.
    """
    _, g_rets, g_ex_spy, g_ex_ew, held_n, turns = replay
    end_dates, bills = [r[0][:10] for r in bt["series"]], bt["bills"]
    years = (datetime.fromisoformat(bt["end"]) - datetime.fromisoformat(bt["start"])).days / 365.25
    g_total, g_annual, g_sharpe, max_dd = _compound_stats(g_rets, bills, years)
    _, ew_annual, ew_sharpe, _ = _compound_stats([mkt.ew_ret[d] for d in end_dates], bills, years)
    # Use a two-sided HAC test for unsigned surprise and one-sided tests for signed emotions.
    test_side = "two" if emo == "surprise" else "pos"
    net_ex_ew = [
        bt["series"][k][1] - (mkt.ew_ret[d] if side == "long" else (-mkt.ew_ret[d] + bills[k]))
        for k, d in enumerate(end_dates)
    ]
    net_ex_spy = [bt["series"][k][1] - bt["series"][k][2] for k in range(len(end_dates))]
    return {
        "strategy": sid,
        "emotion": emo,
        "hold": hold,
        "side": side,
        "gross_total": g_total,
        "gross_annual": g_annual,
        "gross_vol": statistics.stdev(g_rets) * math.sqrt(252.0),
        "gross_sharpe": g_sharpe,
        "gross_max_dd": max_dd,
        "ew_annual": ew_annual,
        "ew_sharpe": ew_sharpe,
        "cost_drag_annual": g_annual - bt["strategy, net"]["a year"],
        "mean_held": statistics.fmean(held_n),
        "median_held": statistics.median(held_n),
        "pct_days_invested": sum(1 for x in held_n if x > 0) / len(held_n),
        "gross_turnover": statistics.fmean(turns),
        "gross_vs_spy": mean_hac(g_ex_spy, side=test_side),
        "gross_vs_ew": mean_hac(g_ex_ew, side=test_side),
        "net_vs_ew": mean_hac(net_ex_ew, side=test_side),
        "net_vs_spy": mean_hac(net_ex_spy, side=test_side),
    }


def evaluate_strategies(
    mkt: MarketData, emo_data: EmotionData
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, dict[str, float]],
    dict[str, dict[str, float]],
]:
    """Read all 14 backtests and run their matching zero-cost gross replays.

    Args:
        mkt: Loaded market returns and calendar.
        emo_data: Aggregated jump tables.

    Returns:
        Tuple of ``(net_rows, gross_rows, gross_daily, net_daily)``.
    """
    net_rows, gross_rows = [], []
    gross_daily: dict[str, dict[str, float]] = {}
    net_daily: dict[str, dict[str, float]] = {}
    for emo, side in EMOTION_SPECS:
        for hold in (5, 21):
            sid = f"emotion-{emo}-jump-{hold}d"
            bt = json.loads((REPO / f"backtests/{sid}.json").read_text())
            net_rows.append(_extract_net_row(bt, sid, emo, hold, side))
            net_daily[sid] = {r[0][:10]: r[1] for r in bt["series"]}
            replay = _replay_gross_series(bt, emo, hold, side, mkt, emo_data)
            gross_daily[sid] = replay[0]
            gross_rows.append(_summarize_gross_row(bt, sid, emo, hold, side, mkt, replay))
    return net_rows, gross_rows, gross_daily, net_daily


def _summary_record(
    mkt: MarketData,
    emo_data: EmotionData,
    common_dates: list[str],
    vix_med: float,
    most_boring: list[dict[str, Any]],
) -> dict[str, Any]:
    """Assemble the top-level ``summary`` record for ``results.jsonl``.

    Args:
        mkt: Loaded market returns and spans.
        emo_data: Aggregated GDELT emotion data.
        common_dates: Shared 21-day strategy evaluation dates.
        vix_med: Median prior-day VIX across the 5-day sample.
        most_boring: Lowest-coverage, lowest-volatility tickers.

    Returns:
        Summary record dictionary.
    """
    profiles = emo_data.ticker_profiles
    # Include the documented GDELT 404 batch outage counts alongside measured sample sizes.
    return {
        "experiment": "summary",
        "universe_tickers": len(mkt.tickers),
        "tickers_can_jump": sum(1 for p in profiles if p["can_jump"]),
        "tickers_ge_200_days": sum(1 for p in profiles if p["mention_days"] >= 200),
        "total_gdelt_batches": emo_data.total_gdelt_bars,
        "total_mention_days": emo_data.total_mention_days,
        "span_5d": [mkt.bt_dates_5d[0], mkt.bt_dates_5d[-1], len(mkt.bt_dates_5d)],
        "span_21d": [common_dates[0], common_dates[-1], len(common_dates)],
        "vix_median": vix_med,
        "most_boring": most_boring,
        "wiki_tickers_matched": sum(1 for p in profiles if math.isfinite(p["mean_wiki_views"])),
        "wiki_matched_days": len(emo_data.pooled_wiki_cols["fear"]),
        "gdelt_404_documented": {
            "total": 1857,
            "june_2025": 1569,
            "july_2025": 105,
            "march_2023": 154,
        },
    }


def main() -> None:
    """Run the full market-psychology empirical study and write ``results.jsonl``."""
    mkt = load_market_data()
    emo_data = load_emotion_data(mkt)
    emo_summaries, most_boring, daily_corr, wiki_corr = summarize_emotions(emo_data)
    net_rows, gross_rows, gross_daily, net_daily = evaluate_strategies(mkt, emo_data)
    event_rows = run_event_study(mkt, emo_data)
    subgroup_rows, vix_med = run_subgroups(mkt, emo_data, gross_daily, net_daily)
    buildup_rows, common_dates = build_quarterly_wealth(mkt, gross_daily, net_daily)
    # Assemble all experiment rows in canonical order for papers/market-psychology/results.jsonl.
    records_out: list[dict[str, Any]] = [
        _summary_record(mkt, emo_data, common_dates, vix_med, most_boring),
        {"experiment": "correlations", "daily": daily_corr, "wiki_daily": wiki_corr},
        *({"experiment": "emotion_summary", **r} for r in emo_summaries),
        *({"experiment": "ticker_profile", **r} for r in emo_data.ticker_profiles),
        *({"experiment": "strategy_net", **r} for r in net_rows),
        *({"experiment": "strategy_gross", **r} for r in gross_rows),
        *({"experiment": "event_study", **r} for r in event_rows),
        *({"experiment": "subgroup", **r} for r in subgroup_rows),
        *({"experiment": "buildup", **r} for r in buildup_rows),
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in records_out) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(records_out)} records to {OUT}", flush=True)


if __name__ == "__main__":
    main()
