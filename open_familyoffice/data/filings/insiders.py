"""Insider trades from SEC EDGAR's quarterly Form 3, 4 and 5 data sets (#566).

A company's officers and directors report each trade on Form 4, within two business
days. So do the holders of more than 10% of its shares. The SEC puts every Form 3, 4 and 5
of a quarter in one zip of tables, from 2006. This module reads the Form 4s and their
amendments (4/A) only.

A bar is one issuer's Form 4 filings of one day, at 00:00 UTC on the filing date. The files
give the filing date but not the time, so each bar is known from 00:00 UTC on the next day.
Its fields are sums over the day's filings. A trade that an earlier filing reported, and the
cash-out of a takeover, are not counted (:mod:`storage.insider_trades`, #3904):

- :data:`BUYS` and :data:`SELLS`: the shares bought (code P, acquired) and sold (code S,
  disposed) in the non-derivative table. Both codes include private trades (#5074).
  Grants, option exercises, gifts,
  equity swaps and rows whose code and acquired/disposed flag disagree are not counted (#4765).
- :data:`BUY_VALUE` and :data:`SELL_VALUE`: those shares times their prices, where a price is
  given. A price in the wrong unit is corrected (:mod:`storage.trade_prices`, #4145).
- :data:`FILINGS` and :data:`AMENDMENTS`: the filings, and the 4/As among them.
- :data:`OFFICER`, :data:`DIRECTOR` and :data:`TEN_PERCENT`: the filings by an owner with
  that role.
- :data:`PLANNED`: the filings that say the trades were under a Rule 10b5-1 plan. Filings
  give this from 2023 only.

A strategy rule reads these fields with ``insider`` (#908) to measure net
purchases over a window, following Lakonishok and Lee (2001, #910). Cohen, Malloy and
Pomorski (2012, #911) separate routine from opportunistic trades using each insider's
history, which these daily company sums do not keep.
"""

from __future__ import annotations

import csv
import functools
import io
import math
import urllib.error
import zipfile
from collections.abc import Collection, Iterator, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import NamedTuple
from xml.etree import ElementTree

from labinacan.progress import Progress

from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.markets import web
from open_familyoffice.storage import trade_prices
from open_familyoffice.storage.edgar_pages import (
    Get,
    Quarter,
    accepted_at,
    closings,
    next_day,
    pages,
    quarter_of,
    quarters,
)
from open_familyoffice.storage.insider_trades import (
    AMENDMENT,
    Filing,
    Trade,
    counted,
    earliest,
    pack,
    unpack,
)
from open_familyoffice.store.store import KNOWN, Bar

URL = ("https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/"
       "{year}q{quarter}_form345.zip")  # fmt: skip
MAX_TABLE = 256 * 1024 * 1024  # the largest uncompressed table read from a quarter's zip
FIRST = (2006, 1)  # the first quarter of the data sets
OVERLAP = timedelta(days=7)  # how far before the last bar a later pull starts
FORMS = ("4", AMENDMENT)
BUYS, SELLS = "buys", "sells"
BUY_VALUE, SELL_VALUE = "buy_value", "sell_value"
FILINGS, AMENDMENTS = "filings", "amendments"
OFFICER, DIRECTOR, TEN_PERCENT = "officer", "director", "ten_percent"
PLANNED = "planned"
FIELDS = (BUYS, SELLS, BUY_VALUE, SELL_VALUE, FILINGS, AMENDMENTS, OFFICER, DIRECTOR,
          TEN_PERCENT, PLANNED)  # fmt: skip
ROLES = {"Officer": OFFICER, "Director": DIRECTOR, "TenPercentOwner": TEN_PERCENT}
OTHER = "Other"  # SEC quarterly TSVs glue "Other" onto the last role without a comma (#4765)
TRUTHY = ("1", "true")  # SEC boolean values in TSV cells and Form 4 XML
OWNER_PATH = "./reportingOwnerId/rptOwnerCik"  # within an owner's element, as RELATION
RELATION = "./reportingOwnerRelationship"
XML_ROLES = {"isOfficer": OFFICER, "isDirector": DIRECTOR, "isTenPercentOwner": TEN_PERCENT}
TRADES = {"P": (BUYS, BUY_VALUE), "S": (SELLS, SELL_VALUE)}
DIRECTIONS = {"P": "A", "S": "D"}  # a purchase must be acquired (A), a sale disposed (D) (#4765)
INDIRECT = "I"  # the mark of shares held through another, such as a fund or a trust

Issuers = dict[int, bytes]  # issuer CIK -> its filings, packed (:func:`pack`)

# Each quarter read in this process: None marks a 404 (not published yet, #907).
_read: dict[Quarter, Issuers | None] = {}


def clear() -> None:
    """Drop cached quarterly zips and 404 markers so the next tick fetches afresh (#908)."""
    _read.clear()


def _rows(archive: zipfile.ZipFile, name: str) -> Iterator[dict[str, str]]:
    """The rows of one table of a quarter's zip.

    Args:
        archive: The quarter's zip.
        name: The table's file, such as ``SUBMISSION.tsv``.

    Yields:
        Each row, by column name.
    """
    body = web.unzip(archive, name, name, MAX_TABLE)
    # pragma: no mutate, equivalent: the case of "utf-8", or the default on a UTF-8 system
    buf = io.BytesIO(body)
    text = io.TextIOWrapper(buf, encoding="utf-8", errors="replace")  # pragma: no mutate
    yield from csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)


def _number(text: str) -> float:
    """A number of the tables, or 0 when the cell is empty or not a finite number.

    Args:
        text: The cell.

    Returns:
        The number.
    """
    try:
        value = float(text)
    except ValueError:
        return 0.0
    return value if math.isfinite(value) else 0.0


def _day(text: str) -> str:
    """A date of the tables, such as "20-NOV-2013", as YYYY-MM-DD, or "".

    Args:
        text: The cell.
    """
    try:
        return datetime.strptime(text, "%d-%b-%Y").date().isoformat()
    except ValueError:
        return ""


def _after(text: str) -> float | None:
    """The shares owned after a trade, or None when the cell is empty.

    Args:
        text: The cell.
    """
    return _number(text) if text.strip() else None


def filings(data: bytes) -> dict[int, list[Filing]]:
    """Each issuer's Form 4 filings of a quarter.

    Args:
        data: The quarter's zip.

    Returns:
        The filings, by the issuer's CIK.
    """
    archive = zipfile.ZipFile(io.BytesIO(data))
    heads: dict[str, tuple[int, str, str]] = {}  # accession number -> issuer, date and form
    fields: dict[str, dict[str, float]] = {}  # accession number -> its counts
    for row in _rows(archive, "SUBMISSION.tsv"):
        if row["DOCUMENT_TYPE"] in FORMS:
            accession, form = row["ACCESSION_NUMBER"], row["DOCUMENT_TYPE"]
            filed = datetime.strptime(row["FILING_DATE"], "%d-%b-%Y").date().isoformat()
            heads[accession] = (int(row["ISSUERCIK"]), filed, form)
            # Quarters before 2023 have no 10b5-1 column: no plan is stated there.
            plan = row.get("AFF10B5ONE", "")  # pragma: no mutate, equivalent: not "1" or "true"
            fields[accession] = _counts(form, plan.lower() in TRUTHY)
    owners: dict[str, list[tuple[int, tuple[str, ...]]]] = {}  # each owner's CIK and roles
    for row in _rows(archive, "REPORTINGOWNER.tsv"):
        if (accession := row["ACCESSION_NUMBER"]) not in heads:
            continue
        roles = tuple(ROLES[n] for r in row["RPTOWNER_RELATIONSHIP"].split(",")
                      if (n := r.removesuffix(OTHER)) in ROLES)  # fmt: skip
        if row["RPTOWNERCIK"].strip().isdecimal():
            owners.setdefault(accession, []).append((int(row["RPTOWNERCIK"]), roles))
        fields[accession] |= dict.fromkeys(roles, 1.0)  # once in a filing, for any owner
    trades: dict[str, list[Trade]] = {}
    for row in _rows(archive, "NONDERIV_TRANS.tsv"):
        code = row["TRANS_CODE"]
        if (row["ACCESSION_NUMBER"] in heads and code in DIRECTIONS
                and row["TRANS_ACQUIRED_DISP_CD"] == DIRECTIONS[code]
                and row["EQUITY_SWAP_INVOLVED"].lower() not in TRUTHY):  # fmt: skip
            trades.setdefault(row["ACCESSION_NUMBER"], []).append(Trade(
                code, _day(row["TRANS_DATE"]), _number(row["TRANS_SHARES"]),
                _number(row["TRANS_PRICEPERSHARE"]), _after(row["SHRS_OWND_FOLWNG_TRANS"]),
                row["DIRECT_INDIRECT_OWNERSHIP"] != INDIRECT,
                row["SECURITY_TITLE"] or ""))  # fmt: skip
    out: dict[int, list[Filing]] = {}
    for accession, (issuer, filed, form) in heads.items():
        named = owners.get(accession, ())
        out.setdefault(issuer, []).append(Filing(
            accession, filed, next_day(filed), form, tuple(cik for cik, _ in named),
            fields[accession][TEN_PERCENT] > 0, fields[accession],
            tuple(trades.get(accession, ())), tuple(roles for _, roles in named)))  # fmt: skip
    return out


def _counts(form: str, planned: bool) -> dict[str, float]:
    """The fields of one filing before its owners and trades are read.

    Args:
        form: 4 or 4/A.
        planned: Whether it says that the trades were under a Rule 10b5-1 plan.

    Returns:
        Each of :data:`FIELDS`.
    """
    return dict.fromkeys(FIELDS, 0.0) | {
        FILINGS: 1.0, AMENDMENTS: float(form == AMENDMENT), PLANNED: float(planned)}  # fmt: skip


def summed(fields: dict[str, float], trades: Sequence[Trade]) -> dict[str, float]:
    """A filing's fields with its trades added.

    Args:
        fields: The filing's counts.
        trades: The trades to add.

    Returns:
        New fields.
    """
    out = dict(fields)
    for trade in trades:
        count, worth = TRADES[trade.code]
        out[count] += trade.shares
        out[worth] += trade.shares * trade.price
    return out


def bars(found: Sequence[Filing], older: Sequence[Filing] = (),
         closings: Collection[str] = ()) -> list[Bar]:  # fmt: skip
    """One issuer's bars: a bar for each day with a filing, with each trade counted once.

    Args:
        found: The filings to give bars for.
        older: Earlier filings, which only show what is a repeat.
        closings: The days that takeovers of the issuer closed.

    Returns:
        The bars, in time order. :data:`KNOWN` is when the day's last filing became public.
    """
    wanted = {f.accession: f for f in found}
    past = [f for f in older if f.accession not in wanted]
    kept = {f.accession: trades for f, trades in counted([*past, *wanted.values()], closings)}
    days: dict[str, dict[str, float]] = {}
    known: dict[str, float] = {}
    # In the order of the SEC's file, so that a sum's last digit stays as it was stored.
    for filing in wanted.values():
        day = days.setdefault(filing.filed, dict.fromkeys(FIELDS, 0.0))
        for name, amount in summed(filing.fields, kept[filing.accession]).items():
            day[name] += amount
        known[filing.filed] = max(known.get(filing.filed, filing.known), filing.known)
    return [Bar(datetime.fromisoformat(d).replace(tzinfo=UTC).isoformat(), f | {KNOWN: known[d]})
            for d, f in sorted(days.items())]  # fmt: skip


def quarter(get: Get, which: Quarter) -> Issuers | None:
    """One quarter's filings, read once in each process.

    Args:
        get: Reads one URL of the SEC's.
        which: The quarter.

    Returns:
        Its filings (:func:`filings`), packed, or None when the SEC has not published it.
        Any other error from the SEC is raised again, and the quarter isn't kept.
    """
    if which not in _read:
        try:
            found = filings(get(URL.format(year=which[0], quarter=which[1])))
            _read[which] = {cik: pack(rows) for cik, rows in found.items()}
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            _read[which] = None
    return _read[which]


def _flag(node: ElementTree.Element, path: str) -> bool:
    """Whether a Form 4 XML boolean element is ``1`` or ``true`` (case-insensitive).

    Args:
        node: The parent XML element.
        path: The child element path.
    """
    return _text(node, path).lower() in TRUTHY


def parse_filing(data: bytes, accession: str = "", filed: str = "",
                 known: float = 0.0) -> tuple[int, Filing] | None:  # fmt: skip
    """Parse one Form 4 or 4/A XML filing (#907), by the rules of :func:`filings`.

    Args:
        data: The raw XML bytes of the filing.
        accession: Its accession number.
        filed: Its filing date.
        known: When it became public.

    Returns:
        The issuer's CIK and the filing, or None when the XML isn't a Form 4 or 4/A or lacks
        a CIK.
    """
    try:
        root = ElementTree.fromstring(data)  # noqa: S314 (its size is capped by web.read)
    except ElementTree.ParseError:
        return None
    form = (root.findtext("./documentType") or "").strip()
    cik_text = (root.findtext("./issuer/issuerCik") or "").strip()  # pragma: no mutate, equivalent
    if form not in FORMS or not cik_text.isdecimal():
        return None
    fields = _counts(form, _flag(root, "./aff10b5One"))
    # A role counts once per filing across all reporting owners, as in filings().
    owners = []
    for owner in root.findall("./reportingOwner"):
        roles = tuple(r for tag, r in XML_ROLES.items() if _flag(owner, f"{RELATION}/{tag}"))
        fields |= dict.fromkeys(roles, 1.0)
        if (cik := _text(owner, OWNER_PATH)).isdecimal():
            owners.append((int(cik), roles))
    rows = root.findall("./nonDerivativeTable/nonDerivativeTransaction")
    trades = tuple(t for row in rows if (t := _xml_trade(row)) is not None)
    return int(cik_text), Filing(accession, filed, known, form,
                                 tuple(cik for cik, _ in owners), fields[TEN_PERCENT] > 0,
                                 fields, trades, tuple(roles for _, roles in owners))  # fmt: skip


def _text(node: ElementTree.Element, path: str) -> str:
    """The text of a child element without its outer spaces, or "" when absent.

    Args:
        node: The parent XML element.
        path: The child element path.
    """
    return (node.findtext(path) or "").strip()


def _xml_trade(row: ElementTree.Element) -> Trade | None:
    """One purchase or sale of a Form 4's XML, or None when not counted.

    Args:
        row: Its element.

    Returns:
        The trade, or None when the code and acquired/disposed flag disagree or an equity swap
        is involved (#4765).
    """
    text = functools.partial(_text, row)
    code = text("./transactionCoding/transactionCode")
    direction = text("./transactionAmounts/transactionAcquiredDisposedCode/value")
    if (code not in DIRECTIONS or direction != DIRECTIONS[code]
            or _flag(row, "./transactionCoding/equitySwapInvolved")):  # fmt: skip
        return None

    return Trade(
        code,
        text("./transactionDate/value")[:10],  # a date can carry a time zone
        _number(text("./transactionAmounts/transactionShares/value")),
        _number(text("./transactionAmounts/transactionPricePerShare/value")),
        _after(text("./postTransactionAmounts/sharesOwnedFollowingTransaction/value")),
        text("./ownershipNature/directOrIndirectOwnership/value") != INDIRECT,
        text("./securityTitle/value"),
    )


def from_filings(cik: int, missing: Collection[Quarter], get: Get, since: str,
                 until: str = "9999"  # pragma: no mutate, equivalent: any text after a date
                 ) -> list[Filing]:  # fmt: skip
    """An issuer's Form 4 XML filings of the quarters with no zip yet (#907).

    Args:
        cik: The issuer's CIK.
        missing: The quarters with no published quarterly zip yet.
        get: Reads one URL of the SEC's, paced under its limit.
        since: The first filing date to read, YYYY-MM-DD.
        until: The filing date to stop before.

    Returns:
        The filings, each known at its acceptance time.
    """
    out = []
    # Skip filings where cik is a reporting owner, not the issuer.
    for page in pages(cik, since, get):
        for form, filed, accepted, accession, doc in zip(
            page["form"], page["filingDate"], page["acceptanceDateTime"],
            page["accessionNumber"], page["primaryDocument"], strict=True,
        ):  # fmt: skip
            if (form not in FORMS or not since <= filed < until or not doc
                    or quarter_of(filed) not in missing):  # fmt: skip
                continue
            folder = spinoffs.check_name(accession, spinoffs.ACCESSION, "accession").replace(
                "-", ""
            )
            doc_name = spinoffs.check_name(doc.rpartition("/")[2], spinoffs.DOCUMENT, "document")
            url = spinoffs.FILING_URL.format(cik=cik, folder=folder, name=doc_name)
            parsed = parse_filing(get(url), accession, filed, accepted_at(filed, accepted))
            if parsed and parsed[0] == cik:
                out.append(parsed[1])
    return out


def _published(cik: int, wanted: Sequence[Quarter],
               get: Get) -> tuple[list[Filing], set[Quarter]]:  # fmt: skip
    """An issuer's filings from the quarterly zips.

    Args:
        cik: The issuer's CIK.
        wanted: The quarters to read.
        get: Reads one URL of the SEC's.

    Returns:
        The filings, and the quarters that have no zip yet.
    """
    found: list[Filing] = []
    missing = set()
    progress = Progress(f"Form 4 quarters read for CIK {cik}", len(wanted))
    for which in wanted:
        progress.step()
        issuers = quarter(get, which)
        if issuers is None:
            missing.add(which)
        elif cik in issuers:
            found += unpack(issuers[cik])
    return found, missing


class Found(NamedTuple):
    """What a pull reads of one issuer, with each price in dollars a share."""

    filings: list[Filing]  # the filings to give bars for
    older: list[Filing]  # earlier ones, which only show what is a repeat
    closings: list[str]  # the days that takeovers of the issuer closed


def read(symbol: str, last: str | None, get: Get, root: Path | None = None) -> Found:
    """An issuer's Form 4 filings from a week before the last bar.

    Reads the SEC's quarterly zips where published, and falls back to individual EDGAR
    Form 4 XML filings for unpublished quarters (#907).

    Args:
        symbol: The issuer's central index key (CIK), such as "320193".
        last: The time of the series' last bar, or None for every quarter from 2006.
        get: Reads one URL of the SEC's, with its contact.
        root: The store's root, whose closes show a price in the wrong unit (#4145), or None.

    Returns:
        The filings, from the quarter of a week before ``last``.

    Raises:
        ValueError: The symbol isn't a CIK.
    """
    if not symbol.isdecimal():
        raise ValueError(f"{symbol!r} is not a CIK, such as 320193")
    cik, start = int(symbol), FIRST
    since = f"{FIRST[0]}-01-01"
    if last:
        since = max(since, (datetime.fromisoformat(last) - OVERLAP).date().isoformat())
        start = quarter_of(since)
    now = datetime.now(UTC)
    # An EDGAR document is read once in a pull. The zips have a cache of their own.
    once = functools.cache(get)
    found, missing = _published(cik, quarters(start, (now.year, (now.month - 1) // 3 + 1)), get)
    found += from_filings(cik, missing, once, since)
    # A trade of these filings can be in an earlier one, which this pull has not read (#3904).
    first = earliest(found) or since
    older: list[Filing] = []
    if first < since:
        older, missing = _published(cik, quarters(max(FIRST, quarter_of(first)), start), get)
        older += from_filings(cik, missing, once, first, since)
    closes = trade_prices.closes(root, str(cik))
    return Found(trade_prices.in_dollars(found, closes), trade_prices.in_dollars(older, closes),
                 closings(pages(cik, min(first, since), once)))  # fmt: skip


def fetch(symbol: str, horizon: str, last: str | None, get: Get,
          root: Path | None = None) -> list[Bar]:  # fmt: skip
    """Pull one issuer's insider trades, a bar for each day with a Form 4.

    Args:
        symbol: The issuer's CIK, such as "320193".
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last bar, or None for every quarter from 2006.
        get: Reads one URL of the SEC's, with its contact.
        root: The store's root, which the tick passes (``fetchers.ROOTED``), or None.

    Returns:
        The bars, in time order, from the quarter of a week before ``last``.
    """
    del horizon  # a filing has no horizon
    return bars(*read(symbol, last, get, root))
