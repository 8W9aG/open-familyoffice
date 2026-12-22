"""Pull Kalshi's quotes on the football matches in a store, division by division (#3719).

The store needs football-data's match rows first (``open-familyoffice football-data``). For each
division, the script lists Kalshi's markets and joins each settled event to its match. It reads
the hourly candles of the three contracts up to kick-off, and saves the two quotes of each
(``kalshi_matches.row_of``). It prints why it refused each other event, with the counts.

    uv run python scripts/kalshi_matches_pull.py [--root DIR] [DIVISION ...]

A settled market's candles never change, so ``--cache`` keeps each answer, and a later pull reads
only new matches. The first pull runs on this machine (the ``add-dataset`` skill). It makes about
13,000 requests.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from labinacan.progress import Progress

from open_familyoffice.data import kalshi_matches
from open_familyoffice.data.markets import football, kalshi

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/kalshi-matches"
WORKERS = 4  # requests at a time: Kalshi answers 429 to more


def cached(cache: Path, record: dict[str, Any], end: datetime,
           read: kalshi.Get) -> list[dict[str, Any]]:  # fmt: skip
    """A settled market's candles up to ``end``, from the cache when it has them.

    Args:
        cache: The folder of the answers, one file for each market.
        record: The market's record.
        end: The end of the last candle.
        read: Reads a URL as JSON.

    Returns:
        The candles.
    """
    path = cache / f"{quote(record['ticker'], safe='')}.json"  # one file, whatever the ticker
    if not path.is_file():
        found = kalshi_matches.candles(record, end, read)
        part = path.with_suffix(".part")  # a stopped pull leaves no half file
        part.write_text(json.dumps(found), encoding="utf-8")
        part.replace(path)
    return list(json.loads(path.read_text(encoding="utf-8")))


def pull(root: Path, division: str, cache: Path, now: datetime,
         read: kalshi.Get = kalshi.get) -> tuple[int, dict[str, str]]:  # fmt: skip
    """Pull one division's quotes into a store.

    Args:
        root: The store's root, with ``matches/<division>.jsonl``.
        division: The division's code, a key of ``kalshi_matches.SERIES``.
        cache: The folder of the candles.
        now: The moment of the reading.
        read: Reads a URL as JSON.

    Returns:
        How many matches were saved, and why each other event was refused.
    """
    football.require(root, [division])
    cache.mkdir(parents=True, exist_ok=True)
    records = kalshi.series_markets(kalshi_matches.SERIES[division], read)
    events, refused = kalshi_matches.join(records.values(), football.read(root, division, now))
    progress = Progress(f"{division} matches", len(events))

    def one(event: kalshi_matches.Event) -> dict[str, Any]:
        """The quotes row of one event.

        Args:
            event: The joined event.

        Returns:
            The row.
        """
        end = datetime.fromisoformat(event.row["kickoff"])
        found = {o: cached(cache, dict(m), end, read) for o, m in event.markets.items()}
        return kalshi_matches.row_of(event, found)

    # pool.map keeps the events' order, so the file's order is the same in each pull.
    rows = []
    with ThreadPoolExecutor(WORKERS) as pool:
        for row in pool.map(one, events):
            rows.append(row)
            progress.step()
    return kalshi_matches.save(root, division, rows), refused


def main(argv: Sequence[str] | None = None) -> None:
    """Pull each division, and print what was saved and refused.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    parser.add_argument("divisions", nargs="*", help="division codes, or none for all")
    parser.add_argument("--root", type=Path, default=STAGING, help="the store's root")
    parser.add_argument(
        "--cache", type=Path, help="the candles' folder: <root>-candles if not given"
    )
    args = parser.parse_args(argv)
    cache = args.cache or args.root.with_name(f"{args.root.name}-candles")
    for division in args.divisions or kalshi_matches.SERIES:
        saved, refused = pull(args.root, division, cache, datetime.now(UTC))
        print(f"{division}: {saved} matches, refused {dict(Counter(refused.values()))}", flush=True)
        for event, why in refused.items():
            print(f"  {event}: {why}", flush=True)


if __name__ == "__main__":
    main()
