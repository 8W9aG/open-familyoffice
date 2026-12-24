"""Pull each registered prediction-market series into a store, and report on each (#1495).

A series' first pull reads every market's trades, so it runs on this machine, not with
``modal run`` (the ``add-dataset`` skill). It pulls into a staging folder whose layout is the
Volume's, and ``modal volume put`` uploads it. The tick then reads only open and new markets.

    uv run python scripts/pull_series.py [--root DIR] [TICKER ...]

Each series' report gives its markets, the markets with a trade, its trades, the first and
last trade, and the longest gap between two trades.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import tick
from open_familyoffice.data.markets.fetchers import FETCHERS
from open_familyoffice.data.markets.kalshi import PRICE
from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import Store
from open_familyoffice.units import PREDICTION, Registry, Source, load

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/prediction-markets"


def series(registry: Registry, only: list[str]) -> dict[tick.Series, str]:
    """Each prediction-market series to pull, at daily bars, as the tick pulls it.

    Args:
        registry: The registry.
        only: The ticker ids to pull, or none for every prediction-market ticker.

    Returns:
        Each series and its horizon, as ``tick.pull`` takes them.
    """
    return {(source, DAILY): DAILY for t in registry.tickers.values()
            if t.market == PREDICTION and (not only or t.id in only)
            for source in t.sources}  # fmt: skip


def report(store: Store, source: Source) -> dict[str, Any]:
    """What a series' pull left in the store: its markets, its trades and their gaps.

    Args:
        store: The store.
        source: The series.

    Returns:
        The counts, the first and last trade's times, and the longest gap between two trades
        in days, with the time it starts. Times are None when there is no trade.
    """
    markets = sorted({m for bar in store.bars(source) for m in bar.values})
    traded: dict[str, list[str]] = {}
    for m in markets:
        times = [b.time for b in store.bars(Source(source.dataset, m)) if PRICE in b.values]
        if times:
            traded[m] = times
    times = sorted(datetime.fromisoformat(t) for found in traded.values() for t in found)
    gaps = [(b - a, a) for a, b in zip(times, times[1:], strict=False)]
    gap, start = max(gaps, default=(None, None))
    return {"markets": len(markets), "traded": len(traded), "trades": len(times),
            "first": times[0].isoformat() if times else None,
            "last": times[-1].isoformat() if times else None,
            "longest gap days": round(gap.total_seconds() / 86400, 1) if gap else None,
            "gap from": start.isoformat() if start else None}  # fmt: skip


def main(argv: list[str] | None = None, registry: Registry | None = None,
         fetchers: dict[str, Any] | None = None) -> int:  # fmt: skip
    """Pull the series into the staging store, then print one JSON line for each.

    Args:
        argv: The arguments, or None for the command line's.
        registry: The registry, or None for ``registry/``.
        fetchers: The fetchers, or None for :data:`fetchers.FETCHERS`.

    Returns:
        0 when every pull ended "ok" or was not due, else 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging store")
    parser.add_argument("tickers", nargs="*", help="ticker ids; by default every one")
    args = parser.parse_args(argv)
    needed = series(registry or load(), args.tickers)
    store = Store(args.root)
    statuses = tick.pull(store, fetchers or FETCHERS, needed, datetime.now(UTC))
    for source, _ in needed:
        key = f"{source.dataset}/{source.symbol}"
        print(json.dumps({"series": key, "status": statuses[key]} | report(store, source)))
    return 0 if all(s in ("ok", "not due") for s in statuses.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
