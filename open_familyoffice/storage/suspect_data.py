"""The data side of the suspect-bar diagnostic: peers, flagged bars and flattened bars (#3051).

It was in :mod:`storage.suspect_bars`. Its reruns split into a simulate and a judge phase
(#3196), so this part moved out to keep that module under its line limit. That module imports
these names again, so ``suspect_bars.flagged_bars`` still names them.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from collections.abc import Set as AbstractSet
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets.actions import consistent, suspect_splits
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.schedule import DAILY, bar_horizon
from open_familyoffice.store import quality
from open_familyoffice.units import Registry, Source

if TYPE_CHECKING:  # the harness imports the diagnostic, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Records

CONFIRM_RATIO = 0.5  # peer return must match sign and reach at least this share of the move
_OHLC = ("Open", "High", "Low", "Close")
# Registered ETF, spot, or sister-contract peers for each futures ticker.
PEERS: Mapping[str, tuple[str, ...]] = {
    "6E": ("EURUSD",),
    "CL": ("USO", "DCOILWTICO"),
    "ES": ("SPY", "IVV"),
    "GC": ("GLD", "MGC"),
    "HG": ("DBB",),
    "MGC": ("GC", "GLD"),
    "NQ": ("QQQ",),
    "SI": ("SLV",),
    "ZB": ("TLT",),
    "ZN": ("IEF",),
}


def _peer_sources_for(registry: Registry, ticker: str) -> list[Source]:
    """Registered peer sources for one futures ticker (secondary sources and matching ETFs).

    Args:
        registry: The registry.
        ticker: A futures ticker id present in ``registry.tickers``.

    Returns:
        Deduplicated peer sources in deterministic order.
    """
    unit = registry.tickers[ticker]
    sources: list[Source] = list(unit.sources[1:])
    for peer_id in PEERS.get(ticker, ()):
        peer = registry.tickers.get(peer_id)
        if peer is not None and peer.sources:
            sources.append(peer.price(DAILY))
    return list(dict.fromkeys(sources))


def peer_sources(registry: Registry, tickers: Sequence[str]) -> list[Source]:
    """Daily peer sources to fetch for any futures tickers in ``tickers``.

    Args:
        registry: The registry.
        tickers: Ticker ids read by a strategy or its benchmark.

    Returns:
        Deduplicated peer sources across all futures in ``tickers``.
    """
    out: list[Source] = []
    for ticker in tickers:
        unit = registry.tickers.get(ticker)
        if unit is not None and unit.contract is not None:
            out.extend(_peer_sources_for(registry, ticker))
    return list(dict.fromkeys(out))


def flagged_bars(
    records: Records,
    futures: Mapping[str, Source],
    at: datetime,
    horizon: str,
    sigmas: float = quality.BAD_TICK,
) -> dict[str, list[tuple[datetime, float]]]:
    """Flagged bars for each futures ticker using the same rules as :mod:`quality`.

    Combines :func:`quality.bad_ticks` at ``sigmas`` with :func:`actions.suspect_splits`.

    Args:
        records: Each series' stored lines.
        futures: Each futures ticker's primary price source.
        at: Evaluation timestamp.
        horizon: The strategy's horizon.
        sigmas: Bad-tick threshold in trailing standard deviations.

    Returns:
        Mapping from ticker to sorted ``(time, return)`` pairs for every flagged bar.
    """
    delays = backfill(bar_horizon(horizon))
    out: dict[str, list[tuple[datetime, float]]] = {}
    for ticker, src in futures.items():
        delay = delays.get(src.dataset)
        bars = [
            (b.time, b.close)
            for b in consistent(records[src], at, delay)
            if b.close is not None and b.close > 0
        ]
        times = [t for t, _ in bars]
        closes = [c for _, c in bars]
        by_time = {tick.time: tick.move for tick in quality.bad_ticks(times, closes, sigmas)}
        idx_by_time = {t: i for i, t in enumerate(times)}
        # Union suspect splits with >sigmas bad ticks so both quality checks are covered.
        for split_time in suspect_splits(records[src], at, delay):
            i = idx_by_time.get(split_time)
            if i and split_time not in by_time:
                by_time[split_time] = closes[i] / closes[i - 1] - 1.0
        if by_time:
            out[ticker] = sorted(by_time.items())
    return out


def peer_returns(
    registry: Registry,
    records: Records,
    ticker: str,
    at: datetime,
) -> list[dict[date, float]]:
    """Daily return maps of all available registered peer series for ``ticker``.

    Args:
        registry: The registry.
        records: Stored lines keyed by source.
        ticker: Futures ticker id.
        at: Evaluation timestamp (only bars known at ``at`` are read).

    Returns:
        One ``{date: daily_return}`` mapping per peer source present in ``records``.
    """
    delays = backfill(DAILY)
    out: list[dict[date, float]] = []
    for src in _peer_sources_for(registry, ticker):
        raw = records.get(src)
        if not raw:
            continue
        bars = [
            (b.time, b.close)
            for b in consistent(raw, at, delays.get(src.dataset))
            if b.close is not None and b.close > 0
        ]
        if len(bars) < 2:
            continue
        rmap = {bars[i][0].date(): bars[i][1] / bars[i - 1][1] - 1.0 for i in range(1, len(bars))}
        out.append(rmap)
    return out


def is_confirmed(
    day: date,
    move: float,
    peers: Sequence[Mapping[date, float]],
    ratio: float = CONFIRM_RATIO,
) -> bool:
    """Whether any peer series moved in the same direction by at least ``ratio * |move|``.

    Args:
        day: Trading date of the flagged bar.
        move: Flagged bar's return.
        peers: Daily return maps of the ticker's registered peers.
        ratio: Minimum peer-to-future magnitude ratio required to confirm.

    Returns:
        True if at least one peer confirms the move on ``day``.
    """
    return any(
        (peer_move := pm.get(day)) is not None
        and peer_move * move > 0.0
        and abs(peer_move) >= ratio * abs(move)
        for pm in peers
    )


def unconfirmed_dates(
    flagged: Mapping[str, Sequence[tuple[datetime, float]]],
    peers: Mapping[str, Sequence[Mapping[date, float]]],
    ratio: float = CONFIRM_RATIO,
) -> dict[str, set[date]]:
    """Flagged dates per ticker that no registered peer series confirms.

    Args:
        flagged: Flagged ``(time, move)`` bars per futures ticker.
        peers: Peer return maps per futures ticker.
        ratio: Minimum peer-to-future magnitude ratio required to confirm.

    Returns:
        Mapping from ticker to set of unconfirmed flagged dates (omitting empty sets).
    """
    out: dict[str, set[date]] = {}
    for ticker, bars in flagged.items():
        ticker_peers = peers.get(ticker, ())
        kept = {
            t.date() for t, move in bars if not is_confirmed(t.date(), move, ticker_peers, ratio)
        }
        if kept:
            out[ticker] = kept
    return out


def replace_bars(lines: Sequence[dict[str, Any]], dates: AbstractSet[date]) -> list[dict[str, Any]]:
    """Replace each flagged date's OHLC prices with the previous unflagged close.

    Consecutive flagged dates carry forward the last unflagged close so each produces a
    zero move. Non-price fields and lines outside ``dates`` are preserved unchanged.

    Args:
        lines: A series' stored lines, in the order written.
        dates: Calendar dates whose bars should be flattened.

    Returns:
        Modified copy of ``lines``.
    """
    if not dates:
        return list(lines)
    newest: dict[str, float] = {}
    for line in lines:
        close = (line.get("values") or {}).get("Close")
        if isinstance(close, int | float) and close > 0:
            newest[line["time"]] = float(close)
    replacements: dict[str, float] = {}
    last_good: float | None = None
    # Carry forward the last unflagged close so consecutive flagged bars each have zero move.
    for stamp in sorted(newest, key=datetime.fromisoformat):
        if datetime.fromisoformat(stamp).date() in dates:
            if last_good is not None:
                replacements[stamp] = last_good
        else:
            last_good = newest[stamp]
    if not replacements:
        return list(lines)
    out: list[dict[str, Any]] = []
    for line in lines:
        fill = replacements.get(line["time"])
        if fill is None:
            out.append(line)
            continue
        values = dict(line["values"])
        for field in _OHLC:
            if field in values:
                values[field] = fill
        values["Close"] = fill
        out.append({**line, "values": values})
    return out
