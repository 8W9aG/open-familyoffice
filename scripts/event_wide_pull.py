"""Pull what the wide event study needs: 1,000 stocks a year, delisted ones included (#3733).

The S&P 100 has too few earnings misses to settle #3848. So ``scripts/event_wide.py`` repeats that
study on the stocks with the largest traded value of each year. This script stages their data:

1. ``listing``: Alpha Vantage's active and delisted stocks (:func:`common`).
2. ``monthly``: each one's monthly bars, which rank the stocks by traded value (:func:`ranked`).
3. ``daily`` and ``earnings``: the bars since :data:`START` and the consensus of the stocks that
   rank in any year.
4. ``filings``: the acceptance times of their earnings 8-Ks, from EDGAR.

Each file is written once, so a stopped run resumes. The data stay private:

    uv run python scripts/event_wide_pull.py [--root DIR]

It needs ``ALPHA_VANTAGE_API_KEY`` and ``SEC_USER_AGENT``. It makes 60 requests a minute, which
leaves room under the key's 75 for the hourly tick.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

from labinacan.progress import Progress

sys.path.insert(0, str(Path(__file__).resolve().parent))

from event_filings_pull import INDEX, limited  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.filing_times import utc_text  # noqa: E402
from open_familyoffice.data.filings.filings import _submissions  # noqa: E402
from open_familyoffice.data.filings.spinoffs import GAP as SEC_GAP  # noqa: E402
from open_familyoffice.data.filings.spinoffs import Get, retried  # noqa: E402
from open_familyoffice.data.markets import fetchers  # noqa: E402
from open_familyoffice.data.markets.alpha_vantage_earnings import QUARTERS, quarter_bars  # noqa: E402
from open_familyoffice.data.markets.alpha_vantage_prices import price_bars  # noqa: E402
from open_familyoffice.storage.symbol_windows import split  # noqa: E402

ROOT = Path.home() / ".cache/open-familyoffice/volume-staging/events-3733"
URL = "https://www.alphavantage.co/query"
CIKS = "https://www.sec.gov/files/company_tickers.json"  # each listed ticker's CIK
LISTED_ON = "2026-12-22"  # the day of the listings, fixed by the plan
DELISTED_SINCE = "2014-01-01"
START = "2013-01-01"  # the first daily bar: a hedge needs 252 sessions before 2015
YEARS = range(2015, 2027)
TOP = 1000  # the stocks of a year
GAP = 1.0  # seconds between requests to Alpha Vantage
WORKERS = 4  # requests in flight, all under one limit
EARNINGS_ITEM = "2.02"
NASDAQ_SUFFIX = "WRUPZ"  # a fifth letter that marks a warrant, right, unit or preferred share
NOT_COMMON = re.compile(
    r"warrant|\bunits?\b|\brights?\b|preferred|\bnotes?\b|debenture|%|acquisition corp|\bETN\b|"
    r"\bfund\b|depositary shares? (?:each )?represent",
    re.I,
)
SYMBOL = re.compile(r"[A-Z0-9_]+")  # a slash, space or bracket marks a preferred share or a note
CIK = re.compile(r"[0-9]+")  # a valid CIK before it becomes a file name
AGAIN = (3.0, 3.0)  # the pauses before asking again for a series that came back empty
LIMITED = ("Note", "Information")  # the keys of a refusal, which is a JSON reply


def plain(url: str) -> bytes:
    """Read a URL of Alpha Vantage's.

    Args:
        url: The URL.

    Returns:
        Its bytes.
    """
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return bytes(response.read())


def members(registry: units.Registry) -> frozenset[str]:
    """The symbols of every company that was in the S&P 100.

    Args:
        registry: The registry.

    Returns:
        The tickers, and the symbols of their price series with no window.
    """
    inside = {t: u for t, u in registry.tickers.items()
              if any(s.dataset == INDEX for s in u.sources)}  # fmt: skip
    series = {split(u.sources[0].symbol)[0] for u in inside.values()}
    return frozenset({*inside, *series})


def common(rows: Iterable[Mapping[str, str]]) -> list[dict[str, str]]:
    """The common stocks of a listing, one row a symbol.

    Args:
        rows: The rows of ``LISTING_STATUS``. A symbol's active row must come first.

    Returns:
        The rows, by symbol. A stock delisted before :data:`DELISTED_SINCE` is left out.
    """
    out: dict[str, dict[str, str]] = {}
    for row in rows:
        symbol, gone = row["symbol"], row["delistingDate"]
        suffix = row["exchange"] == "NASDAQ" and len(symbol) == 5 and symbol[-1] in NASDAQ_SUFFIX
        if (row["assetType"] == "Stock" and SYMBOL.fullmatch(symbol) and not suffix
                and not NOT_COMMON.search(row["name"])
                and (gone == "null" or gone >= DELISTED_SINCE)):  # fmt: skip
            out.setdefault(symbol, dict(row))
    return [out[s] for s in sorted(out)]


def traded(text: str) -> dict[int, float]:
    """A stock's traded value in each year at whose end it still traded.

    Args:
        text: The CSV of its monthly bars.

    Returns:
        The sum of close times volume over each year with a bar in December, in US dollars.
    """
    total: dict[int, float] = {}
    alive = set()
    for row in csv.DictReader(io.StringIO(text)):
        year, month = int(row["timestamp"][:4]), row["timestamp"][5:7]
        total[year] = total.get(year, 0.0) + float(row["close"]) * float(row["volume"])
        if month == "12":
            alive.add(year)
    return {y: v for y, v in total.items() if y in alive}


def ranked(values: Mapping[str, Mapping[int, float]], top: int = TOP) -> dict[int, list[str]]:
    """The stocks with the largest traded value of the year before, for each year.

    Args:
        values: Each stock's traded value by year (:func:`traded`).
        top: How many stocks a year has.

    Returns:
        The symbols of each year of :data:`YEARS`, the largest first.
    """
    out = {}
    for year in YEARS:
        found = [(-v[year - 1], s) for s, v in values.items() if v.get(year - 1)]
        out[year] = [s for _, s in sorted(found)[:top]]
    return out


def asked(get: Get, key: str, wait: Callable[[float], None], **query: str) -> str:
    """One series of Alpha Vantage's, asked again when it was refused or came back empty.

    A good symbol's reply is empty now and then. On 2026-12-23, 6 of 33 empty monthly series had
    bars a few minutes later. So a series counts as missing only after it is empty each time.

    Args:
        get: Reads one URL, under the limit.
        key: The key.
        wait: Pauses.
        query: The query's fields.

    Returns:
        The reply's text, or "" when there is no such series.

    Raises:
        RuntimeError: Every try was refused. The message leaves out the key.
    """
    url = f"{URL}?{urllib.parse.urlencode(query | {'apikey': key})}"
    empty, refused = list(AGAIN), [60.0, 60.0, 120.0]
    while True:
        text = get(url).decode("utf-8", "replace")
        reply = json.loads(text) if text.lstrip().startswith("{") else None
        if reply is None and len(text.splitlines()) > 1:
            return text
        if reply and reply.get(QUARTERS):
            return text
        if reply and any(k in reply for k in LIMITED):
            if not refused:
                note = " ".join(str(v) for v in reply.values()).replace(key, "<key>")[:200]
                raise RuntimeError(f"refused: {note}")
            wait(refused.pop(0))
        elif empty:
            wait(empty.pop(0))
        else:
            return ""


def each(name: str, items: Sequence[str], folder: Path, make: Callable[[str], str]) -> None:
    """Write one file an item, and skip the items that have one.

    Args:
        name: What the items are, for the progress line.
        items: The items, which name the files.
        folder: Where the files go.
        make: Gives an item's text.
    """
    folder.mkdir(parents=True, exist_ok=True)
    left = [i for i in items if not (folder / f"{i}.txt").is_file()]
    progress = Progress(name, len(left))

    def one(item: str) -> None:
        """Write one item's file, whole or not at all.

        Args:
            item: The item.
        """
        part = folder / f"{item}.part"
        part.write_text(make(item), encoding="utf-8")
        part.rename(folder / f"{item}.txt")

    with ThreadPoolExecutor(WORKERS) as pool:
        for _ in pool.map(one, left):
            progress.step()


def daily(text: str) -> str:
    """A stock's daily bars since :data:`START`, in Yahoo's fields.

    Args:
        text: The CSV of its whole daily history, or "".

    Returns:
        One JSON object: each day's values, by date.
    """
    names = {"open": "1. open", "high": "2. high", "low": "3. low", "close": "4. close",
             "adjusted_close": "5. adjusted close", "volume": "6. volume",
             "dividend_amount": "7. dividend amount",
             "split_coefficient": "8. split coefficient"}  # fmt: skip
    rows = {r["timestamp"]: {names[k]: v for k, v in r.items() if k in names}
            for r in csv.DictReader(io.StringIO(text)) if r["timestamp"] >= START}  # fmt: skip
    return json.dumps({b.time[:10]: b.values for b in price_bars(rows)})


def earnings(text: str) -> str:
    """A company's reported quarters, as the store's lines.

    Args:
        text: The reply of ``EARNINGS``, or "".

    Returns:
        A JSON list of lines, empty when the company has no quarter.
    """
    rows = json.loads(text)[QUARTERS] if text else []
    return json.dumps([{"time": b.time, "values": b.values} for b in quarter_bars(rows)])


def releases(cik: int, get: Get) -> str:
    """The acceptance times of a company's earnings 8-Ks.

    Args:
        cik: The company's CIK.
        get: Reads one URL of the SEC's.

    Returns:
        A JSON list of times, ISO 8601 in UTC, in order.
    """
    found = set()
    for page in _submissions(cik, get, datetime(int(START[:4]), 1, 1, tzinfo=UTC)):
        for form, items, when in zip(page["form"], page["items"], page["acceptanceDateTime"],
                                     strict=True):  # fmt: skip
            if form == "8-K" and EARNINGS_ITEM in items.split(","):
                found.add(utc_text(when))
    return json.dumps(sorted(found))


def pull(root: Path, ask: Callable[..., str], sec: Get, leave: frozenset[str]) -> None:
    """Stage every part, in order.

    Args:
        root: The staging folder.
        ask: Gives Alpha Vantage's reply to a query (:func:`asked`, with its reader and key).
        sec: Reads one URL of the SEC's.
        leave: The symbols that were in the S&P 100. They rank, and nothing more is read.
    """
    root.mkdir(parents=True, exist_ok=True)
    listing = root / "listing.json"
    if not listing.is_file():
        rows = [row for state in ("active", "delisted") for row in csv.DictReader(io.StringIO(
            ask(function="LISTING_STATUS", date=LISTED_ON, state=state)))]  # fmt: skip
        listing.write_text(json.dumps(common(rows)), encoding="utf-8")
    symbols = [row["symbol"] for row in json.loads(listing.read_text(encoding="utf-8"))]
    each("monthly series", symbols, root / "monthly", lambda s: ask(
        function="TIME_SERIES_MONTHLY_ADJUSTED", symbol=s, datatype="csv"))  # fmt: skip
    years = ranked({s: traded((root / "monthly" / f"{s}.txt").read_text(encoding="utf-8"))
                    for s in symbols})  # fmt: skip
    (root / "universe.json").write_text(json.dumps(years), encoding="utf-8")
    chosen = sorted({s for names in years.values() for s in names} - leave)
    each("consensus series", chosen, root / "earnings", lambda s: earnings(
        ask(function="EARNINGS", symbol=s)))  # fmt: skip
    whole = {"function": "TIME_SERIES_DAILY_ADJUSTED", "outputsize": "full", "datatype": "csv"}
    each("daily series", chosen, root / "daily", lambda s: daily(ask(symbol=s, **whole)))
    listed = {
        r["ticker"]: cik
        for r in json.loads(sec(CIKS)).values()
        if CIK.fullmatch(cik := str(r["cik_str"]))
    }
    (root / "ciks.json").write_text(json.dumps({s: listed[s] for s in chosen if s in listed}),
                                    encoding="utf-8")  # fmt: skip
    with_consensus = [s for s in chosen if s in listed
                      and (root / "earnings" / f"{s}.txt").stat().st_size > len("[]")]  # fmt: skip
    each("companies' filings", sorted({listed[s] for s in with_consensus}), root / "filings",
         lambda c: releases(int(c), sec))  # fmt: skip


def main(args: Sequence[str] | None = None) -> None:
    """Stage the wide study's data.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args(args).root
    get = limited(retried(plain), GAP)
    ask = partial(asked, get, os.environ["ALPHA_VANTAGE_API_KEY"], time.sleep)
    pull(root, ask, limited(retried(fetchers._sec), SEC_GAP), members(units.load()))


if __name__ == "__main__":  # pragma: no cover
    main()
