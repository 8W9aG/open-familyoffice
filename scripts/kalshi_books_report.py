"""Print each bet of a betting strategy's paper trade beside Kalshi's price for it (#3725).

The store needs the strategy's ledger and the ``kalshi_books`` folder, as
``scripts/store_from_volume.py`` copies them from the Modal Volume. The site shows only means
over the bets (``paper_trading.kalshi_books.numbers``). This prints one JSON line for each bet.

    uv run python scripts/store_from_volume.py .store
    uv run python scripts/kalshi_books_report.py .store [STRATEGY]
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from open_familyoffice.paper_trading import betting, kalshi_books
from open_familyoffice.store.store import Store
from open_familyoffice.units import load

STRATEGY = "football-odds-dispersion-named-books"


def main(argv: Sequence[str] | None = None) -> None:
    """Print the bets, then how many decided matches had an event on Kalshi.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    parser.add_argument("store", type=Path, help="the store's root")
    parser.add_argument("strategy", nargs="?", default=STRATEGY, help="the strategy's id")
    args = parser.parse_args(argv)
    registry, store = load(), Store(args.store)
    divisions = betting.divisions(registry, registry.strategies[args.strategy])
    rows = [row for d in divisions for row in kalshi_books.read_rows(store.root, d)]
    for bet in kalshi_books.compare(store.ledger(betting.KIND, args.strategy), rows):
        print(json.dumps(bet, sort_keys=True))
    joined = sum(row["why"] is None for row in rows)
    print(f"{joined} of {len(rows)} decided matches had an event on Kalshi")


if __name__ == "__main__":
    main()
