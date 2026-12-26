"""Compute and print a ticker's quantitative numbers block for a research report (#1706).

Pulls the ticker's daily series, DTB3 bills, regime factors (VIXCLS, T10Y2Y) and
benchmarks (SPY, AGG, GLD, BTC-USD) through :data:`pullcache.CACHE`. Seeds from the Modal
Volume when credentials exist.

Usage::

    uv run python scripts/ticker_profile.py SPY
    uv run python scripts/ticker_profile.py CPIAUCSL --no-pull --store /path/to/store
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import units
from open_familyoffice.costs import cash
from open_familyoffice.data.markets.fetchers import FETCHERS
from open_familyoffice.evaluation import conditions
from open_familyoffice.research import profile, profile_format
from open_familyoffice.schedule import DAILY
from open_familyoffice.storage.files import hold_locks
from open_familyoffice.store.pullcache import CACHE, clear, pull_through, shared_store
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.tick import Series


def plan_for(registry: units.Registry, ticker: units.Ticker) -> dict[Series, str]:
    """Series needed to build the quantitative profile for ``ticker``.

    Args:
        registry: Loaded registry.
        ticker: Target ticker.

    Returns:
        Mapping ``(source, DAILY) -> DAILY`` for the ticker, bills, condition factors and
        registered benchmarks.
    """
    sources = [ticker.price(DAILY), cash.RISK_FREE, *conditions.FACTORS]
    for name in profile.BENCHMARKS:
        unit = registry.tickers.get(name)
        if unit is not None:
            sources.append(unit.price(DAILY))
    return {(src, DAILY): DAILY for src in dict.fromkeys(sources)}


def pull_profile(
    registry: units.Registry,
    ticker: units.Ticker,
    root: Path,
    fetchers: Mapping[str, Any],
    now: datetime | None = None,
) -> Store:
    """Seed the shared cache and pull all fetchable profile series into a local store.

    Args:
        registry: Loaded registry.
        ticker: Target ticker.
        root: Local cache root containing ``shared`` and ``profiles``.
        fetchers: Registered fetchers keyed by dataset id.
        now: Pull timestamp, or None for the time when the series' locks are held (#4390).

    Returns:
        The local :class:`Store` populated for profiling.
    """
    from open_familyoffice.store import volume_seed

    needed = {k: v for k, v in plan_for(registry, ticker).items() if k[0].dataset in fetchers}
    shared = shared_store(root)
    if volume_seed.from_env() is not None:
        # A refresh reads, merges and replaces a series' file, so no other process may write it.
        with hold_locks(shared.root, [series_key(s, h) for s, h in needed]):
            seeded = volume_seed.seed_apart(shared, needed)
        print(volume_seed.report(seeded), file=sys.stderr)
    dest = Store(root / "profiles")
    pull_through(dest, shared, fetchers, needed, now)
    return dest


def run(
    ticker_id: str,
    *,
    registry: units.Registry | None = None,
    store: Store | None = None,
    root: Path = CACHE,
    fresh: bool = False,
    no_pull: bool = False,
    now: datetime | None = None,
    fetchers: Mapping[str, Any] = FETCHERS,
) -> str:
    """Compute the Markdown numbers block for ``ticker_id``.

    Args:
        ticker_id: Registered ticker id.
        registry: Optional preloaded registry.
        store: Optional pre-populated store (implies reading directly without pulling).
        root: Local cache root when pulling.
        fresh: Empty the shared cache before pulling.
        no_pull: Read from ``root / "profiles"`` (or ``store``) without pulling.
        now: Reference timestamp, or None for current UTC time.
        fetchers: Registered fetchers keyed by dataset id.

    Returns:
        The formatted Markdown profile block.

    Raises:
        SystemExit: Ticker is unknown or has no usable bars in the store.
    """
    reg = registry if registry is not None else units.load()
    if ticker_id not in reg.tickers:
        raise SystemExit(f"unknown ticker: {ticker_id}")
    ticker = reg.tickers[ticker_id]
    if store is not None:
        target = store
    elif no_pull:
        target = Store(root)
    else:
        if fresh:
            clear(root)
        target = pull_profile(reg, ticker, root, fetchers, now)
    at = now if now is not None else datetime.now(UTC)  # after the pull, so its bars are known
    ctx = profile.context(reg, target, at)
    computed = profile.compute(ticker, ctx)
    if computed is None:
        raise SystemExit(f"{ticker_id}: no usable bars in {target.root}")
    return profile_format.markdown(computed)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point: print one ticker's quantitative numbers block.

    Args:
        argv: Optional command-line arguments, or None for ``sys.argv[1:]``.

    Returns:
        Exit code 0 on success.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ticker", help="registered ticker id, such as SPY or CPIAUCSL")
    parser.add_argument("--store", type=Path, default=None,
                        help="local store or cache folder; pullcache.CACHE by default")  # fmt: skip
    parser.add_argument("--fresh", action="store_true", help="empty the shared cache first")
    parser.add_argument("--no-pull", action="store_true",
                        help="read from --store without fetching from providers")  # fmt: skip
    args = parser.parse_args(argv)
    print(run(args.ticker, root=args.store or CACHE, fresh=args.fresh, no_pull=args.no_pull),
          end="")  # fmt: skip
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
