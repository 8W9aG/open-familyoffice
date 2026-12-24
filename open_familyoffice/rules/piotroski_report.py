"""Historical size-tercile net-of-costs report for Piotroski's F-score screen (#811).

Evaluates the four paper-fixed portfolios (``all_cheap``, ``high_8_9``, ``low_0_1``,
``long_short``) on quarterly rebalances among cheap firms. Charges Abdi-Ranaldo spreads
(:mod:`open_familyoffice.costs.spreads`), IBKR commissions, and short borrow by size tercile.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import pairwise

from open_familyoffice.costs.costs import VENUES
from open_familyoffice.costs.spreads import lagged, monthly
from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND
from open_familyoffice.rules import piotroski, piotroski_reads
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Registry, Source

PORTFOLIOS = ("all_cheap", "high_8_9", "low_0_1", "long_short")
BUCKETS = ("all", *piotroski.TERCILES)
REFERENCE_CAPITAL = 100_000.0  # reference capital for IBKR fixed commission sizing
VENUE_ID = "ibkr-us-stocks"
PIOTROSKI_BENCHMARK_ANNUAL = 0.075  # Piotroski (2000): high vs all cheap, 1976-1996
NMV_BENCHMARK_MONTHLY = 0.0009  # trading-costs-anomalies.md: 0.09%/mo net (t = 0.45)
NMV_BENCHMARK_T = 0.45


@dataclass(frozen=True)
class PortfolioStats:
    """Net-of-costs performance summary for one portfolio in one size tercile.

    Attributes:
        portfolio: One of :data:`PORTFOLIOS`.
        tercile: One of :data:`BUCKETS`.
        periods: Total quarterly holding periods evaluated.
        active_periods: Holding periods with non-zero exposure.
        mean_holdings: Average number of held stocks in active periods.
        annual_return: Annualised compounded net return over all evaluated periods.
        monthly_return: Mean monthly net return (quarterly mean divided by 3).
        t_stat: t-statistic of mean quarterly net return against zero.
        total_cost: Cumulative spread, commission and borrow drag as a fraction of capital.
    """

    portfolio: str
    tercile: str
    periods: int
    active_periods: int
    mean_holdings: float
    annual_return: float
    monthly_return: float
    t_stat: float
    total_cost: float


def quarter_starts(start: datetime, end: datetime) -> list[datetime]:
    """UTC quarter-start timestamps (Jan/Apr/Jul/Oct 1) in ``[start, end]``.

    Args:
        start: Inclusive start timestamp (timezone-aware).
        end: Inclusive end timestamp (timezone-aware).

    Returns:
        Sorted list of quarter-start UTC datetimes.
    """
    out: list[datetime] = []
    year, month = start.astimezone(UTC).year, 1
    while True:
        stamp = datetime(year, month, 1, tzinfo=UTC)
        if stamp > end:
            break
        if stamp >= start:
            out.append(stamp)
        month += 3
        if month > 12:
            year, month = year + 1, 1
    return out


def _period_return(
    bars: Sequence[Bar], start: datetime, end: datetime
) -> tuple[float, float] | None:
    """Total return (price change plus dividends) from ``start`` to ``end`` and exit close.

    Args:
        bars: Daily price bars in time order.
        start: Formation cutoff (entry uses latest close at or before ``start``).
        end: Exit cutoff (exit uses latest close at or before ``end``).

    Returns:
        ``(total_return, exit_close)`` or None when prices are missing.
    """
    start_ts, end_ts = start.timestamp(), end.timestamp()
    entry_px: float | None = None
    exit_px: float | None = None
    divs = 0.0
    for bar in bars:
        ts = datetime.fromisoformat(bar.time).timestamp()
        close = bar.values.get(CLOSE)
        if ts <= start_ts and close is not None and close > 0.0:
            entry_px = float(close)
        elif start_ts < ts <= end_ts:
            divs += float(bar.values.get(DIVIDEND, 0.0))
            if close is not None and close > 0.0:
                exit_px = float(close)
    if entry_px is None or exit_px is None:
        return None
    return (exit_px + divs) / entry_px - 1.0, exit_px


def _weights(
    rows: Sequence[piotroski.Score], portfolio: str, high_score: int, low_score: int
) -> dict[str, float]:
    """Target portfolio weights for one formation date and one size bucket.

    Args:
        rows: Cheap stocks in the size bucket at formation.
        portfolio: One of :data:`PORTFOLIOS`.
        high_score: Minimum F-score for the long leg.
        low_score: Maximum F-score for the short leg.

    Returns:
        Mapping of ticker to signed weight (sum of ``abs(w) <= 1.0``).
    """
    if portfolio == "all_cheap":
        return {r.ticker: 1.0 / len(rows) for r in rows} if rows else {}
    high = [r.ticker for r in rows if r.score >= high_score]
    low = [r.ticker for r in rows if r.score <= low_score]
    if portfolio == "high_8_9":
        return {t: 1.0 / len(high) for t in high} if high else {}
    if portfolio == "low_0_1":
        return {t: 1.0 / len(low) for t in low} if low else {}
    if not high or not low:
        return {}
    return {**{t: 0.5 / len(high) for t in high}, **{t: -0.5 / len(low) for t in low}}


def _trade_cost(
    prev_w: Mapping[str, float],
    curr_w: Mapping[str, float],
    prices: Mapping[str, float],
    spread_map: Mapping[str, Mapping[str, float]],
    month_key: str,
    days: float,
) -> float:
    """Fractional drag from turnover spreads, IBKR fees, and short borrow over one period.

    Args:
        prev_w: Previous period weights.
        curr_w: Current period target weights.
        prices: Latest known share prices at formation.
        spread_map: Lagged monthly proportional spreads keyed by ticker then ``YYYY-MM``.
        month_key: Calendar month ``YYYY-MM`` of the rebalance.
        days: Calendar days in the holding period.

    Returns:
        Total cost as a fraction of portfolio capital.
    """
    venue = VENUES[VENUE_ID]
    cost = 0.0
    for ticker in set(prev_w) | set(curr_w):
        delta = abs(curr_w.get(ticker, 0.0) - prev_w.get(ticker, 0.0))
        px = prices.get(ticker, 0.0)
        if delta > 0.0 and px > 0.0:
            qty = (delta * REFERENCE_CAPITAL) / px
            prop_spread = spread_map.get(ticker, {}).get(month_key, 0.0)
            cost += venue.charge(px, qty, spread=px * prop_spread) / REFERENCE_CAPITAL
    short_gross = sum(-w for w in curr_w.values() if w < 0.0)
    if short_gross > 0.0:
        cost += venue.carry(short_gross, days, venue.borrow_fee)
    return cost


def _summarize(
    portfolio: str,
    tercile: str,
    net_returns: Sequence[float],
    holdings: Sequence[int],
    total_cost: float,
    years: float,
) -> PortfolioStats:
    """Aggregate quarterly net returns into :class:`PortfolioStats`.

    Args:
        portfolio: Portfolio name.
        tercile: Size bucket name.
        net_returns: Quarterly net returns across all evaluated periods.
        holdings: Count of held tickers in each period.
        total_cost: Sum of per-period fractional costs.
        years: Total span in years.

    Returns:
        Aggregated :class:`PortfolioStats`.
    """
    n = len(net_returns)
    active = [h for h in holdings if h > 0]
    mean_h = statistics.fmean(active) if active else 0.0
    wealth = math.prod(1.0 + r for r in net_returns)
    annual = (wealth ** (1.0 / years) - 1.0) if (years > 0.0 and wealth > 0.0) else -1.0
    mean_q = statistics.fmean(net_returns) if n else 0.0
    sd_q = statistics.stdev(net_returns) if n >= 2 else 0.0
    t_stat = (mean_q / (sd_q / math.sqrt(n))) if sd_q > 0.0 else 0.0
    return PortfolioStats(
        portfolio=portfolio,
        tercile=tercile,
        periods=n,
        active_periods=len(active),
        mean_holdings=mean_h,
        annual_return=annual,
        monthly_return=mean_q / 3.0,
        t_stat=t_stat,
        total_cost=total_cost,
    )


def _is_member(bars: Sequence[Bar], at: datetime) -> bool:
    """Whether an ``index-history`` series shows membership at ``at``.

    Args:
        bars: Stored membership bars in time order.
        at: Point-in-time cutoff.

    Returns:
        True when the latest membership bar at or before ``at`` is positive.
    """
    cutoff = at.timestamp()
    active = False
    for bar in bars:
        if datetime.fromisoformat(bar.time).timestamp() <= cutoff:
            active = bar.values.get("member", 0.0) > 0.0
    return active


def _load_market(
    store: Store,
    registry: Registry,
    tickers: Sequence[str],
    end: datetime,
    index: str | None,
    cache: piotroski_reads.RecordCache,
) -> tuple[dict[str, list[Bar]], dict[str, dict[str, float]], dict[str, list[Bar]]]:
    """Load price bars, lagged CHL spreads, and optional index membership bars up to ``end``.

    Args:
        store: Local observation store.
        registry: Loaded registry.
        tickers: Universe ticker ids.
        end: Point-in-time cutoff.
        index: Optional index-history name, or None.
        cache: Shared raw-record cache keyed by :class:`Source`.

    Returns:
        Tuple ``(price_bars, spread_map, member_bars)`` keyed by ticker.
    """
    price_bars: dict[str, list[Bar]] = {}
    spread_map: dict[str, dict[str, float]] = {}
    member_bars: dict[str, list[Bar]] = {}
    # Apply dataset backfill delays so historical backfilled bars are visible.
    for t in tickers:
        if t not in registry.tickers:
            continue
        info = registry.tickers[t]
        bars = piotroski_reads.bars_as_of(store, info.sources[0], end, cache)  # pragma: no mutate
        price_bars[t] = bars
        spread_map[t] = lagged(monthly(bars))
        if index is not None:
            sym = next((s.symbol for s in info.sources if s.dataset == "index-history"), None)
            if sym is not None:
                m_src = Source("index-history", f"{index}.{sym}")
                m_bars = piotroski_reads.bars_as_of(
                    store, m_src, end, cache
                )  # pragma: no mutate, equivalent: cache only
                if m_bars:
                    member_bars[t] = m_bars
    return price_bars, spread_map, member_bars


def historical_report(
    store: Store,
    registry: Registry,
    tickers: Sequence[str],
    *,
    start: datetime,
    end: datetime,
    bm_quantile: float = piotroski.DEFAULT_BM_QUANTILE,
    high_score: int = piotroski.DEFAULT_HIGH_SCORE,
    low_score: int = piotroski.DEFAULT_LOW_SCORE,
    index: str | None = "sp100",
) -> list[PortfolioStats]:
    """Run the historical quarterly net-of-costs Piotroski report by size tercile.

    Args:
        store: Local observation store holding ``sec-xbrl`` and price observations.
        registry: Loaded registry.
        tickers: Universe ticker ids.
        start: First quarterly rebalance cutoff (UTC).
        end: Final exit cutoff (UTC).
        bm_quantile: Prior-year book-to-market quantile (0.80 for top quintile).
        high_score: Minimum F-score for the long leg (8).
        low_score: Maximum F-score for the short leg (1).
        index: Optional ``index-history`` index name (for example, ``sp100``) used to gate
            active members when membership series exist in ``store``.

    Returns:
        List of :class:`PortfolioStats`, ordered by size bucket then portfolio.
    """
    dates = quarter_starts(start, end)
    if len(dates) < 2:
        return []
    cache: piotroski_reads.RecordCache = {}  # pragma: no mutate, equivalent: cache only
    price_bars, spread_map, member_bars = _load_market(
        store, registry, tickers, end, index, cache
    )  # pragma: no mutate, equivalent: cache only
    state: dict[tuple[str, str], tuple[dict[str, float], list[float], list[int], float]] = {
        (b, p): ({}, [], [], 0.0) for b in BUCKETS for p in PORTFOLIOS
    }
    # Step through each quarterly holding period using only point-in-time filings and prices.
    for t_start, t_end in pairwise(dates):
        active = [
            t
            for t in tickers
            if t in price_bars and (not member_bars or _is_member(member_bars.get(t, ()), t_start))
        ]
        rows, _ = piotroski_reads.screen(
            store, registry, active, t_start, bm_quantile=bm_quantile, cache=cache
        )  # pragma: no mutate, equivalent: cache only
        cheap = piotroski.assign_size_terciles([r for r in rows if r.cheap])
        prices = {r.ticker: r.price for r in rows if r.price is not None}
        rets = {
            t: ret[0]
            for t in active
            if (ret := _period_return(price_bars[t], t_start, t_end)) is not None
        }
        _advance(
            state, cheap, prices, rets, spread_map, t_start, (t_end - t_start).days,
            high_score, low_score,
        )  # fmt: skip
    years = (dates[-1] - dates[0]).days / 365.25
    return [
        _summarize(p, b, state[(b, p)][1], state[(b, p)][2], state[(b, p)][3], years)
        for b in BUCKETS
        for p in PORTFOLIOS
    ]


def _advance(
    state: dict[tuple[str, str], tuple[dict[str, float], list[float], list[int], float]],
    cheap: Sequence[piotroski.Score],
    prices: Mapping[str, float],
    rets: Mapping[str, float],
    spread_map: Mapping[str, Mapping[str, float]],
    t_start: datetime,
    days: int,
    high_score: int,
    low_score: int,
) -> None:
    """Update portfolio state for one quarterly holding period.

    Args:
        state: Mutable per-(bucket, portfolio) tracking map.
        cheap: Scored cheap stocks with size terciles assigned.
        prices: Latest known share prices at ``t_start``.
        rets: Realised total returns over the holding period by ticker.
        spread_map: Lagged monthly proportional spreads by ticker.
        t_start: Formation timestamp.
        days: Calendar days in the holding period.
        high_score: Minimum F-score for the long leg.
        low_score: Maximum F-score for the short leg.
    """
    month_key = t_start.strftime("%Y-%m")
    for bucket in BUCKETS:
        sub = cheap if bucket == "all" else [r for r in cheap if r.size_tercile == bucket]
        for portfolio in PORTFOLIOS:
            prev_w, net_list, hold_list, drag = state[(bucket, portfolio)]
            curr_w = {
                t: w
                for t, w in _weights(sub, portfolio, high_score, low_score).items()
                if t in rets
            }
            cost = _trade_cost(prev_w, curr_w, prices, spread_map, month_key, days)
            net_list.append(sum(w * rets[t] for t, w in curr_w.items()) - cost)
            hold_list.append(len(curr_w))
            state[(bucket, portfolio)] = (curr_w, net_list, hold_list, drag + cost)


def format_historical_report(
    stats: Sequence[PortfolioStats], *, start: datetime, end: datetime
) -> str:
    """Format the size-tercile net-of-costs Piotroski report as Markdown.

    Args:
        stats: Output of :func:`historical_report`.
        start: Report start timestamp.
        end: Report end timestamp.

    Returns:
        Markdown report comparing net returns against Piotroski (2000) and
        ``trading-costs-anomalies.md``, with the survivorship warning.
    """
    by_key = {(s.tercile, s.portfolio): s for s in stats}
    lines = [
        f"Piotroski F-score net-of-costs report by size tercile "
        f"({start.date().isoformat()} to {end.date().isoformat()}).",
        f"Costs: lagged monthly CHL spreads (spreads.py), IBKR Pro Fixed fees, "
        f"and {VENUES[VENUE_ID].borrow_fee:.2%}/yr short borrow.",
        "Post-publication note: results from 2012 onwards are after Piotroski's (2000) "
        "publication (post-publication-decay.md).",
        piotroski.SURVIVORSHIP_WARNING,
        "",
        "| Size | Portfolio | Active / Total Qtrs | Mean Holdings "
        "| Annual Net | Monthly Net | t-stat | Total Cost |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for s in stats:
        lines.append(
            f"| {s.tercile} | {s.portfolio} | {s.active_periods}/{s.periods} | "
            f"{s.mean_holdings:.1f} | {s.annual_return:+.2%} | {s.monthly_return:+.2%} | "
            f"{s.t_stat:+.2f} | {s.total_cost:.2%} |"
        )
    # Append benchmarks comparing against Piotroski (2000) and trading-costs-anomalies.md.
    if ("all", "high_8_9") in by_key and ("all", "all_cheap") in by_key:
        diff = (
            by_key[("all", "high_8_9")].annual_return - by_key[("all", "all_cheap")].annual_return
        )
        ls = by_key.get(("all", "long_short"))
        lines.append("")
        lines.append(
            f"Comparison (all cheap): High (8-9) minus all cheap = {diff:+.2%}/yr "
            f"(Piotroski, 2000: {PIOTROSKI_BENCHMARK_ANNUAL:+.1%}/yr, 1976-1996)."
        )
        if ls is not None:
            lines.append(
                f"Comparison (long-short 8-9 vs 0-1): {ls.monthly_return:+.2%}/mo "
                f"(t = {ls.t_stat:+.2f}) vs trading-costs-anomalies.md "
                f"{NMV_BENCHMARK_MONTHLY:+.2%}/mo (t = {NMV_BENCHMARK_T:.2f})."
            )
    return "\n".join(lines)


def format_screen_report(
    rows: Sequence[piotroski.Score],
    cutoff: float | None,
    *,
    bm_quantile: float = piotroski.DEFAULT_BM_QUANTILE,
    high_score: int = piotroski.DEFAULT_HIGH_SCORE,
    low_score: int = piotroski.DEFAULT_LOW_SCORE,
) -> str:
    """Format point-in-time Piotroski F-score results as a Markdown summary and table.

    Args:
        rows: Evaluated :class:`piotroski.Score` rows.
        cutoff: Prior-year book-to-market cutoff, or None.
        bm_quantile: Quantile used for the top book-to-market cut.
        high_score: Minimum F-score for the high-score portfolio (default 8).
        low_score: Maximum F-score for the low-score portfolio (default 1).

    Returns:
        Markdown report with summary counts, survivorship warning, and per-ticker signals.
    """
    cheap_rows = [r for r in rows if r.cheap]
    high_rows = [r for r in cheap_rows if r.score >= high_score]
    low_rows = [r for r in cheap_rows if r.score <= low_score]
    cut_text = "-" if cutoff is None else f"{cutoff:.3f}"
    lines = [
        f"Piotroski F-score screen: {len(rows)} stocks scored "
        f"(top {1.0 - bm_quantile:.0%} prior-year BM cutoff={cut_text}).",
        f"Cheap universe: {len(cheap_rows)} stocks; high ({high_score}-9)={len(high_rows)}, "
        f"low (0-{low_score})={len(low_rows)}.",
        piotroski.SURVIVORSHIP_WARNING,
        "",
        "| Ticker | FY End | F | ROA | CFO | dROA | ACC | dLEV | dLIQ | EQ | dMRG | dTRN "
        "| BM | MktCap ($B) | Cheap | Size |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: "
        "| ---: | ---: | --- | --- |",
    ]
    # Render one Markdown row per scored stock with all nine signals and valuation ratios.
    for r in rows:
        bm = "-" if r.book_to_market is None else f"{r.book_to_market:.3f}"
        mcap = "-" if r.market_cap is None else f"{r.market_cap / 1e9:,.1f}"
        cheap = "-" if r.cheap is None else ("yes" if r.cheap else "no")
        size = "-" if r.size_tercile is None else r.size_tercile
        lines.append(
            f"| {r.ticker} | {r.period_end.isoformat()} | {r.score} | {r.roa} | {r.cfo} | "
            f"{r.delta_roa} | {r.accrual} | {r.delta_lever} | {r.delta_liquid} | {r.eq_offer} | "
            f"{r.delta_margin} | {r.delta_turn} | {bm} | {mcap} | {cheap} | {size} |"
        )
    return "\n".join(lines)
