"""Pre-release economic forecasts and surprises from Kalshi strike ladders (#1405).

Each release family has a ``.forecast`` series and a ``.surprise`` series.
A greater-than market at strike ``x`` prices ``P(X > x)``. The fetcher reads hourly
candles from the seven days ending at the pre-release cutoff, across both live and
historical Kalshi tiers. It keeps an event only when two adjacent listed strikes
bracket one half without inversion.

A surprise also needs a release on the day of its forecast (#4342). When a release slips after
its markets have closed, as in the shutdown of October 2025, the forecast is weeks old at the
print. FRED's release calendar shows the days on which each release came out.
"""

from __future__ import annotations

import logging
import math
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any
from urllib.error import HTTPError
from urllib.parse import quote

from labinacan.progress import Progress

from open_familyoffice.data.macro import releases
from open_familyoffice.data.macro.gdelt import FUTURE_GRACE
from open_familyoffice.data.macro.nyse_calendar import ET as NEW_YORK
from open_familyoffice.data.markets import kalshi
from open_familyoffice.storage.lapsed_forecasts import DATASET as DATASET
from open_familyoffice.storage.lapsed_forecasts import FORECAST as FORECAST
from open_familyoffice.storage.lapsed_forecasts import FORECAST_TIME, forecast_day
from open_familyoffice.storage.lapsed_forecasts import SURPRISE as SURPRISE
from open_familyoffice.store.store import KNOWN, Bar

log = logging.getLogger(__name__)
WINDOW = timedelta(days=7)
LEAD = timedelta(minutes=30)  # pre-release buffer before scheduled publication
# Each family maps to (Kalshi series, ET release hour, ET release minute, discrete grid).
FAMILIES: dict[str, tuple[str, int, int, bool]] = {
    "cpi": ("KXCPI", 8, 30, True),
    "payrolls": ("KXPAYROLLS", 8, 30, False),
    "fed": ("KXFED", 14, 0, True),
    "gdp": ("KXGDP", 8, 30, False),
}
# FRED's id of each family's release (:data:`releases.RELEASES`). The Fed has none: its statements
# come on days that are set a year ahead, and none has slipped since these markets began.
CALENDAR = {"cpi": 10, "payrolls": 50, "gdp": 53}


def median(listed: list[float], prices: dict[float, float], discrete: bool) -> float | None:
    """Return the implied median when adjacent listed strikes bracket 0.50.

    Args:
        listed: Sorted distinct strikes listed for the event.
        prices: Probability above each traded strike.
        discrete: True when the strike step equals the release print quantum.

    Returns:
        The implied median, or None when strikes leave a gap, invert, or stay on one side.
    """
    above = [s for s, p in prices.items() if p > 0.5]
    below = [s for s, p in prices.items() if p <= 0.5]
    if not above or not below:
        return None
    lo, hi = max(above), min(below)
    if listed.index(hi) != listed.index(lo) + 1:
        return None
    if discrete:
        return hi
    p_lo, p_hi = prices[lo], prices[hi]
    return round(lo + (hi - lo) * (p_lo - 0.5) / (p_lo - p_hi), 6)


def parse_actual(
    markets: list[dict[str, Any]], listed: list[float], discrete: bool
) -> float | None:
    """Extract the realised release value from settled markets of one event.

    Args:
        markets: Greater-than markets for one Kalshi event.
        listed: Sorted distinct strikes listed for the event.
        discrete: True when the resolved strike ladder identifies the exact print.

    Returns:
        The realised release value, or None when it cannot be determined cleanly.
    """
    settled = [m for m in markets if m.get("result") in ("yes", "no") and m.get("settlement_ts")]
    if not settled:
        return None
    parsed: set[float] = set()
    for market in settled:
        raw = str(market.get("expiration_value") or "").strip().rstrip("%").replace(",", "")
        try:
            value = float(raw)
        except ValueError:
            parsed.clear()
            break
        if not math.isfinite(value):
            return None
        parsed.add(value)
    if len(parsed) == 1:
        return parsed.pop()
    if not discrete:
        return None
    # Some Fed markets record free text such as "Yes" instead of a numeric rate.
    yes = [float(m["floor_strike"]) for m in settled if m["result"] == "yes"]
    no = [float(m["floor_strike"]) for m in settled if m["result"] == "no"]
    if yes and no and listed.index(min(no)) == listed.index(max(yes)) + 1:
        return min(no)
    return None


def event_cutoff(markets: list[dict[str, Any]], hour: int, minute: int) -> datetime:
    """Return the pre-release forecast cutoff in UTC.

    Args:
        markets: Markets for one Kalshi event.
        hour: Scheduled release hour in America/New_York.
        minute: Scheduled release minute in America/New_York.

    Returns:
        The earlier of the market close and 30 minutes before the scheduled release.
    """
    close = max(datetime.fromisoformat(m["close_time"]) for m in markets)
    day = close.astimezone(NEW_YORK).date()
    release = datetime(day.year, day.month, day.day, hour, minute, tzinfo=NEW_YORK).astimezone(UTC)
    return min(close, release - LEAD)


def _candle_price(rows: list[dict[str, Any]], start: int, end: int) -> float | None:
    """Return the last traded candle close in ``(start, end]``, or None.

    Args:
        rows: Kalshi candlestick records for one market.
        start: Exclusive lower timestamp bound in POSIX seconds.
        end: Inclusive upper timestamp bound in POSIX seconds.
    """
    traded: list[tuple[int, float]] = []
    for row in rows:
        ts = row["end_period_ts"]
        if not (start < ts <= end):
            continue
        if float(row.get("volume", row.get("volume_fp", 0))) <= 0:
            continue
        price_box = row.get("price") or {}
        raw = price_box.get("close_dollars", price_box.get("close"))
        if raw is None:
            continue
        price = float(raw)
        if 0.0 <= price <= 1.0:
            traded.append((ts, price))
    return max(traded)[1] if traded else None


def event_prices(tickers: list[str], cutoff: datetime, read: kalshi.Get) -> dict[str, float]:
    """Read the last pre-cutoff traded price for each market ticker in one event.

    Args:
        tickers: Market tickers for one event.
        cutoff: Pre-release cutoff in UTC.
        read: Reads one Kalshi JSON URL.

    Returns:
        Mapping of market ticker to yes price in dollars.
    """
    end = int(cutoff.timestamp())
    start = int((cutoff - WINDOW).timestamp())
    query = f"start_ts={start}&end_ts={end}&period_interval=60"
    prices: dict[str, float] = {}
    seen: set[str] = set()
    # Batch-read live-tier markets in one request before falling back to historical candles.
    joined = quote(",".join(tickers), safe=",")
    batch = read(f"{kalshi.URL}/markets/candlesticks?market_tickers={joined}&{query}")
    for entry in batch.get("markets", []):
        ticker = entry["market_ticker"]
        seen.add(ticker)
        price = _candle_price(entry.get("candlesticks", []), start, end)
        if price is not None:
            prices[ticker] = price
    for ticker in tickers:
        if ticker in seen:
            continue
        try:
            encoded = quote(ticker, safe="")
            rows = read(f"{kalshi.URL}/historical/markets/{encoded}/candlesticks?{query}")[
                "candlesticks"
            ]
        except HTTPError as exc:
            if exc.code != 404:
                raise
            continue
        price = _candle_price(rows, start, end)
        if price is not None:
            prices[ticker] = price
    return prices


def _parse_symbol(symbol: str) -> tuple[str, str, int, int, bool]:
    """Validate ``<family>.<kind>`` and return its Kalshi schedule tuple.

    Args:
        symbol: Requested series symbol in ``<family>.<kind>`` form.
    """
    parts = symbol.split(".")
    if len(parts) != 2 or parts[0] not in FAMILIES or parts[1] not in (FORECAST, SURPRISE):
        raise ValueError(f"unknown release forecast series {symbol!r}")
    series, hour, minute, discrete = FAMILIES[parts[0]]
    return parts[1], series, hour, minute, discrete


_Candidate = tuple[datetime, datetime, list[float], list[dict[str, Any]], float | None]


def _collect_candidates(
    markets_map: dict[str, dict[str, Any]],
    kind: str,
    hour: int,
    minute: int,
    discrete: bool,
    since: datetime | None,
    now: datetime,
) -> list[_Candidate]:
    """Group valid greater-than markets by event and filter eligible events.

    An event whose settlement time is more than :data:`FUTURE_GRACE` ahead is left out, because
    that time can't be right (#3846). A later pull reads the event again.

    Args:
        markets_map: Market records keyed by ticker.
        kind: Either ``forecast`` or ``surprise``.
        hour: Scheduled release hour in New York time.
        minute: Scheduled release minute in New York time.
        discrete: True when the strike step equals the print quantum.
        since: Latest timestamp already stored, or None.
        now: Current UTC time.
    """
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    # Keep only greater-than threshold markets that carry a strike and close time.
    for market in markets_map.values():
        if (
            market.get("strike_type") == "greater"
            and market.get("floor_strike") is not None
            and market.get("close_time")
        ):
            groups[market["event_ticker"]].append(market)
    candidates: list[_Candidate] = []
    # Skip events whose cutoff is still ahead, or surprises whose settlement is incomplete.
    for markets in groups.values():
        cutoff = event_cutoff(markets, hour, minute)
        if cutoff > now:
            continue
        listed = sorted({float(m["floor_strike"]) for m in markets})
        actual: float | None = None
        when = cutoff
        if kind == SURPRISE:
            actual = parse_actual(markets, listed, discrete)
            if actual is None:
                continue
            when = max(
                datetime.fromisoformat(m["settlement_ts"])
                for m in markets
                if m.get("result") in ("yes", "no") and m.get("settlement_ts")
            )
            if when > now + FUTURE_GRACE:
                event = markets[0]["event_ticker"]
                log.warning("Kalshi: %s settled in the future, at %s", event, when.isoformat())
                continue
        if since is not None and when <= since:
            continue
        candidates.append((when, cutoff, listed, markets, actual))
    candidates.sort(key=lambda item: item[0])
    return candidates


def _on_time(
    candidates: list[_Candidate], release: int, listed: Callable[[int], list[str]]
) -> list[_Candidate]:
    """The events whose release came out on the day of the forecast (#4342).

    A later pull reads the other events again, so a day that FRED lists late is not lost.

    Args:
        candidates: The events (:func:`_collect_candidates`). With none, FRED isn't asked.
        release: FRED's id of the release.
        listed: Reads the days on which a release came out (:func:`releases.listed`).
    """
    if not candidates:
        return []
    days = {date.fromisoformat(day) for day in listed(release)}
    kept = []
    for candidate in candidates:
        day = forecast_day(candidate[1])
        if day in days:
            kept.append(candidate)
        else:
            event = candidate[3][0]["event_ticker"]
            log.warning("Kalshi: %s has a forecast of %s, a day with no release", event, day)
    return kept


def fetch(
    symbol: str,
    horizon: str,
    last: str | None,
    read: kalshi.Get = kalshi.get,
    listed: Callable[[int], list[str]] = releases.listed,
) -> list[Bar]:
    """Read pre-release Kalshi forecasts or realised surprises for one economic release.

    Args:
        symbol: ``<family>.forecast`` or ``<family>.surprise`` for a supported family.
        horizon: Unused bar horizon parameter.
        last: Last bar already stored, in ISO format.
        read: Reads one Kalshi JSON URL.
        listed: Reads the days on which a release came out, by FRED's id. Only a surprise of a
            family in :data:`CALENDAR` asks for them.

    Returns:
        Bars ordered by timestamp, each with ``known`` stamped in POSIX seconds.
    """
    del horizon  # forecasts and surprises are event-level daily series
    kind, series, hour, minute, discrete = _parse_symbol(symbol)
    now = datetime.now(UTC)
    since = datetime.fromisoformat(last) if last else None
    markets_map = kalshi.series_markets(series, read)
    candidates = _collect_candidates(markets_map, kind, hour, minute, discrete, since, now)
    release = CALENDAR.get(symbol.split(".")[0])
    if kind == SURPRISE and release is not None:
        candidates = _on_time(candidates, release, listed)
    progress = Progress(f"{DATASET} {symbol}", len(candidates))  # pragma: no mutate
    result: list[Bar] = []
    for when, cutoff, strikes, markets, actual in candidates:
        progress.step()
        raw_prices = event_prices([m["ticker"] for m in markets], cutoff, read)
        strike_prices = {
            float(m["floor_strike"]): raw_prices[m["ticker"]]
            for m in markets
            if m["ticker"] in raw_prices
        }
        forecast = median(strikes, strike_prices, discrete)
        if forecast is None:
            continue
        values: dict[str, float] = {
            "forecast": forecast,
            FORECAST_TIME: cutoff.timestamp(),
            KNOWN: when.timestamp(),
        }
        if actual is not None:
            values["actual"] = actual
            values["surprise"] = round(actual - forecast, 6)
        result.append(Bar(when.isoformat(), values))
    return result
