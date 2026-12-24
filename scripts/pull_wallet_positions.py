"""Pull the whole record of each wallet of Polymarket's daily Bitcoin markets (#3539).

The study ``scripts/wallet_every_category_study.py`` ranks wallets on every market that they
traded. This script chooses the wallets, and pulls each one's positions
(``polymarket-wallet-positions``) into the staging store of ``scripts/pull_series.py``:

    uv run python scripts/pull_wallet_positions.py

The stored trades hold a wallet's id, not its address. So the script first reads the addresses
from the Data API's trades of each daily Bitcoin market. It keeps them in ``wallets.json``,
beside the store. It then pulls two groups of wallets. The first has enough settled markets in
the six series of the earlier paper. The second is one wallet in :data:`ONE_IN` of all. A wallet
whose file is in the store already is not read again. So a run that stops goes on from there.

It asks at most :data:`THREADS` pages at once, far below the API's limit of 200 requests in 10
seconds. Copy ``observations/polymarket-wallets`` from the Volume into the store first.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wallet_copy_study as study  # noqa: E402
import wallet_rank_wide_study as wide_study  # noqa: E402

from open_familyoffice.data.markets import polymarket, polymarket_wallets  # noqa: E402
from open_familyoffice.data.markets.wallets import positions  # noqa: E402
from open_familyoffice.store.store import Bar, Store  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import MIN_MARKETS  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

BITCOIN = "series:btc-up-or-down-daily"  # the series whose traders are pulled
WALLETS = "wallets.json"  # the file of those traders' addresses, in the store's folder
ONE_IN = 10  # the sample takes one wallet in this many
THREADS = 28
TRIES, PAUSE = 5, 5.0  # the tries of one read, and the seconds before each new one


def sampled(address: str, one_in: int = ONE_IN) -> bool:
    """Whether a wallet is in the sample of every trader, whatever its record.

    A wallet's address is itself a hash, so the remainder is random but always the same.

    Args:
        address: The wallet's address.
        one_in: The sample takes one wallet in this many.

    Returns:
        True when it is.
    """
    return int(address, 16) % one_in == 0


def chosen(addresses: Iterable[str], settled: Mapping[float, int],
           min_markets: int = MIN_MARKETS) -> list[str]:  # fmt: skip
    """The wallets to pull: those with enough settled markets, and the sample.

    Args:
        addresses: The addresses of the daily Bitcoin series' traders.
        settled: Each wallet id's settled markets in the six series.
        min_markets: The fewest settled markets.

    Returns:
        The addresses, in order. Those with enough settled markets come first.
    """
    enough, rest = [], []
    for a in sorted(addresses):
        if settled.get(polymarket_wallets.wallet_id(a), 0) >= min_markets:
            enough.append(a)
        elif sampled(a):
            rest.append(a)
    return [*enough, *rest]


def tried(pull: Callable[[], Any], tries: int = TRIES,
          sleep: Callable[[float], None] = time.sleep) -> Any:  # fmt: skip
    """``pull``'s result, tried again after an error of the network.

    Args:
        pull: The pull.
        tries: The most tries.
        sleep: Pauses, for the tests.

    Returns:
        The result. The last try's error is raised.
    """
    for _ in range(tries - 1):
        try:
            return pull()
        except (OSError, ValueError):  # a dropped connection, a 5xx, or a cut-off reply
            sleep(PAUSE)
    return pull()


def addresses_of(markets: Sequence[str], read: polymarket.Get) -> list[str]:
    """The address of each wallet that took a trade in one of the markets.

    Args:
        markets: The markets' condition ids.
        read: Reads a URL as JSON.

    Returns:
        The addresses, in lower case and in order.
    """
    from labinacan.progress import Progress

    found: set[str] = set()
    progress = Progress("Markets read for their wallets", len(markets))
    with ThreadPoolExecutor(THREADS) as pool:
        jobs = [pool.submit(tried, lambda c=c: polymarket.trades(c, None, read))
                for c in markets]  # fmt: skip
        for job in as_completed(jobs):
            found |= {t["proxy_wallet"].lower() for t in job.result() if t.get("proxy_wallet")}
            progress.step()
    return sorted(found)


def pull_all(store: Store, wallets: Sequence[str], read: polymarket.Get) -> int:
    """Pull each wallet that the store doesn't hold yet. Only this thread writes the store.

    Args:
        store: The staging store.
        wallets: The addresses.
        read: Reads a URL as JSON.

    Returns:
        The positions recorded.

    Raises:
        RuntimeError: A wallet failed on every try. The others are in the store.
    """
    from labinacan.progress import Progress

    sources = {w: Source(positions.DATASET, w) for w in wallets}
    todo = [w for w, s in sources.items() if not (store.root / store.file(s)).is_file()]
    progress, total = Progress("Wallets read", len(todo)), 0
    failed: list[str] = []

    def one(wallet: str) -> list[Bar]:
        """One wallet's bars.

        Args:
            wallet: Its address.

        Returns:
            The bars.
        """
        # Each page is tried again by itself. The largest wallets have hundreds of pages, and a
        # wallet that started again after each dropped one would never end.
        return positions.fetch(wallet, "daily", None, lambda url: tried(lambda: read(url)))

    with ThreadPoolExecutor(THREADS) as pool:
        jobs = {pool.submit(one, w): w for w in todo}
        for job in as_completed(jobs):  # each is dropped once it is recorded, to free its bars
            wallet = jobs.pop(job)
            progress.step()
            # An error that left this loop would wait for every other wallet, and record none.
            if error := job.exception():
                failed.append(f"{wallet}: {error!r}")
                continue
            total += store.record(sources[wallet], job.result(), datetime.now(UTC))[0]
    if failed:
        raise RuntimeError(f"{len(failed)} wallets failed, so run again: {failed[:5]}")
    return total


def settled_counts(store: Store) -> dict[float, int]:  # pragma: no cover (local store)
    """Each wallet id's settled markets in the six series, at the family's recorded run.

    Args:
        store: The staging store.

    Returns:
        The counts.
    """
    from open_familyoffice.betting import event_replay as er

    at = datetime.fromisoformat(json.loads((study.ROOT / "backtests" / f"{study.FAMILY}.json")
                                           .read_text())["run"])  # fmt: skip
    sources = [Source(polymarket_wallets.DATASET, s) for s in (BITCOIN, *wide_study.WIDE)]
    return wide_study.counts(wide_study.wm.settled_markets(er.load(store, sources, at)))


def main() -> None:  # pragma: no cover (network and local store)
    """Choose the wallets, and pull each one's positions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=study.STAGING, help="the staging store")
    store = Store(parser.parse_args().root)
    saved = store.root / WALLETS
    if not saved.is_file():
        series = Source(polymarket_wallets.DATASET, BITCOIN)
        markets = sorted({m for bar in store.bars(series) for m in bar.values})
        saved.write_text(json.dumps(addresses_of(markets, polymarket.get)))
    wallets = chosen(json.loads(saved.read_text()), settled_counts(store))
    print(f"{len(wallets)} wallets to hold", flush=True)
    print(f"{pull_all(store, wallets, polymarket.get)} positions recorded")


if __name__ == "__main__":
    main()
