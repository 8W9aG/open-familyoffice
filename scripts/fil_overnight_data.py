"""Pull the bars of the Filecoin overnight study into a staging store (#1542).

The study asks if a coin's move from the NYSE close to 09:00 New York time predicts SPY's
next session. It reads Coinbase hourly bars of FIL-USD and of each coin in its family, SPY's
daily bars, and Yahoo's hourly ``ES=F`` and ``NQ=F``. The first pull runs on this machine,
as the ``add-dataset`` skill says, into a folder whose layout is the Volume's:

    uv run python scripts/fil_overnight_data.py [--root DIR]

The family is every Coinbase ``*-USD`` product, delisted ones too, with a daily candle in
the screen's window, less the stablecoins and the wrapped or staked coins (:data:`EXCLUDED`).
The screen reads one window of daily candles that ends on :data:`LISTED_BY`, so a coin that
first traded later has no candle in it. ``family.json`` in the root records the list.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import coinbase, tick
from open_familyoffice.fetchers import FETCHERS
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store import Store
from open_familyoffice.units import Source

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/fil-overnight"
FAMILY = "family.json"  # the screened family, in the root
LISTED_BY = datetime(2021, 12, 31, tzinfo=UTC)  # a coin of the family traded by this day
SCREEN = timedelta(days=coinbase.PAGE - 1)  # the screen's window: one request of daily candles
QUOTE = "USD"
# Coins whose price is pegged to a currency, to gold, or to another coin, so they carry no
# risk of their own: stablecoins, and wrapped or staked coins. Decided before any result.
EXCLUDED = frozenset({
    "BUSD", "DAI", "EURC", "GUSD", "GYEN", "MUSD", "PAX", "PAXG", "PYUSD", "RAI", "USDC",
    "USDT", "UST", "WBTC", "CBETH", "LSETH", "MSOL", "JITOSOL",
})  # fmt: skip
YAHOO = "yahoo-finance"
SPY = "SPY"
FUTURES = ("ES=F", "NQ=F")  # Yahoo's front-month E-mini S&P 500 and Nasdaq-100


def candidates(products: list[Mapping[str, Any]]) -> list[str]:
    """The USD products that the screen reads, stablecoins and wrapped coins left out.

    Args:
        products: Coinbase's ``/products`` list.

    Returns:
        The product ids, sorted.
    """
    kept = (p for p in products if p["quote_currency"] == QUOTE)
    return sorted(p["id"] for p in kept if p["base_currency"] not in EXCLUDED)


def traded_by(symbol: str, read: coinbase.Get) -> bool:
    """Whether a product has a daily candle with volume in the window that ends on LISTED_BY.

    Args:
        symbol: The product id.
        read: Reads a URL as JSON.

    Returns:
        True when it traded in the window.
    """
    start = (LISTED_BY - SCREEN).strftime(coinbase.STAMP)
    end = LISTED_BY.strftime(coinbase.STAMP)
    url = (f"{coinbase.API}/products/{symbol}/candles?granularity={coinbase.GRANULARITY[DAILY]}"
           f"&start={start}&end={end}")  # fmt: skip
    return any(candle[5] > 0 for candle in read(url))


def screen(read: coinbase.Get = coinbase.get) -> list[str]:
    """The family: each candidate product that traded in the screen's window.

    Args:
        read: Reads a URL as JSON.

    Returns:
        The product ids, sorted.
    """
    found = candidates(read(f"{coinbase.API}/products"))
    progress = Progress("Coinbase products screened", len(found))
    family = []
    for symbol in found:
        progress.step()
        if traded_by(symbol, read):
            family.append(symbol)
    return family


def needed(family: list[str]) -> dict[tick.Series, str]:
    """Each series of the study, at its bars, as ``tick.pull`` takes them.

    Args:
        family: The family's Coinbase product ids.

    Returns:
        Each series and its horizon.
    """
    series = {(Source(coinbase.DATASET, s), HOURLY): HOURLY for s in family}
    series[(Source(YAHOO, SPY), DAILY)] = DAILY
    series |= {(Source(YAHOO, f), HOURLY): HOURLY for f in FUTURES}
    return series


def main(argv: list[str] | None = None, read: coinbase.Get = coinbase.get,
         fetchers: Mapping[str, Callable[..., Any]] | None = None) -> int:  # fmt: skip
    """Screen the family once, then pull every series into the staging store.

    Args:
        argv: The arguments, or None for the command line's.
        read: Reads a Coinbase URL as JSON.
        fetchers: The fetchers, or None for :data:`fetchers.FETCHERS`.

    Returns:
        0 when every pull ended "ok" or was not due, else 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging store")
    args = parser.parse_args(argv)
    path = args.root / FAMILY
    if not path.is_file():
        args.root.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(screen(read)) + "\n", encoding="utf-8")
    family = json.loads(path.read_text(encoding="utf-8"))
    print(f"family: {len(family)} products", file=sys.stderr)
    statuses = tick.pull(Store(args.root), fetchers or FETCHERS, needed(family), datetime.now(UTC))
    for key, status in statuses.items():
        print(json.dumps({"series": key, "status": status}))
    return 0 if all(s in ("ok", "not due") for s in statuses.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
