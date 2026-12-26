"""Print the numbers of a ticker's quarter's news for a research report (#2435).

The ``research-ticker`` skill's ``### The quarter's news`` uses this block. It gives the
ticker's ``gdelt`` mentions and emotions by quarter, and its busiest days. It also gives the
return of each session that the writer names with ``--event``, against a benchmark. It seeds
the series from the Modal Volume when credentials exist, and pulls the prices through
:data:`pullcache.CACHE`.

Usage::

    uv run python scripts/ticker_news.py AAPL --event 2026-10-31 --event 2026-11-20
    uv run python scripts/ticker_news.py AAPL --no-pull --store /path/to/store
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import units
from open_familyoffice.data.macro import emotions, gdelt
from open_familyoffice.data.markets import actions
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS
from open_familyoffice.research import news
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.storage.files import hold_locks
from open_familyoffice.store.pullcache import CACHE, pull_through, shared_store
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.units import Source

BENCHMARK = "SPY"  # the default benchmark of an event's return


def series(ticker: units.Ticker, benchmark: units.Ticker) -> list[tuple[Source, str]]:
    """The series that the block reads, each with its bars' horizon.

    Args:
        ticker: The ticker.
        benchmark: The benchmark.

    Returns:
        The ticker's and ``_all``'s ``gdelt`` series, then the two daily prices.
    """
    return [(Source(gdelt.DATASET, ticker.id), HOURLY), (Source(gdelt.DATASET, gdelt.ALL), HOURLY),
            (ticker.price(DAILY), DAILY), (benchmark.price(DAILY), DAILY)]  # fmt: skip


def returns(store: Store, source: Source, at: datetime) -> dict[date, float]:
    """A series' total return on each UTC day with a bar, as known at ``at``.

    Args:
        store: The store.
        source: The price series.
        at: The time of the read.

    Returns:
        Each day's return.
    """
    found = actions.total_returns(store.records(source, DAILY), at, BACKFILL.get(source.dataset))
    return {t.date(): r for t, r in found}


def block(ticker: units.Ticker, benchmark: units.Ticker, store: Store, prices: Store,
          sessions: Sequence[date], at: datetime) -> str:  # fmt: skip
    """The Markdown block of one ticker's news numbers.

    Args:
        ticker: The ticker.
        benchmark: The benchmark.
        store: The store with the ``gdelt`` series.
        prices: The store with the daily prices.
        sessions: The sessions that took the events.
        at: The time of the read.

    Returns:
        The block (:func:`news.markdown`).
    """
    days = emotions.daily(store.bars(Source(gdelt.DATASET, ticker.id), HOURLY))
    articles = news.articles_by_day(store.bars(Source(gdelt.DATASET, gdelt.ALL), HOURLY))
    moves = news.reactions(returns(prices, ticker.price(DAILY), at),
                           returns(prices, benchmark.price(DAILY), at), sessions)  # fmt: skip
    last = datetime.fromisoformat(days[-1].time).date() if days else None
    return news.markdown(ticker.id, news.windows(days, articles), news.busiest(days), moves,
                         benchmark.id, last)  # fmt: skip


def pull(needed: list[tuple[Source, str]], root: Path, fetchers: Mapping[str, Any],
         now: datetime | None = None) -> tuple[Store, Store]:  # fmt: skip
    """Seed the shared cache from the Volume, and pull the prices.

    Args:
        needed: The series (:func:`series`).
        root: The local cache root.
        fetchers: The fetcher of each dataset.
        now: The time of the pull, or None for the time when the series' locks are held (#4390).

    Returns:
        The shared cache, which holds the ``gdelt`` series, and the store of the prices.
    """
    from open_familyoffice.store import volume_seed

    shared = shared_store(root)
    if volume_seed.from_env() is not None:
        # A refresh reads, merges and replaces a series' file, so no other process may write it.
        with hold_locks(shared.root, [series_key(s, h) for s, h in needed]):
            seeded = volume_seed.seed_apart(shared, needed)
        print(volume_seed.report(seeded), file=sys.stderr)
    prices = Store(root / "news")
    fetchable = {(s, h): h for s, h in needed if s.dataset in fetchers}
    pull_through(prices, shared, fetchers, fetchable, now)
    return shared, prices


def main(argv: Sequence[str] | None = None, now: datetime | None = None) -> int:
    """CLI entry point: print one ticker's news numbers.

    Args:
        argv: Optional command-line arguments, or None for ``sys.argv[1:]``.
        now: The time of the read, or None for the current UTC time.

    Returns:
        Exit code 0 on success.

    Raises:
        SystemExit: The ticker or the benchmark is not registered.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ticker", help="registered ticker id, such as AAPL")
    parser.add_argument("--event", type=date.fromisoformat, action="append", default=[],
                        help="a session that took an event, YYYY-MM-DD; repeat it")  # fmt: skip
    parser.add_argument("--benchmark", default=BENCHMARK, help="benchmark ticker id")
    parser.add_argument("--store", type=Path, default=None,
                        help="local store or cache folder; pullcache.CACHE by default")  # fmt: skip
    parser.add_argument("--no-pull", action="store_true",
                        help="read from --store without fetching")  # fmt: skip
    args = parser.parse_args(argv)
    registry = units.load()
    for name in (args.ticker, args.benchmark):
        if name not in registry.tickers:
            raise SystemExit(f"unknown ticker: {name}")
    ticker, benchmark = registry.tickers[args.ticker], registry.tickers[args.benchmark]
    root = args.store or CACHE
    if args.no_pull:
        store = prices = Store(root)
    else:
        store, prices = pull(series(ticker, benchmark), root, FETCHERS, now)
    at = now if now is not None else datetime.now(UTC)  # after the pull, so its bars are known
    print(block(ticker, benchmark, store, prices, args.event, at), end="")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
