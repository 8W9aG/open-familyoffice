"""Data loading and GDELT emotion aggregation for the market-psychology study (#812)."""

from __future__ import annotations

import bisect
import json
import math
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.macro import emotions, gdelt  # noqa: E402
from open_familyoffice.data.markets.actions import basis as actions_basis  # noqa: E402
from open_familyoffice.schedule import DAILY, HOURLY  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

SHARED = Store(CACHE / "shared")
EMOTION_SPECS: tuple[tuple[str, str], ...] = (
    ("fear", "long"),
    ("anger", "long"),
    ("disgust", "long"),
    ("sadness", "long"),
    ("joy", "short"),
    ("anticipation", "short"),
    ("surprise", "long"),
)
EMOTION_ORDER: tuple[str, ...] = tuple(e for e, _ in EMOTION_SPECS)
AS_OF = datetime(2026, 12, 8, tzinfo=UTC)


@dataclass
class MarketData:
    """Loaded market returns, benchmarks, volatility, and Wikipedia series."""

    tickers: list[str]
    reg: Any
    cal_dates: list[str]
    date_to_i: dict[str, int]
    bt_dates_5d: list[str]
    bt_bills_by_date: dict[str, float]
    bt_spy_by_date: dict[str, float]
    vix_prev: dict[str, float]
    tk_ret: dict[str, dict[str, float]]
    tk_vol: dict[str, float]
    tk_stamps: dict[str, list[float]]
    tk_dates_map: dict[str, list[str]]
    ew_ret: dict[str, float]
    wiki_views: dict[str, dict[str, float]]
    wiki_abn: dict[str, dict[str, float]]


@dataclass
class EmotionData:
    """Aggregated GDELT daily emotion profiles, correlations, and jump events."""

    total_gdelt_bars: int
    total_mention_days: int
    ticker_profiles: list[dict[str, Any]]
    emotion_days_by_ticker: dict[str, int]
    jumps_by_emo_date: dict[str, dict[str, list[str]]]
    jump_events: dict[str, list[tuple[str, str, str]]]
    pooled_cols: dict[str, list[float]]
    pooled_wiki_cols: dict[str, list[float]]


def _load_daily_closes(ticker: str) -> tuple[list[str], list[float]]:
    """Return daily date strings and close prices from Yahoo Finance.

    Args:
        ticker: Equity or ETF symbol in the shared cache.

    Returns:
        Tuple of ``(dates, closes)`` with positive close values.
    """
    bars = SHARED.bars(Source("yahoo-finance", ticker), DAILY)
    dates, closes = [], []
    for b in bars:
        c = b.values.get("Close")
        if c is not None and c > 0:
            dates.append(b.time[:10])
            closes.append(float(c))
    return dates, closes


def _load_fred_series(symbol: str) -> dict[str, float]:
    """Return daily date-to-value mapping for a FRED series.

    Args:
        symbol: FRED series identifier.

    Returns:
        Mapping from ``YYYY-MM-DD`` dates to finite float values.
    """
    out: dict[str, float] = {}
    for b in SHARED.bars(Source("fred", symbol), DAILY):
        v = b.values.get("value")
        if v is not None and math.isfinite(v):
            out[b.time[:10]] = float(v)
    return out


def _load_ticker_returns(
    tickers: list[str],
) -> tuple[
    dict[str, dict[str, float]], dict[str, float], dict[str, list[float]], dict[str, list[str]]
]:
    """Load split-adjusted daily returns, realised volatilities, and bar timestamps.

    Args:
        tickers: Ordered list of equity tickers in the study universe.

    Returns:
        Tuple of ``(tk_ret, tk_vol, tk_stamps, tk_dates_map)``.
    """
    tk_ret: dict[str, dict[str, float]] = {}
    tk_vol: dict[str, float] = {}
    tk_stamps: dict[str, list[float]] = {}
    tk_dates_map: dict[str, list[str]] = {}
    # Use actions.basis so corporate splits match the harness return calculation.
    for t in tickers:
        bars = actions_basis(SHARED.records(Source("yahoo-finance", t), DAILY), AS_OF)
        ds, cs, st = [], [], []
        for b in bars:
            c = b.values.get("Close")
            if c is not None and c > 0:
                ds.append(b.time[:10])
                cs.append(float(c))
                st.append(datetime.fromisoformat(b.time).timestamp())
        tk_dates_map[t], tk_stamps[t] = ds, st
        rmap: dict[str, float] = {}
        rets_23: list[float] = []
        for i in range(1, len(ds)):
            if ds[i] >= "2022-12-20":
                r = cs[i] / cs[i - 1] - 1.0
                rmap[ds[i]] = r
                if ds[i] >= "2023-01-01":
                    rets_23.append(r)
        tk_ret[t] = rmap
        tk_vol[t] = statistics.stdev(rets_23) * math.sqrt(252.0) if len(rets_23) > 20 else math.nan
    return tk_ret, tk_vol, tk_stamps, tk_dates_map


def _load_wikipedia(
    tickers: list[str], reg: Any
) -> tuple[dict[str, dict[str, float]], dict[str, dict[str, float]]]:
    """Load daily Wikipedia pageviews and 56-day median-adjusted abnormal views.

    Args:
        tickers: Ordered list of equity tickers in the study universe.
        reg: Loaded registry providing each ticker's Wikipedia article slug.

    Returns:
        Tuple of ``(wiki_views, wiki_abn)`` mappings per ticker and date.
    """
    wiki_views: dict[str, dict[str, float]] = {}
    wiki_abn: dict[str, dict[str, float]] = {}
    # Start in Oct 2022 so the 56-day trailing median is warmed up by Jan 2023.
    for t in tickers:
        art = reg.tickers[t].wikipedia
        if not art:
            continue
        bars = SHARED.bars(Source("wikipedia-pageviews", art), DAILY)
        vlist = [
            (b.time[:10], float(v))
            for b in bars
            if (v := b.values.get("views")) is not None and v >= 0 and b.time[:10] >= "2022-10-01"
        ]
        wiki_views[t] = {d: v for d, v in vlist if d >= "2023-01-01"}
        abn_map: dict[str, float] = {}
        for i in range(56, len(vlist)):
            d, v = vlist[i]
            if d >= "2023-01-01":
                med = statistics.median(x for _, x in vlist[i - 56 : i])
                abn_map[d] = math.log1p(v) - math.log1p(med)
        wiki_abn[t] = abn_map
    return wiki_views, wiki_abn


def _vix_prev(cal_dates: list[str]) -> dict[str, float]:
    """Return prior-day VIX values aligned forward onto the trading calendar.

    Args:
        cal_dates: Ordered trading dates.

    Returns:
        Mapping from each trading date to the prior available VIX close.
    """
    vix_map = _load_fred_series("VIXCLS")
    out: dict[str, float] = {}
    last = math.nan
    for d in cal_dates:
        out[d] = last
        last = vix_map.get(d, last)
    return out


def load_market_data() -> MarketData:
    """Load the 132-stock universe, trading calendar, VIX, returns, and Wikipedia views.

    Returns:
        Populated ``MarketData`` bundle.
    """
    reg = units.load()
    tickers = list(reg.strategies["emotion-fear-jump-5d"].tickers)
    spy_dates, _ = _load_daily_closes("SPY")
    cal_dates = [d for d in spy_dates if d >= "2022-12-20"]
    date_to_i = {d: i for i, d in enumerate(cal_dates)}
    # Read bills and SPY returns from the family root backtest for exact calendar alignment.
    root_bt = json.loads((REPO / "backtests/emotion-fear-jump-5d.json").read_text())
    bt_dates_5d = [r[0][:10] for r in root_bt["series"]]
    bt_bills = {r[0][:10]: b for r, b in zip(root_bt["series"], root_bt["bills"], strict=True)}
    bt_spy = {r[0][:10]: r[2] for r in root_bt["series"]}
    vix_prev = _vix_prev(cal_dates)
    tk_ret, tk_vol, tk_stamps, tk_dates_map = _load_ticker_returns(tickers)
    ew_ret = {
        d: statistics.fmean(rs)
        if (rs := [tk_ret[t][d] for t in tickers if d in tk_ret[t]])
        else 0.0
        for d in cal_dates[1:]
    }
    wiki_views, wiki_abn = _load_wikipedia(tickers, reg)
    return MarketData(
        tickers,
        reg,
        cal_dates,
        date_to_i,
        bt_dates_5d,
        bt_bills,
        bt_spy,
        vix_prev,
        tk_ret,
        tk_vol,
        tk_stamps,
        tk_dates_map,
        ew_ret,
        wiki_views,
        wiki_abn,
    )


def _append_wiki_day(
    ticker: str,
    dstr: str,
    b: Any,
    m: float,
    mkt: MarketData,
    pooled_wiki_cols: dict[str, list[float]],
) -> None:
    """Append one Wikipedia-matched ticker-day to the pooled correlation arrays.

    Args:
        ticker: Equity symbol.
        dstr: ISO date string ``YYYY-MM-DD``.
        b: Daily scored emotion bar.
        m: Daily article mention count.
        mkt: Loaded market and Wikipedia data.
        pooled_wiki_cols: Mutable accumulator for Wikipedia-matched observations.
    """
    wv, wa = mkt.wiki_views.get(ticker), mkt.wiki_abn.get(ticker)
    if not wv or not wa or dstr not in wv or dstr not in wa:
        return
    for e in EMOTION_ORDER:
        pooled_wiki_cols[e].append(b.values[e])
    pooled_wiki_cols["log_mentions"].append(math.log1p(m))
    pooled_wiki_cols["log_wiki"].append(math.log1p(wv[dstr]))
    pooled_wiki_cols["abn_wiki"].append(wa[dstr])


def _score_ticker_days(
    ticker: str,
    bars: list[Any],
    mkt: MarketData,
    pooled_cols: dict[str, list[float]],
    pooled_wiki_cols: dict[str, list[float]],
) -> tuple[list[Any], dict[str, Any]]:
    """Aggregate one ticker's 15-minute GDELT bars into daily scored bars and means.

    Args:
        ticker: Equity symbol.
        bars: 15-minute GDELT bars for the ticker.
        mkt: Loaded market and Wikipedia data.
        pooled_cols: Mutable accumulator for pooled daily emotion and tone series.
        pooled_wiki_cols: Mutable accumulator for Wikipedia-matched daily observations.

    Returns:
        Tuple of ``(scored_days, stats)`` for the ticker.
    """
    days_raw: dict[datetime, dict[str, float]] = {}
    for b in bars:
        emotions.add(days_raw, b)
    scored_days: list[Any] = []
    lm_neg, lm_pos, lm_unc, mentions, words = [], [], [], [], []
    emo_vals: dict[str, list[float]] = {e: [] for e in EMOTION_ORDER}
    # Accumulate daily per-1,000-word scores and append matched rows to pooled matrices.
    for day, cell in sorted(days_raw.items()):
        b = emotions.scored(day, cell)
        if b is None:
            continue
        scored_days.append(b)
        dstr, m, w = day.strftime("%Y-%m-%d"), b.values["mentions"], b.values["words"]
        mentions.append(m)
        words.append(w)
        if w > 0 and "fear" in b.values:
            lm_n = 1000.0 * cell.get("lm negative", 0.0) / w
            lm_p = 1000.0 * cell.get("lm positive", 0.0) / w
            lm_u = 1000.0 * cell.get("lm uncertainty", 0.0) / w
            lm_neg.append(lm_n)
            lm_pos.append(lm_p)
            lm_unc.append(lm_u)
            for e in EMOTION_ORDER:
                emo_vals[e].append(b.values[e])
                pooled_cols[e].append(b.values[e])
            pooled_cols["log_mentions"].append(math.log1p(m))
            pooled_cols["lm_negative"].append(lm_n)
            pooled_cols["lm_positive"].append(lm_p)
            pooled_cols["lm_uncertainty"].append(lm_u)
            _append_wiki_day(ticker, dstr, b, m, mkt, pooled_wiki_cols)
    return scored_days, {
        "mentions": mentions,
        "words": words,
        "emo_vals": emo_vals,
        "lm_neg": lm_neg,
        "lm_pos": lm_pos,
        "lm_unc": lm_unc,
    }


def _collect_jumps(
    ticker: str,
    scored_days: list[Any],
    mkt: MarketData,
    jumps_by_emo_date: dict[str, dict[str, list[str]]],
    jump_events: dict[str, list[tuple[str, str, str]]],
) -> dict[str, int]:
    """Map each ticker's ``z > 2`` emotion jumps onto their first public trading bar.

    Args:
        ticker: Equity symbol.
        scored_days: Daily scored emotion bars for the ticker.
        mkt: Loaded market data providing Yahoo trading timestamps.
        jumps_by_emo_date: Mutable map from emotion and public trading date to tickers.
        jump_events: Mutable list of ``(news_utc_day, pub_trading_day, ticker)`` tuples.

    Returns:
        Count of ``z > 2`` jumps per emotion for the ticker.
    """
    stamps, ds = mkt.tk_stamps[ticker], mkt.tk_dates_map[ticker]
    counts: dict[str, int] = {}
    for e in EMOTION_ORDER:
        cnt = 0
        for jb in emotions.jumps(scored_days, e):
            if jb.values["value"] > 2.0:
                cnt += 1
                pos = bisect.bisect_left(stamps, jb.values[KNOWN])
                if pos < len(ds):
                    pub_date = ds[pos]
                    jumps_by_emo_date[e][pub_date].append(ticker)
                    jump_events[e].append((jb.time[:10], pub_date, ticker))
        counts[e] = cnt
    return counts


def _ticker_profile(
    t: str, n_bars: int, n_days: int, st: dict[str, Any], jumps: dict[str, int], mkt: MarketData
) -> dict[str, Any]:
    """Assemble one ticker's summary profile dictionary.

    Args:
        t: Equity symbol.
        n_bars: Count of GDELT 15-minute batches.
        n_days: Count of scored mention days.
        st: Per-ticker emotion and tone lists.
        jumps: Count of ``z > 2`` jumps per emotion.
        mkt: Loaded market and Wikipedia data.

    Returns:
        Ticker profile dictionary.
    """
    ev, wv = st["emo_vals"], mkt.wiki_views.get(t)
    # Keep NaN for missing tone or Wikipedia series so summary filters handle them cleanly.
    return {
        "ticker": t,
        "name": mkt.reg.tickers[t].name,
        "gdelt_batches": n_bars,
        "mention_days": n_days,
        "can_jump": n_days > emotions.WINDOW,
        "total_mentions": int(sum(st["mentions"])),
        "mean_daily_mentions": statistics.fmean(st["mentions"]) if st["mentions"] else 0.0,
        "mean_daily_words": statistics.fmean(st["words"]) if st["words"] else 0.0,
        "means": {e: (statistics.fmean(ev[e]) if ev[e] else math.nan) for e in EMOTION_ORDER},
        "sds": {
            e: (statistics.stdev(ev[e]) if len(ev[e]) > 1 else math.nan) for e in EMOTION_ORDER
        },
        "lm_negative": statistics.fmean(st["lm_neg"]) if st["lm_neg"] else math.nan,
        "lm_positive": statistics.fmean(st["lm_pos"]) if st["lm_pos"] else math.nan,
        "lm_uncertainty": statistics.fmean(st["lm_unc"]) if st["lm_unc"] else math.nan,
        "jumps": jumps,
        "realised_vol": mkt.tk_vol[t],
        "mean_wiki_views": statistics.fmean(wv.values()) if wv else math.nan,
    }


def load_emotion_data(mkt: MarketData) -> EmotionData:
    """Aggregate GDELT 15-minute bars into ticker emotion profiles and jump tables.

    Args:
        mkt: Loaded market and Wikipedia data.

    Returns:
        Populated ``EmotionData`` bundle.
    """
    total_bars = total_days = 0
    profiles: list[dict[str, Any]] = []
    days_by_ticker: dict[str, int] = {}
    pooled_cols: dict[str, list[float]] = defaultdict(list)
    pooled_wiki_cols: dict[str, list[float]] = defaultdict(list)
    jumps_by_emo_date: dict[str, dict[str, list[str]]] = {
        e: defaultdict(list) for e in EMOTION_ORDER
    }
    jump_events: dict[str, list[tuple[str, str, str]]] = {e: [] for e in EMOTION_ORDER}
    # Process one ticker at a time to keep memory bounded across 3.7M 15-minute batches.
    for t in mkt.tickers:
        bars = SHARED.bars(Source(gdelt.DATASET, t), HOURLY)
        total_bars += len(bars)
        scored_days, st = _score_ticker_days(t, bars, mkt, pooled_cols, pooled_wiki_cols)
        n_days = len(scored_days)
        total_days += n_days
        days_by_ticker[t] = n_days
        jumps = _collect_jumps(t, scored_days, mkt, jumps_by_emo_date, jump_events)
        profiles.append(_ticker_profile(t, len(bars), n_days, st, jumps, mkt))
    return EmotionData(
        total_bars,
        total_days,
        profiles,
        days_by_ticker,
        jumps_by_emo_date,
        jump_events,
        pooled_cols,
        pooled_wiki_cols,
    )
