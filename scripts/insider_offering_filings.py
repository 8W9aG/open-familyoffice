"""Read Form 4 filings with the footnotes of each trade, for the study of offerings (#5101).

``sec-insiders`` keeps no footnotes, and they say when a purchase was in an offering. So
:func:`pull` reads the filings again: from the SEC's quarterly zips, and from EDGAR for the
quarters with no zip yet. ``scripts/insider_offering_study.py pull`` runs it.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile
from collections.abc import Collection, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

from labinacan.progress import Progress

from open_familyoffice import units
from open_familyoffice.data.filings import insiders
from open_familyoffice.storage import trade_prices
from open_familyoffice.storage.edgar_pages import Get, Quarter, quarter_of, quarters
from open_familyoffice.storage.insider_trades import Filing, Trade
from open_familyoffice.storage.symbol_windows import window

TABLES = ("SUBMISSION.tsv", "REPORTINGOWNER.tsv", "NONDERIV_TRANS.tsv", "FOOTNOTES.tsv")
WORKERS = 3

Key = tuple[str, str, float, float]  # accession number, trade date, shares and price as filed
Issuers = dict[int, list[Filing]]  # issuer CIK -> its filings


def windows(tickers: Sequence[str]) -> dict[str, list[tuple[int, str, str]]]:
    """Each ticker's issuers in ``sec-insiders``, with the filing dates that it reads of each.

    Args:
        tickers: The tickers.

    Returns:
        The CIK, the first day and the last day of each (:func:`symbol_windows.window`).
    """
    registry = units.load().tickers
    out: dict[str, list[tuple[int, str, str]]] = {}
    for ticker in tickers:
        for series in registry[ticker].sources:
            if series.dataset == trade_prices.INSIDERS:
                cik, first, last = window(series.symbol)
                out.setdefault(ticker, []).append((int(cik), first, last))
    return out


def reduced(data: bytes, ciks: Collection[int]) -> tuple[bytes, dict[str, dict[str, str]]]:
    """A quarter's zip with the rows of a few issuers only, which reads far faster.

    Args:
        data: The quarter's zip.
        ciks: The issuers' CIKs.

    Returns:
        A zip of the same tables, and each filing's footnotes by their ID.
    """
    archive = zipfile.ZipFile(io.BytesIO(data))
    kept: set[str] = set()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as small:
        for name in TABLES:
            lines = archive.read(name).decode("utf-8", errors="replace").splitlines(keepends=True)
            head = lines[0].rstrip("\r\n").split("\t")
            if name == TABLES[0]:
                at = head.index("ISSUERCIK")
                rows = [r for r in lines[1:] if int(r.split("\t")[at] or 0) in ciks]
                kept = {r.split("\t", 1)[0] for r in rows}
            else:
                rows = [r for r in lines[1:] if r.split("\t", 1)[0] in kept]
            small.writestr(name, "".join([lines[0], *rows]))
    notes: dict[str, dict[str, str]] = {}
    for row in _rows(out.getvalue(), TABLES[3]):
        notes.setdefault(row["ACCESSION_NUMBER"], {})[row["FOOTNOTE_ID"]] = row["FOOTNOTE_TXT"]
    return out.getvalue(), notes


def _rows(data: bytes, name: str) -> list[dict[str, str]]:
    """The rows of one table of a zip, by column name.

    Args:
        data: The zip.
        name: The table's file.
    """
    text = zipfile.ZipFile(io.BytesIO(data)).read(name).decode("utf-8", errors="replace")
    return list(csv.DictReader(io.StringIO(text, newline=""), delimiter="\t",
                               quoting=csv.QUOTE_NONE))  # fmt: skip


def zip_notes(small: bytes, notes: Mapping[str, Mapping[str, str]]) -> dict[Key, str]:
    """The footnotes of each trade of a quarter's zip.

    Args:
        small: The zip.
        notes: Each filing's footnotes by their ID.

    Returns:
        The footnotes that the trade's row names in any column, joined.
    """
    out = {}
    for row in _rows(small, TABLES[2]):
        ids = {i.strip() for c, v in row.items() if c.endswith("_FN") for i in (v or "").split(",")}
        found = notes.get(row["ACCESSION_NUMBER"], {})
        key = (row["ACCESSION_NUMBER"], insiders._day(row["TRANS_DATE"]),
               insiders._number(row["TRANS_SHARES"]),
               insiders._number(row["TRANS_PRICEPERSHARE"]))  # fmt: skip
        out[key] = _join(ids, found)
    return out


def _join(ids: Collection[str], found: Mapping[str, str]) -> str:
    """The text of some of a filing's footnotes, in the order of their numbers.

    Args:
        ids: The footnotes' IDs, such as F1.
        found: The filing's footnotes by ID.
    """
    named = sorted((i for i in ids if i in found), key=lambda i: (len(i), i))
    return " | ".join(found[i].strip() for i in named)


def xml_notes(data: bytes, accession: str) -> dict[Key, str]:
    """The footnotes of each trade of one Form 4's XML.

    Args:
        data: The filing.
        accession: Its accession number.

    Returns:
        As :func:`zip_notes`.
    """
    root = ElementTree.fromstring(data)  # noqa: S314 (its size is capped by web.read)
    found = {n.get("id", ""): "".join(n.itertext()) for n in root.findall("./footnotes/footnote")}
    out = {}
    for row in root.findall("./nonDerivativeTable/nonDerivativeTransaction"):
        trade = insiders._xml_trade(row)
        if trade is not None:
            ids = {n.get("id", "") for n in row.iter("footnoteId")}
            out[(accession, trade.day, trade.shares, trade.price)] = _join(ids, found)
    return out


def _quarter(path: Path, ciks: Collection[int]) -> tuple[dict[int, list[Filing]], dict[Key, str]]:
    """One quarter's filings of a few issuers, with their trades' footnotes.

    Args:
        path: The quarter's zip.
        ciks: The issuers' CIKs.
    """
    small, notes = reduced(path.read_bytes(), ciks)
    return insiders.filings(small), zip_notes(small, notes)


def from_zips(zips: Path, ciks: Collection[int]) -> tuple[Issuers, dict[Key, str], Quarter]:
    """The issuers' filings and footnotes in the SEC's quarterly zips.

    Args:
        zips: The folder of the zips.
        ciks: The issuers' CIKs.

    Returns:
        The filings, their trades' footnotes and the last quarter that has a zip.

    Raises:
        FileNotFoundError: A quarter is missing between the first and the last zip.
    """
    names = sorted(p.name for p in zips.glob("*_form345.zip"))
    last = (int(names[-1][:4]), int(names[-1][5])) if names else insiders.FIRST
    wanted = [zips / f"{y}q{q}_form345.zip" for y, q in quarters(insiders.FIRST, last)]
    if missing := [p.name for p in wanted if not p.exists()]:
        raise FileNotFoundError(f"no {', '.join(missing)} in {zips}")
    found: Issuers = {}
    notes: dict[Key, str] = {}
    progress = Progress("quarters read", len(wanted))
    with ProcessPoolExecutor(WORKERS) as pool:
        for rows, texts in pool.map(_quarter, wanted, [ciks] * len(wanted)):
            for cik, filings in rows.items():
                found.setdefault(cik, []).extend(filings)
            notes |= texts
            progress.step()
    return found, notes, last


def from_edgar(ciks: Collection[int], later: Sequence[Quarter],
               get: Get) -> tuple[Issuers, dict[Key, str]]:  # fmt: skip
    """The issuers' filings and footnotes of the quarters with no zip yet.

    Args:
        ciks: The issuers' CIKs.
        later: The quarters, in order, with no gap.
        get: Reads one URL of the SEC's.
    """
    found: Issuers = {}
    notes: dict[Key, str] = {}
    if not later:
        return found, notes
    since = f"{later[0][0]}-{3 * later[0][1] - 2:02d}-01"
    progress = Progress("companies read from EDGAR", len(ciks))
    for cik in sorted(ciks):
        read: dict[str, bytes] = {}

        def keep(url: str, read: dict[str, bytes] = read) -> bytes:
            """Reads one of the SEC's documents and keeps it.

            Args:
                url: Its URL.
                read: Where to keep it.
            """
            read[url] = get(url)
            return read[url]

        found[cik] = insiders.from_filings(cik, later, keep, since)
        # A parsed filing keeps no footnotes, so they come from the XML that was read for it.
        for filing in found[cik]:
            folder = f"/{filing.accession.replace('-', '')}/"
            for data in [d for url, d in read.items() if folder in url]:
                notes |= xml_notes(data, filing.accession)
        progress.step()
    return found, notes


def pull(tickers: Sequence[str], zips: Path, out: Path, get: Get) -> None:
    """Save the companies' filings and footnotes.

    Args:
        tickers: The companies' tickers.
        zips: The folder of the SEC's quarterly zips.
        out: The file to write.
        get: Reads one URL of the SEC's.
    """
    ciks = {cik for issuers in windows(tickers).values() for cik, _, _ in issuers}
    found, notes, last = from_zips(zips, ciks)
    now = datetime.now(UTC).date().isoformat()
    later = [q for q in quarters(insiders.FIRST, quarter_of(now)) if q > last]
    newer, texts = from_edgar(ciks, later, get)
    for cik, filings in newer.items():
        found.setdefault(cik, []).extend(filings)
    rows = [[*key, text] for key, text in (notes | texts).items() if text]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"filings": found, "notes": rows, "until": now}))


def load(path: Path) -> tuple[dict[int, list[Filing]], dict[Key, str]]:
    """The filings and footnotes that :func:`pull` saved.

    Args:
        path: Its file.
    """
    data = json.loads(path.read_text())
    filings = {
        int(cik): [Filing(a, filed, known, form, tuple(owners), large, fields,
                          tuple(Trade(*t) for t in trades), tuple(tuple(r) for r in roles))
                   for a, filed, known, form, owners, large, fields, trades, roles in rows]
        for cik, rows in data["filings"].items()}  # fmt: skip
    return filings, {(a, day, shares, price): text for a, day, shares, price, text in data["notes"]}
