"""Run the experiments of the paper on GFS forecasts and Kalshi's daily-high markets (#3119).

The paper asks whether a free weather forecast, as it was issued, holds information that
Kalshi's prices for a day's high temperature lack. It reads four series: New York's
Central Park, Chicago Midway, Miami and Austin Bergstrom. Each market pays 1 dollar when
the high in the National Weather Service's daily climate report is in its range.

The study pulls four sources into a local cache, ``~/.cache/open-familyoffice/weather-study``.
The cache is never committed and never published:

- Kalshi's markets of each series, from its public API (``kalshi.series_markets``).
- The best yes bid and ask at each decision time, from Kalshi's hourly candlesticks.
- The GFS forecast of each hour's 2 m temperature, 24 and 48 hours before. It comes from
  Open-Meteo's Previous Runs API, model ``gfs_global``.
- The observed daily high of each station, from NOAA's Applied Climate Information System
  (ACIS). The error model reads only days two or more days before the day forecast.

There are two decision times. The day before, at 12:00 local standard time, the study reads
the forecast made 48 hours before each hour. The day itself, at 10:00 local standard time,
it reads the forecast made 24 hours before each hour. Every run behind these values was out
some hours before the decision (the paper's Method gives the margins).

The results go to ``papers/weather-forecast-kalshi/results.jsonl``:

    uv run python scripts/weather_kalshi_study.py
    uv run python scripts/paper_figures.py weather-forecast-kalshi

A rerun reads the cache. Delete the cache to pull again.
"""

from __future__ import annotations

import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

sys.path.insert(0, str(Path(__file__).resolve().parent))

import weather_kalshi_measures as wm  # noqa: E402
from weather_kalshi_results import CITIES, DECISIONS, results  # noqa: E402

from open_familyoffice.data.markets import kalshi, web  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = "weather-forecast-kalshi"
OUT = ROOT / "papers" / PAPER / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice" / "weather-study"
AGENT = web.AGENT  # the project and its repository, with no personal details

FIRST = date(2021, 3, 1)  # Open-Meteo's GFS 2 m temperature archive starts in March 2021
LAST = date(2026, 12, 15)  # the last day of the sample: every market of it has settled
# GFS alone. Open-Meteo's "gfs_seamless" gives NCEP's HRRR at a 1-day lead from 2024.
# That would change the model in the middle of the sample.
MODEL = "gfs_global"
OPEN_METEO = "https://previous-runs-api.open-meteo.com/v1/forecast"
ACIS = "https://data.rcc-acis.org/StnData"
CANDLES = kalshi.URL + "/markets/candlesticks"
BATCH = 100  # the most tickers in one candlestick request
WORKERS = 16  # candlestick requests at once
RATE = 4.0  # requests a second to Kalshi, below its limit, so that few answers are 429
_PACE = threading.Lock()
_NEXT = [0.0]  # the earliest time of the next request
MONTHS = {
    m: k
    for k, m in enumerate(
        ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1
    )
}
EVENT = re.compile(r"-(\d{2})([A-Z]{3})(\d{2})$")
PREFIX = "temperature_2m_previous_day"  # Open-Meteo's field, before the lead in days
KEEP = (
    "ticker",
    "event_ticker",
    "open_time",
    "close_time",
    "result",
    "strike_type",
    "yes_sub_title",
    "floor_strike",
    "cap_strike",
    "volume_fp",
)


def event_day(event: str) -> date | None:
    """The day of an event from its ticker, such as ``KXHIGHNY-26OCT15`` for 15 October 2026.

    Args:
        event: The event's ticker.
    """
    found = EVENT.search(event)
    if not found:
        return None
    return date(2000 + int(found[1]), MONTHS[found[2]], int(found[3]))


def _json(url: str, body: dict | None = None) -> Any:  # pragma: no cover (network)
    """One JSON document, by GET, or by POST with a JSON body.

    Args:
        url: The URL.
        body: The JSON body of a POST, or None for a GET.
    """
    data = None if body is None else json.dumps(body).encode()
    headers = {"User-Agent": AGENT, "Content-Type": "application/json"}
    request = urllib.request.Request(url, data=data, headers=headers)  # noqa: S310
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
        return json.load(response)


def _cached(name: str, make: Callable[[], Any]) -> Any:  # pragma: no cover (local cache)
    """A cached JSON document, made once.

    Args:
        name: The file's name in the cache.
        make: Makes the document when the cache has none.
    """
    path = CACHE / name
    if path.exists():
        return json.loads(path.read_text())
    value = make()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))
    return value


def markets(series: str) -> list[dict]:  # pragma: no cover (network)
    """Every market of a series, with only the fields that the study reads.

    Args:
        series: The series' ticker.
    """

    def make() -> list[dict]:
        found = kalshi.series_markets(series, kalshi.get)
        return [{k: m.get(k) for k in KEEP} for m in found.values()]

    return _cached(f"markets-{series}.json", make)


def forecasts(city: str) -> dict[str, list]:  # pragma: no cover (network)
    """Open-Meteo's GFS hourly temperatures, as predicted 24 and 48 hours before.

    Args:
        city: A key of :data:`CITIES`.
    """
    _, _, lat, lon, _ = CITIES[city]
    hours: dict[str, list] = {
        "time": [],
        "temperature_2m_previous_day1": [],
        "temperature_2m_previous_day2": [],
    }
    # One request a year keeps each answer small, and the cache keeps each year apart.
    for year in range(FIRST.year, LAST.year + 1):
        start, end = max(FIRST, date(year, 1, 1)), min(LAST + timedelta(1), date(year, 12, 31))

        def make(start: date = start, end: date = end) -> dict:
            query = {
                "latitude": lat,
                "longitude": lon,
                "models": MODEL,
                "hourly": "temperature_2m_previous_day1,temperature_2m_previous_day2",
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
                "temperature_unit": "fahrenheit",
                "timezone": "GMT",
            }
            return _json(OPEN_METEO + "?" + urllib.parse.urlencode(query))["hourly"]

        part = _cached(f"{MODEL}-{city}-{year}.json", make)
        for key in hours:
            hours[key] += part[key]
    return hours


def observed(city: str) -> dict[date, int]:  # pragma: no cover (network)
    """The observed daily high of a station, from ACIS.

    Args:
        city: A key of :data:`CITIES`.
    """
    station = CITIES[city][1]
    body = {
        "sid": station,
        "sdate": (FIRST - timedelta(400)).isoformat(),
        "edate": LAST.isoformat(),
        "elems": "maxt",
    }
    rows = _cached(f"acis-{station}.json", lambda: _json(ACIS, body)["data"])
    return {date.fromisoformat(d): int(v) for d, v in rows if v.lstrip("-").isdigit()}


def _dollars(side: dict | None, key: str) -> float | None:
    """A candle's price field in dollars, from either of Kalshi's two field names.

    Args:
        side: The candle's ``yes_bid`` or ``yes_ask`` object.
        key: ``close``, ``open`` and so on.
    """
    if not side:
        return None
    value = side.get(f"{key}_dollars", side.get(key))
    return None if value is None else float(value)


def _read(url: str, tries: int = 5) -> Any:  # pragma: no cover (network)
    """One of Kalshi's JSON documents, tried again after a dropped connection.

    Args:
        url: The URL.
        tries: The most tries.
    """
    for k in range(tries):
        with _PACE:  # one request each 1 / RATE seconds across the threads
            wait = _NEXT[0] - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _NEXT[0] = max(_NEXT[0], time.monotonic()) + 1 / RATE
        try:
            return kalshi.get(url)
        except urllib.error.URLError as error:
            if isinstance(error, urllib.error.HTTPError) or k == tries - 1:
                raise
            time.sleep(2**k)
    return None


def _candles(found: list[dict]) -> dict[str, list]:
    """The yes bid and ask at the end of each hour, from Kalshi's candlesticks.

    Args:
        found: The candlesticks.

    Returns:
        By the hour's end as a UNIX time in a string, the bid and the ask.
    """
    return {
        str(c["end_period_ts"]): [
            _dollars(c.get("yes_bid"), "close"),
            _dollars(c.get("yes_ask"), "close"),
        ]
        for c in found
    }


def cutoff() -> datetime:  # pragma: no cover (network)
    """Kalshi's cutoff: a market settled before it is only in the historical tier."""
    found = _cached("cutoff.json", lambda: _read(kalshi.URL + "/historical/cutoff"))
    return datetime.fromisoformat(found["market_settled_ts"].replace("Z", "+00:00"))


def quotes(day: date, listed: list[dict], cut: datetime
           ) -> dict[str, dict[int, tuple]]:  # pragma: no cover (network)  # fmt: skip
    """The best yes bid and ask at the end of each hour, for the markets of one day.

    The window runs from :data:`wm.STALE` seconds before the earliest decision time of the
    day to the latest. A market in the live tier is read in batches of :data:`BATCH`
    tickers. A market that settled before Kalshi's cutoff is only in the historical tier,
    which has no batch endpoint, so it is read alone.

    Args:
        day: The day forecast.
        listed: The markets of that day in every city.
        cut: Kalshi's cutoff (:func:`cutoff`).

    Returns:
        By ticker, by the hour's end as a UNIX time, the bid and the ask.
    """
    times = [
        wm.at_local(day - timedelta(before), hour, CITIES[c][4]).timestamp()
        for before, hour, _ in DECISIONS.values()
        for c in CITIES
    ]
    start, end = int(min(times)) - wm.STALE, int(max(times))
    window = {"start_ts": start, "end_ts": end, "period_interval": 60}

    def make() -> dict:
        found: dict[str, dict[str, list]] = {}
        # Live markets come in batches. Settled markets before the cutoff come one at a time.
        live = [m["ticker"] for m in listed if _closed(m) >= cut]
        for k in range(0, len(live), BATCH):
            query = {"market_tickers": ",".join(live[k : k + BATCH]), **window}
            page = _read(CANDLES + "?" + urllib.parse.urlencode(query))
            for market in page.get("markets", []):
                found[market["market_ticker"]] = _candles(market.get("candlesticks", []))
        for market in listed:
            if _closed(market) < cut:
                url = (
                    f"{kalshi.URL}/historical/markets/{market['ticker']}/candlesticks?"
                    + urllib.parse.urlencode(window)
                )
                found[market["ticker"]] = _candles(_read(url).get("candlesticks", []))
        return found

    raw = _cached(f"quotes/{day.isoformat()}.json", make)
    return {t: {int(s): tuple(q) for s, q in hours.items()} for t, hours in raw.items()}


def _closed(market: dict) -> datetime:
    """A market's close time.

    Args:
        market: Kalshi's record.
    """
    return datetime.fromisoformat(market["close_time"].replace("Z", "+00:00"))


def _load() -> tuple[dict, dict, dict, dict]:  # pragma: no cover (network and local cache)
    """The settled markets by day, the forecast highs, the observed highs and the errors.

    Returns:
        The markets of each day with their cities, the forecast high by city, lead and day,
        the ACIS high by city and day, and the errors by city and lead.
    """
    by_day: dict[date, list[tuple[str, dict]]] = {}
    highs: dict[str, dict[int, dict[date, float]]] = {}
    seen: dict[str, dict[date, int]] = {}
    for city, (series, *_rest, offset) in CITIES.items():
        for market in markets(series):
            day = event_day(market["event_ticker"] or "")
            if day and FIRST <= day <= LAST and market["result"] in ("yes", "no"):
                by_day.setdefault(day, []).append((city, market))
        hourly = forecasts(city)
        highs[city] = {
            lead: wm.daily_highs(hourly["time"], hourly[f"{PREFIX}{lead}"], offset)
            for lead in (1, 2)
        }
        seen[city] = observed(city)
    # A day's error is known only where ACIS gives that day's high.
    errors = {
        (c, lead): {d: seen[c][d] - f for d, f in highs[c][lead].items() if d in seen[c]}
        for c in CITIES
        for lead in (1, 2)
    }
    return by_day, highs, seen, errors


def _row(city: str, day: date, market: dict, name: str, found: dict, load: tuple
         ) -> dict | None:  # pragma: no cover (local cache)  # fmt: skip
    """One market at one decision time, or None when it can't be read then.

    Args:
        city: The market's city.
        day: The day forecast.
        market: Kalshi's record.
        name: A key of :data:`DECISIONS`.
        found: The quotes of the day (:func:`quotes`).
        load: What :func:`_load` returns.
    """
    _, highs, seen, errors = load
    span = wm.bucket(market)
    before, hour, lead = DECISIONS[name]
    at = wm.at_local(day - timedelta(before), hour, CITIES[city][4])
    opened = datetime.fromisoformat(market["open_time"].replace("Z", "+00:00"))
    forecast = highs[city][lead].get(day)
    model = wm.error_model(errors[(city, lead)], day)
    if span is None or opened > at or forecast is None or model is None:
        return None
    bid, ask = wm.quote_at(found.get(market["ticker"], {}), int(at.timestamp()))
    return {
        "city": city, "day": day, "decision": name, "ticker": market["ticker"], "span": span,
        "bid": bid, "ask": ask, "forecast": forecast, "bias": model[0], "spread": model[1],
        "chance": wm.chance(span, forecast, model), "paid": int(market["result"] == "yes"),
        "observed": seen[city].get(day), "volume": float(market["volume_fp"] or 0),
    }  # fmt: skip


def rows() -> list[dict]:  # pragma: no cover (network and local cache)
    """One row a market and decision time, with its quote, forecast, chance and outcome."""
    load = _load()
    by_day = load[0]
    cut = cutoff()
    bar = Progress("days of quotes pulled", len(by_day))  # (#1120)
    with ThreadPoolExecutor(WORKERS) as pool:
        for _ in pool.map(lambda d: quotes(d, [m for _, m in by_day[d]], cut), by_day):
            bar.step()
    out = []
    for day in sorted(by_day):
        found = quotes(day, [m for _, m in by_day[day]], cut)
        for city, market in by_day[day]:
            for name in DECISIONS:
                row = _row(city, day, market, name, found, load)
                if row:
                    out.append(row)
    return out


def main() -> None:  # pragma: no cover (network and local cache)
    """Pull what the cache lacks, run the experiments and write ``results.jsonl``."""
    table = rows()
    lines = results(table)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))
    print(f"{len(table)} rows, {len(lines)} results -> {OUT.relative_to(ROOT)}")
    stamp = datetime.now(UTC).isoformat(timespec="seconds")
    print(f"written {stamp}")


if __name__ == "__main__":  # pragma: no cover
    main()
