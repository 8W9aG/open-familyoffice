"""Pull every settled Rotten Tomatoes market on Kalshi, with all its trades (#4996).

Kalshi lists a film's score as one event, with a market for each threshold. Since 30 December
2025 every film is in the series ``KXRT``. Before that, each film had a series of its own, such as
``KXRTWICKED``. The script reads both kinds, and it filters no market by its volume.

    uv run python scripts/kalshi_rotten_tomatoes_pull.py [--cache DIR]

The cache holds one file for each series' markets and one for each market's trades. A settled
market never changes, so a stopped or later pull reads only what is missing. The cache stays on
this machine: never commit it or publish it.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.markets import kalshi

CACHE = Path.home() / ".cache/open-familyoffice/kalshi-rotten-tomatoes"
SERIES = "KXRT"  # the series of every film since 30 December 2025
SOURCE = "rotten tomatoes"  # in the title, a tag or a settlement source of each film's series
LIVE_TRADES = f"{kalshi.URL}/markets/trades?"  # the live tier's trades, as kalshi.trades asks
WORKERS = 4  # requests at a time: Kalshi answers 429 to more
KEEP = ("ticker", "event_ticker", "title", "open_time", "close_time", "rules_primary", "result",
        "settlement_value_dollars", "floor_strike", "strike_type", "volume_fp")  # fmt: skip


def film_series(read: kalshi.Get) -> list[str]:
    """Every series that settles on a Rotten Tomatoes score, or names it.

    Args:
        read: Reads a URL as JSON.

    Returns:
        The series' tickers, in order.
    """
    found = read(f"{kalshi.URL}/series?category=Entertainment")["series"]
    return sorted(s["ticker"] for s in found if SOURCE in json.dumps(s).lower())


def cached(path: Path, make: Callable[[], Any]) -> Any:
    """A JSON file of the cache, made once.

    Args:
        path: The file.
        make: Makes its value when there is no file.

    Returns:
        The value.
    """
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")  # a stopped pull leaves no half file
        part.write_text(json.dumps(make()), encoding="utf-8")
        part.replace(path)
    return json.loads(path.read_text(encoding="utf-8"))


def settled(series: str, read: kalshi.Get) -> list[dict[str, Any]]:
    """A series' settled markets, with only the fields that the study reads.

    Args:
        series: The series' ticker.
        read: Reads a URL as JSON.

    Returns:
        The markets' records.
    """
    return [
        {key: record.get(key) for key in KEEP}
        for record in kalshi.series_markets(series, read).values()
        if record.get("settlement_value_dollars") is not None and record.get("settlement_ts")
    ]


def archive_only(read: kalshi.Get) -> kalshi.Get:
    """A reader that skips the live tier's trades, which halves the requests for an old market.

    Kalshi moves every trade from before its cutoff to the historical tier. On 2027-01-02, that
    tier alone gave each trade of 13 sampled markets that closed before the cutoff.

    Args:
        read: Reads a URL as JSON.

    Returns:
        The reader. It answers a request for live trades with an empty page.
    """
    return lambda url: {"trades": []} if url.startswith(LIVE_TRADES) else read(url)


def trades(ticker: str, read: kalshi.Get) -> list[list[Any]]:
    """A market's trades on the book, oldest first. A block trade is a private deal, so it is out.

    Args:
        ticker: The market's ticker.
        read: Reads a URL as JSON.

    Returns:
        For each trade: its time, the yes price in dollars, the contracts, and whether the taker
        bought yes.
    """
    return sorted(
        [t["created_time"], float(t["yes_price_dollars"]), float(t["count_fp"]),
         t["taker_outcome_side"] == "yes"]
        for t in kalshi.trades(ticker, None, read)
        if not t.get("is_block_trade")
    )  # fmt: skip


def pull(cache: Path, read: kalshi.Get = kalshi.get) -> tuple[int, int]:
    """Pull the markets and the trades that the cache lacks.

    Args:
        cache: The cache's folder.
        read: Reads a URL as JSON.

    Returns:
        The number of markets, and the number of their events.
    """
    names = film_series(read)
    listing = Progress("series listed", len(names))

    def markets(series: str) -> list[dict[str, Any]]:
        """One series' markets, from the cache when it has them.

        Args:
            series: The series' ticker.
        """
        return list(cached(cache / "series" / f"{series}.json", lambda: settled(series, read)))

    found: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(WORKERS) as pool:
        for records in pool.map(markets, names):
            found |= {record["ticker"]: record for record in records}
            listing.step()
        # The cutoff moves, so each pull reads it. A market closed before it needs one tier.
        cutoff = datetime.fromisoformat(
            read(f"{kalshi.URL}/historical/cutoff")["trades_created_ts"]
        )
        old = archive_only(read)
        reading = Progress("markets' trades", len(found))

        def one(ticker: str) -> None:
            """Put one market's trades in the cache.

            Args:
                ticker: The market's ticker.
            """
            closed = datetime.fromisoformat(found[ticker]["close_time"])
            reader = old if closed < cutoff else read
            cached(cache / "trades" / f"{ticker}.json", lambda: trades(ticker, reader))

        for _ in pool.map(one, found):
            reading.step()
    return len(found), len({record["event_ticker"] for record in found.values()})


def main(argv: Sequence[str] | None = None) -> None:
    """Pull into the cache, and print the counts.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    parser.add_argument("--cache", type=Path, default=CACHE, help="the cache's folder")
    markets, events = pull(parser.parse_args(argv).cache)
    print(f"{markets} settled markets in {events} events", flush=True)


if __name__ == "__main__":
    main()
