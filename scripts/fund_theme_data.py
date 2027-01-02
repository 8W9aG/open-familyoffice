"""Read the SEC's files for the study on thematic fund holdings (#5258).

Usage::

    uv run python scripts/fund_theme_data.py funds --jobs 6
    uv run python scripts/fund_theme_data.py links
    uv run python scripts/fund_theme_data.py texts --shard 0/3

``funds`` keeps the exchange-traded funds' US stock holdings from each Form N-PORT data set.
``links`` joins a CUSIP to a ticker by date, and the ticker to a company's CIK. ``texts``
reads each company's 10-K documents. Each step keeps its result in the work folder and skips
what is there, so a run that stops goes on where it was.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request
import zipfile
from collections.abc import Container, Iterator, Mapping
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
from labinacan.progress import Progress

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fund_theme_cohorts as cohorts  # noqa: E402  (a script beside this one)
import fund_theme_rules as rules  # noqa: E402  (a script beside this one)

from open_familyoffice.data.filings import filings  # noqa: E402
from open_familyoffice.data.filings.spinoffs import Get, paced, retried  # noqa: E402
from open_familyoffice.data.markets import web  # noqa: E402

WORK = Path.home() / ".cache" / "open-familyoffice" / "i5258"
MIN_FIELDS = 6  # the fields of a fails-to-deliver line: day, CUSIP, ticker, fails, name, price
SINCE = datetime(2020, 1, 1, tzinfo=UTC)  # the first 10-Ks read
Row = dict[str, str]


def day(text: str) -> date:
    """A date in the data sets' form, such as 24-JUL-2026.

    Args:
        text: The date.

    Returns:
        The date.
    """
    return datetime.strptime(text, "%d-%b-%Y").replace(tzinfo=UTC).date()


def rows(archive: zipfile.ZipFile, name: str, keys: Container[str] | None = None) -> Iterator[Row]:
    """A tab-separated table's rows. No field holds a tab, a quote rule or a new line.

    Args:
        archive: The open zip file.
        name: The table's file name.
        keys: Keep only the rows whose first field is one of these. None keeps every row.

    Yields:
        Each row by column name.
    """
    with archive.open(name) as lines:
        head = next(lines).decode().rstrip("\r\n").split("\t")
        for line in lines:
            # A table has millions of rows, so most are dropped before they are split.
            if keys is not None and line[: line.find(b"\t")].decode() not in keys:
                continue
            yield dict(
                zip(head, line.decode("utf-8", "replace").rstrip("\r\n").split("\t"), strict=False)
            )


def etf_flags(folder: Path) -> dict[str, str]:
    """The first day on which a Form N-CEN said that a series is an exchange-traded fund.

    Args:
        folder: The N-CEN zip files' folder.

    Returns:
        The filing date in ISO form, by series.
    """
    found: dict[str, str] = {}
    for file in sorted(folder.glob("*.zip")):
        with zipfile.ZipFile(file) as archive:
            filed = {
                r["ACCESSION_NUMBER"]: r["FILING_DATE"] for r in rows(archive, "SUBMISSION.tsv")
            }
            for row in rows(archive, "FUND_REPORTED_INFO.tsv"):
                if row["IS_ETF"] == "Y":
                    when = day(filed[row["ACCESSION_NUMBER"]]).isoformat()
                    found[row["SERIES_ID"]] = min(when, found.get(row["SERIES_ID"], when))
    return found


def reported(archive: zipfile.ZipFile, flags: Mapping[str, str]) -> dict[str, dict[str, Any]]:
    """The reports of exchange-traded funds and of total-market funds.

    Args:
        archive: An open N-PORT data set.
        flags: The N-CEN flags (:func:`etf_flags`).

    Returns:
        Each report's facts, by accession number.
    """
    sent = {r["ACCESSION_NUMBER"]: r for r in rows(archive, "SUBMISSION.tsv")}
    found = {}
    for row in rows(archive, "FUND_REPORTED_INFO.tsv"):
        name, number, series = row["SERIES_NAME"], row["ACCESSION_NUMBER"], row["SERIES_ID"]
        named = bool(rules.ETF_NAME.search(name))
        if series in flags or named or rules.MARKET_FUND.search(name):
            form = sent[number]
            found[number] = {
                "accession": number, "series": series, "name": name,
                "filed": day(form["FILING_DATE"]), "period": day(form["REPORT_DATE"]),
                "form": form["SUB_TYPE"], "last": form["IS_LAST_FILING"] == "Y",
                "assets": float(row["NET_ASSETS"] or 0), "flagged": flags.get(series),
                "named": named,
            }  # fmt: skip
    return found


def funds(file: Path, flags: dict[str, str], out: Path) -> str:
    """Keep one data set's funds and their US stock holdings.

    Args:
        file: The N-PORT zip file.
        flags: The N-CEN flags (:func:`etf_flags`).
        out: The folder for the two tables.

    Returns:
        A line that says what was kept.
    """
    kept = out / f"{file.stem}.holdings.parquet"
    if kept.is_file():
        return f"{file.stem}: kept"
    with zipfile.ZipFile(file) as archive:
        reports = reported(archive, flags)
        stocks = {
            r["HOLDING_ID"]: r
            for r in rows(archive, "FUND_REPORTED_HOLDING.tsv", reports)
            if r["ASSET_CAT"] == "EC" and r["PAYOFF_PROFILE"] == "Long" and r["CURRENCY_VALUE"]
        }
        isins = {
            r["HOLDING_ID"]: r["IDENTIFIER_ISIN"]
            for r in rows(archive, "IDENTIFIERS.tsv", stocks)
            if r["IDENTIFIER_ISIN"]
        }
    held = [{"accession": r["ACCESSION_NUMBER"],
             "cusip": rules.cusip(r["ISSUER_CUSIP"], isins.get(key, "")),
             "issuer": r["ISSUER_NAME"], "value": float(r["CURRENCY_VALUE"])}
            for key, r in stocks.items()]  # fmt: skip
    pq.write_table(pa.Table.from_pylist(list(reports.values())), out / f"{file.stem}.funds.parquet")
    pq.write_table(pa.Table.from_pylist(held), kept)
    return f"{file.stem}: {len(reports)} reports, {len(held)} stock holdings"


def all_funds(jobs: int) -> None:
    """Keep every data set's funds, several at once.

    Args:
        jobs: How many processes to use.
    """
    out = WORK / "funds"
    out.mkdir(exist_ok=True)
    flags = etf_flags(WORK / "ncen")
    (out / "flags.json").write_text(json.dumps(flags))
    files = sorted((WORK / "nport").glob("*.zip"))
    bar = Progress("N-PORT data sets", len(files))
    with ProcessPoolExecutor(jobs, mp_context=get_context("spawn")) as pool:
        for line in pool.map(funds, files, [flags] * len(files), [out] * len(files)):
            bar.step()
            print(line, flush=True)


def links() -> None:
    """Keep the dated joins: CUSIP to ticker, and ticker to company.

    A ticker counts from the day a file shows it. The fails-to-deliver files name a stock on
    each day that a trade in it failed. A filing's XBRL file starts with its ticker.
    """
    pairs: dict[tuple[str, str], list[str]] = {}
    for file in sorted((WORK / "ftd").glob("*.zip")):
        with zipfile.ZipFile(file) as archive, archive.open(archive.namelist()[0]) as lines:
            for line in lines:
                part = line.decode("latin-1").split("|")
                if len(part) < MIN_FIELDS or not part[0].isdigit():
                    continue  # the heading, and the count at the end
                seen = pairs.setdefault((part[1], part[2]), [part[0], part[0]])
                seen[0], seen[1] = min(seen[0], part[0]), max(seen[1], part[0])
    table = [{"cusip": c, "ticker": t, "first": a, "last": b} for (c, t), (a, b) in pairs.items()]
    pq.write_table(pa.Table.from_pylist(table), WORK / "tickers.parquet")
    companies: dict[tuple[int, str, str, str], list[str]] = {}
    for file in sorted((WORK / "fsds").glob("*.zip")):
        with zipfile.ZipFile(file) as archive:
            for row in rows(archive, "sub.txt"):
                stem = re.match(r"[a-z.]+(?=-\d{8})", row["instance"].lower())
                key = (int(row["cik"]), row["name"], row["sic"], stem.group() if stem else "")
                seen = companies.setdefault(key, [row["filed"], row["filed"]])
                seen[0], seen[1] = min(seen[0], row["filed"]), max(seen[1], row["filed"])
    table = [
        {"cik": c, "name": n, "sic": s, "ticker": t.upper(), "first": a, "last": b}
        for (c, n, s, t), (a, b) in companies.items()
    ]
    pq.write_table(pa.Table.from_pylist(table), WORK / "companies.parquet")
    print(f"{len(pairs)} CUSIP and ticker pairs, {len(companies)} company names")


def sec(url: str) -> bytes:  # pragma: no cover (a real download)
    """Read one SEC document, compressed on the wire: a 10-K is about 4 MB plain.

    Args:
        url: The document's URL.

    Returns:
        Its bytes.
    """
    agent = web.contact(os.environ["SEC_USER_AGENT"])
    request = urllib.request.Request(url, headers={"User-Agent": agent, "Accept-Encoding": "gzip"})  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as reply:  # noqa: S310 (a fixed https URL)
        raw: bytes = reply.read()
        return gzip.decompress(raw) if reply.headers.get("Content-Encoding") == "gzip" else raw


def company(cik: int, get: Get, out: Path) -> int:
    """Keep Item 1 of each of a company's 10-Ks since :data:`SINCE`.

    Args:
        cik: The company's CIK.
        get: Reads one SEC URL.
        out: The folder of the companies' files.

    Returns:
        How many 10-Ks it has. A document that EDGAR no longer serves is left out.
    """
    kept = out / f"{cik}.json.gz"
    if kept.is_file():
        return 0
    found = []
    for filing in filings.listed(filings._submissions(cik, get, SINCE + filings.YEAR[1])):
        if filing.form != "10-K" or filing.accepted < SINCE.isoformat():
            continue
        folder = filing.accession.replace("-", "")
        try:
            raw = get(filings.FILING_URL.format(cik=cik, folder=folder, name=filing.document))
        except urllib.error.HTTPError as error:
            if error.code != filings.NOT_FOUND:
                raise
            continue
        words = filings.clean(raw)
        found.append({"accepted": filing.accepted, "accession": filing.accession,
                      "length": len(words), "business": rules.business(words)})  # fmt: skip
    part = kept.with_suffix(".part")
    part.write_bytes(gzip.compress(json.dumps(found).encode()))
    part.rename(kept)
    return len(found)


def texts(shard: int, shards: int, gap: float) -> None:
    """Read the 10-Ks of every company in any cohort, in a random order.

    The order makes the companies read so far a random sample at any time.

    Args:
        shard: This process's number, from 0.
        shards: How many processes share the work.
        gap: The pause before each request, in seconds.
    """
    out = WORK / "texts"
    out.mkdir(exist_ok=True)
    ciks = sorted({c for day in cohorts.COHORTS for c in cohorts.build(WORK, day).ciks})
    random.Random(5258).shuffle(ciks)  # noqa: S311 (an order, not a secret)
    mine = ciks[shard::shards]
    bar = Progress(f"companies, part {shard}", len(mine))
    get = retried(paced(sec, gap))
    for cik in mine:
        company(cik, get, out)
        bar.step()


def main() -> None:
    """Run one step."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("funds", "links", "texts"))
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--shard", default="0/1")
    parser.add_argument("--gap", type=float, default=0.3)
    args = parser.parse_args()
    if args.step == "funds":
        all_funds(args.jobs)
    elif args.step == "links":
        links()
    else:
        number, _, shards = args.shard.partition("/")
        texts(int(number), int(shards), args.gap)


if __name__ == "__main__":
    main()
