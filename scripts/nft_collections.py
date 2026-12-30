"""Pull the history of NFT sales, measure its wash trades, and register the tickers (#1711).

    uv run python scripts/nft_collections.py pull --store <folder>
    uv run python scripts/nft_collections.py measure --store <folder>
    uv run python scripts/nft_collections.py tickers --store <folder> [--write]
    uv run python scripts/nft_collections.py fates --store <folder>

``pull`` reads each day from 2021-01-01 that the folder doesn't have. That is about 530 GB of
downloads for the whole history, so it takes hours. It goes on from where it stopped. ``measure``
checks every sale of every collection against the wash-trade rules, and writes :data:`OUT`. Its
lines give each year's sales by venue and by reason, and each year's top collections. ``tickers``
registers those collections. ``fates`` reads their bars, and writes to :data:`FATES` how the usual
price of the last days compares with that of each top year.

The rule for the tickers was fixed before any volume was read. It takes the :data:`TOP`
contracts with the most ETH volume in each year since 2021. Only ERC-721 contracts count, and
only the volume that the rules of :mod:`nft.wash` don't flag. So a collection that died later
stays in. A year's list is known only at the end of that year.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import urllib.request
from collections import defaultdict
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import UTC, date, datetime, timedelta
from itertools import groupby
from multiprocessing import get_context
from pathlib import Path
from typing import Any, NamedTuple

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.nft import chain, collections, wash
from open_familyoffice.nft.chain import Sale
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "nft-collections.jsonl"
FATES = OUT.with_name("nft-collection-fates.jsonl")
TICKERS = ROOT / "registry" / "tickers"
TOP = 20  # the collections of each year
RECENT = timedelta(days=90)  # the last days, which show what became of a collection
PARTS = 16  # the parts that the collections are split into, each measured by one process
NODE = "https://ethereum-rpc.publicnode.com"  # a public node, for the contracts' own names
NAME, SYMBOL = "0x06fdde03", "0x95d89b41"  # the calls name() and symbol() of a contract
SHORT = 8  # the characters of an address that an id has: "0x" and six digits
SAFE = re.compile(r"[^A-Za-z0-9]+")
Total = dict[str, tuple[int, float]]  # sales and ETH by reason, with "" for the sales that count
Call = Callable[[str, str], str]  # a contract's reply to a call


class Part(NamedTuple):
    """What one part of the collections adds up to."""

    venues: dict[tuple[int, str], Total]  # by year and venue
    collections: dict[tuple[int, str], Total]  # by year and collection
    recent: dict[str, Total]  # by collection, over the last :data:`RECENT`


def days(until: date) -> list[date]:
    """Every day of the history.

    Args:
        until: The last day.

    Returns:
        The days from :data:`collections.FIRST`.
    """
    return [collections.FIRST + timedelta(n) for n in range((until - collections.FIRST).days + 1)]


def add_day(root: Path, day: date) -> None:
    """Read one day from the public bucket and keep it.

    Args:
        root: The store's root.
        day: The day.
    """
    collections.keep(root, day, chain.read(day))


def pull(root: Path, until: date, workers: int) -> list[date]:
    """Add each day that the store doesn't have.

    Args:
        root: The store's root.
        until: The last day.
        workers: The days to read at once.

    Returns:
        The days that failed. Run the command again for them.
    """
    wanted = [d for d in days(until) if not collections.path(root, d).exists()]
    progress, failed = Progress("days of NFT sales", len(wanted)), []
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        jobs = {pool.submit(add_day, root, d): d for d in wanted}
        for job in as_completed(jobs):
            if error := job.exception():
                print(f"{jobs[job]}: {type(error).__name__}: {error}")
                failed.append(jobs[job])
            progress.step()
    return sorted(failed)


def add(total: Total, why: str, eth: float) -> None:
    """Count one sale.

    Args:
        total: The totals to add to.
        why: The reason that the sale is flagged, or "".
        eth: Its price.
    """
    count, volume = total.get(why, (0, 0.0))
    total[why] = (count + 1, volume + eth)


def tally(sales: Iterable[Sale], until: date) -> Part:
    """Check the sales of some collections and add them up.

    Args:
        sales: The sales, each collection's together and in time order.
        until: The last day.

    Returns:
        The totals.
    """
    part = Part(defaultdict(dict), defaultdict(dict), defaultdict(dict))
    for collection, group in groupby(sales, key=lambda s: s.collection):
        own = list(group)
        for sale, why in zip(own, wash.reasons(own), strict=True):
            day = wash.day_of(sale)
            year = day.year
            add(part.venues[year, sale.venue], why or "", sale.eth)
            add(part.collections[year, collection], why or "", sale.eth)
            if day > until - RECENT:
                add(part.recent[collection], why or "", sale.eth)
    return part


def measure_part(root: Path, until: date, number: int) -> Part:
    """Measure one part of the collections: those whose address ends in some digits.

    Args:
        root: The store's root.
        until: The last day.
        number: The part, from 0 to :data:`PARTS` less 1.

    Returns:
        Its totals.
    """
    digit = f"{number:x}"
    tables = [pq.read_table(collections.path(root, d),
                            filters=pc.ends_with(pc.field("collection"), digit))
              for d in days(until)]  # fmt: skip
    rows = pa.concat_tables(tables).to_pylist()
    rows.sort(key=lambda r: r["collection"])  # stable, so each collection stays in time order
    return tally((Sale(**r) for r in rows), until)


def measure(root: Path, until: date, workers: int) -> Part:
    """Check every sale of every collection.

    Args:
        root: The store's root.
        until: The last day.
        workers: The parts to measure at once.

    Returns:
        The totals.
    """
    whole, progress = Part({}, {}, {}), Progress("parts of the collections", PARTS)
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        jobs = [pool.submit(measure_part, root, until, n) for n in range(PARTS)]
        for job in as_completed(jobs):
            part = job.result()
            whole.collections.update(part.collections)  # a collection is in one part only
            whole.recent.update(part.recent)
            for key, total in part.venues.items():
                merged = whole.venues.setdefault(key, {})
                for why, (count, volume) in total.items():
                    before = merged.get(why, (0, 0.0))
                    merged[why] = (before[0] + count, before[1] + volume)
            progress.step()
    return whole


def top(whole: Part) -> dict[int, list[str]]:
    """Each year's collections with the most volume that the rules don't flag.

    Args:
        whole: The totals.

    Returns:
        The first :data:`TOP` of each year, the largest first.
    """
    years: dict[int, list[tuple[float, str]]] = defaultdict(list)
    for (year, collection), total in whole.collections.items():
        years[year].append((-total.get("", (0, 0.0))[1], collection))
    return {year: [c for _, c in sorted(years[year])[:TOP]] for year in sorted(years)}


def records(whole: Part) -> list[dict[str, Any]]:
    """The lines of :data:`OUT`.

    Args:
        whole: The totals.

    Returns:
        A line for each year and venue, and one for each collection in a year's top. The second
        has the sales of the last :data:`RECENT` too, as ``now``.
    """

    def line(total: Total) -> dict[str, Any]:
        """One line's totals.

        Args:
            total: The totals by reason.

        Returns:
            The sales and the ETH that count, and those of each reason.
        """
        kept = total.get("", (0, 0.0))
        flagged = {w: [n, round(v, 1)] for w, (n, v) in sorted(total.items()) if w}
        return {"sales": kept[0], "eth": round(kept[1], 1), "flagged": flagged}

    out = [{"year": y, "venue": v, **line(whole.venues[y, v])} for y, v in sorted(whole.venues)]
    for year, names in top(whole).items():
        out += [{"year": year, "rank": n, "collection": c, **line(whole.collections[year, c]),
                 "now": line(whole.recent.get(c, {}))}
                for n, c in enumerate(names, 1)]  # fmt: skip
    return out


def usual(bars: Iterable[Bar]) -> float | None:
    """The usual price over some days: the median of the daily median prices.

    Args:
        bars: The days' bars.

    Returns:
        The price in ETH, or None when no day has one.
    """
    prices = [b.values["median_eth"] for b in bars if "median_eth" in b.values]
    return statistics.median(prices) if prices else None


def fates(tops: Iterable[dict[str, Any]], store: Store) -> list[dict[str, Any]]:
    """What became of each year's top collections.

    Args:
        tops: The lines of :data:`OUT` with a rank.
        store: The store, with each collection's bars.

    Returns:
        For each line, the usual price in its year and over the last :data:`RECENT`, and the
        sales that count in those days. The price is None when they have none.
    """
    out = []
    for row in tops:
        bars = store.bars(Source(collections.DATASET, row["collection"]))
        last = bars[-RECENT.days :]
        out.append({"year": row["year"], "collection": row["collection"],
                    "then_eth": usual(b for b in bars if b.time[:4] == str(row["year"])),
                    "now_eth": usual(last),
                    "now_sales": sum(b.values["sales"] for b in last)})  # fmt: skip
    return out


def call(contract: str, method: str) -> str:
    """A contract's reply to a call that returns text, from a public node.

    Args:
        contract: The contract's address.
        method: The call.

    Returns:
        The text, or "" when the contract has no such call.
    """
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                       "params": [{"to": contract, "data": method}, "latest"]})  # fmt: skip
    headers = {"Content-Type": "application/json", "User-Agent": web.AGENT}
    request = urllib.request.Request(NODE, body.encode(), headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return text(json.loads(web.read(response, NODE)).get("result") or "0x")


def text(reply: str) -> str:
    """The text in a contract's reply, as printable ASCII. Anyone can write a contract's name.

    Args:
        reply: The reply, in hexadecimal: where the text starts, its length and its bytes.

    Returns:
        The text, at most 60 characters long.

    Examples:
        >>> text("0x" + f"{32:064x}" + f"{4:064x}" + b"Apes".hex().ljust(64, "0"))
        'Apes'
        >>> text("0x")
        ''
    """
    raw = bytes.fromhex(reply[2:])
    if len(raw) < 64:
        return ""
    body = raw[64 : 64 + int.from_bytes(raw[32:64], "big")].decode("ascii", "ignore")
    return " ".join("".join(c for c in body if c.isprintable()).split())[:60]


def ticker(name: str, collection: str) -> str:
    """The text of one collection's ticker file.

    Args:
        name: The collection's name.
        collection: Its contract's address.

    Returns:
        The YAML.
    """
    return (f"name: {json.dumps(name)}\nmarket: nft\nvenue: Ethereum\nregulated: false\n"
            f"currency: ETH\ntradable: false\nsources:\n  - dataset: {collections.DATASET}\n"
            f'    symbol: "{collection}"\n')  # fmt: skip


def files(chosen: Iterable[str], ask: Call) -> dict[str, str]:
    """The ticker file of each collection, by its id.

    Args:
        chosen: The collections' addresses.
        ask: Asks a contract for its name or symbol.

    Returns:
        The files. An id is ``NFT-`` and the contract's symbol. When two contracts have the same
        symbol, or one has none, the first digits of the address follow. When those are the same
        too, the whole address does. A file system can ignore a name's case, so case doesn't count.
    """
    found = {c: (ask(c, NAME), SAFE.sub("", ask(c, SYMBOL)).upper()) for c in sorted(set(chosen))}
    symbols = [symbol for _, symbol in found.values()]

    def unit(collection: str, digits: int) -> str:
        """A collection's id.

        Args:
            collection: Its address.
            digits: How much of the address to use when the symbol isn't enough.

        Returns:
            The id.
        """
        symbol = found[collection][1]
        if symbol and symbols.count(symbol) == 1:
            return f"NFT-{symbol}"
        return "-".join(p for p in ("NFT", symbol, collection[:digits]) if p)

    short = {c: unit(c, SHORT) for c in found}
    taken = [u.casefold() for u in short.values()]
    units = {c: u if taken.count(u.casefold()) == 1 else unit(c, len(c)) for c, u in short.items()}
    return {units[c]: ticker(name or f"NFT collection {c[:SHORT]}", c)
            for c, (name, _) in found.items()}  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("task", choices=("pull", "measure", "tickers", "fates"))
    parser.add_argument("--store", type=Path, required=True, help="the store's folder")
    parser.add_argument("--until", type=date.fromisoformat, help="the last day; yesterday if none")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--write", action="store_true", help="write the ticker files")
    args = parser.parse_args(argv)
    # The bucket gets a day's files a few hours after its end, so today is never there.
    until = args.until or datetime.now(UTC).date() - timedelta(1)
    if args.task == "pull":
        failed = pull(args.store, until, args.workers)
        print(f"{len(failed)} day(s) failed: {', '.join(map(str, failed))}")
    elif args.task == "measure":
        lines = records(measure(args.store, until, args.workers))
        OUT.write_text("".join(json.dumps(r) + "\n" for r in lines))
        print(f"{len(lines)} lines in {OUT}")
    else:
        lines = [json.loads(line) for line in OUT.read_text().splitlines()]
        tops = [r for r in lines if "collection" in r]
        if args.task == "fates":
            FATES.write_text("".join(json.dumps(r) + "\n" for r in fates(tops, Store(args.store))))
            return
        found = files([r["collection"] for r in tops], call)
        for unit, body in found.items():
            if args.write:
                (TICKERS / f"{unit}.yaml").write_text(body)
        print(f"{len(found)} ticker(s): {', '.join(found)}")


if __name__ == "__main__":
    main()
