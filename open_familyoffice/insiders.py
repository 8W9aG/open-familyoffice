"""Insider trades from SEC EDGAR's quarterly Form 3, 4 and 5 data sets (#566).

A company's officers and directors report each trade on Form 4, within two business
days. So do the holders of more than 10% of its shares. The SEC puts every Form 3, 4 and 5
of a quarter in one zip of tables, from 2006. This module reads the Form 4s and their
amendments (4/A) only.

A bar is one issuer's Form 4 filings of one day, at 00:00 UTC on the filing date. The files
give the filing date but not the time, so each bar is known from 00:00 UTC on the next day.
Its fields are sums over the day's filings:

- :data:`BUYS` and :data:`SELLS`: the shares bought on the open market (code P) and sold
  (code S), in the non-derivative table. Grants, option exercises, gifts and other codes
  are not counted.
- :data:`BUY_VALUE` and :data:`SELL_VALUE`: those shares times their prices, where a price is
  given.
- :data:`FILINGS` and :data:`AMENDMENTS`: the filings, and the 4/As among them.
- :data:`OFFICER`, :data:`DIRECTOR` and :data:`TEN_PERCENT`: the filings by an owner with
  that role.
- :data:`PLANNED`: the filings that say the trades were under a Rule 10b5-1 plan. Filings
  give this from 2023 only.

A strategy rule reads these fields with ``insider`` (#908) to measure net open-market
purchases over a window, following Lakonishok and Lee (2001, #910). Cohen, Malloy and
Pomorski (2012, #911) separate routine from opportunistic trades using each insider's
history, which these daily company sums do not keep.
"""

from __future__ import annotations

import csv
import io
import json
import math
import urllib.error
import zipfile
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any
from xml.etree import ElementTree

from labinacan.progress import Progress

from open_familyoffice import spinoffs
from open_familyoffice.data.markets import web
from open_familyoffice.store import KNOWN, Bar

URL = ("https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/"
       "{year}q{quarter}_form345.zip")  # fmt: skip
MAX_TABLE = 256 * 1024 * 1024  # the largest uncompressed table read from a quarter's zip
FIRST = (2006, 1)  # the first quarter of the data sets
OVERLAP = timedelta(days=7)  # how far before the last bar a later pull starts
FORMS = ("4", "4/A")
BUYS, SELLS = "buys", "sells"
BUY_VALUE, SELL_VALUE = "buy_value", "sell_value"
FILINGS, AMENDMENTS = "filings", "amendments"
OFFICER, DIRECTOR, TEN_PERCENT = "officer", "director", "ten_percent"
PLANNED = "planned"
FIELDS = (BUYS, SELLS, BUY_VALUE, SELL_VALUE, FILINGS, AMENDMENTS, OFFICER, DIRECTOR,
          TEN_PERCENT, PLANNED)  # fmt: skip
ROLES = {"Officer": OFFICER, "Director": DIRECTOR, "TenPercentOwner": TEN_PERCENT}
XML_ROLES = {"isOfficer": OFFICER, "isDirector": DIRECTOR, "isTenPercentOwner": TEN_PERCENT}
TRADES = {"P": (BUYS, BUY_VALUE), "S": (SELLS, SELL_VALUE)}

Get = Callable[[str], bytes]  # reads one URL of the SEC's, with its contact
Quarter = tuple[int, int]
Days = dict[int, dict[str, dict[str, float]]]  # issuer CIK -> filing date -> fields

# Each quarter read in this process: None marks a 404 (not published yet, #907).
_read: dict[Quarter, Days | None] = {}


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


def days(data: bytes) -> Days:
    """Each issuer's Form 4 filings of a quarter, summed by filing date.

    Args:
        data: The quarter's zip.

    Returns:
        The fields (:data:`FIELDS`) of each issuer's filing dates, as YYYY-MM-DD.
    """
    archive = zipfile.ZipFile(io.BytesIO(data))
    filings: dict[str, dict[str, float]] = {}  # accession number -> its fields
    where: dict[str, tuple[int, str]] = {}  # accession number -> issuer and filing date
    for row in _rows(archive, "SUBMISSION.tsv"):
        if row["DOCUMENT_TYPE"] in FORMS:
            filed = datetime.strptime(row["FILING_DATE"], "%d-%b-%Y").date().isoformat()
            where[row["ACCESSION_NUMBER"]] = (int(row["ISSUERCIK"]), filed)
            # Quarters before 2023 have no 10b5-1 column: no plan is stated there.
            plan = row.get("AFF10B5ONE", "")  # pragma: no mutate, equivalent: not "1" or "true"
            filings[row["ACCESSION_NUMBER"]] = dict.fromkeys(FIELDS, 0.0) | {
                FILINGS: 1.0, AMENDMENTS: float(row["DOCUMENT_TYPE"] == "4/A"),
                PLANNED: float(plan.lower() in ("1", "true"))}  # fmt: skip
    for row in _rows(archive, "REPORTINGOWNER.tsv"):
        owner = filings.get(row["ACCESSION_NUMBER"])
        if owner is None:
            continue
        for role in row["RPTOWNER_RELATIONSHIP"].split(","):
            if role in ROLES:
                owner[ROLES[role]] = 1.0  # a role counts once in a filing, for any owner
    for row in _rows(archive, "NONDERIV_TRANS.tsv"):
        fields = filings.get(row["ACCESSION_NUMBER"])
        if fields and row["TRANS_CODE"] in TRADES:
            count, worth = TRADES[row["TRANS_CODE"]]
            fields[count] += _number(row["TRANS_SHARES"])
            fields[worth] += _number(row["TRANS_SHARES"]) * _number(row["TRANS_PRICEPERSHARE"])
    out: Days = {}
    for accession, (issuer, filed) in where.items():
        day = out.setdefault(issuer, {}).setdefault(filed, dict.fromkeys(FIELDS, 0.0))
        for name, amount in filings[accession].items():
            day[name] += amount
    return out


def quarters(start: Quarter, end: Quarter) -> list[Quarter]:
    """The quarters from ``start`` to ``end``, both included.

    Args:
        start: The first, as (year, quarter).
        end: The last.

    Returns:
        The quarters, in order.
    """
    first, last = start[0] * 4 + start[1] - 1, end[0] * 4 + end[1] - 1
    return [(n // 4, n % 4 + 1) for n in range(first, last + 1)]


def quarter(get: Get, which: Quarter) -> Days:
    """One quarter's filings, read once in each process.

    Args:
        get: Reads one URL of the SEC's.
        which: The quarter.

    Returns:
        Its filings (:func:`days`). A quarter that the SEC has not published has none.
        Any other error from the SEC is raised again, and the quarter isn't kept.
    """
    if which not in _read:
        try:
            _read[which] = days(get(URL.format(year=which[0], quarter=which[1])))
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            _read[which] = None
    return _read[which] or {}


def _flag(node: ElementTree.Element, path: str) -> bool:
    """Whether a Form 4 XML boolean element is true or 1.

    Args:
        node: The parent XML element.
        path: The child element path.

    Returns:
        True when the element text is ``1`` or ``true`` (case-insensitive).
    """
    return (node.findtext(path) or "").strip().lower() in ("1", "true")


def parse_xml(data: bytes) -> tuple[int, dict[str, float]] | None:
    """Parse one Form 4 or 4/A XML filing into its issuer CIK and fields (#907).

    Matches the fields and rules of :func:`days` for the SEC's quarterly tables.

    Args:
        data: The raw XML bytes of the filing.

    Returns:
        ``(issuer_cik, fields)``, or None when the XML isn't a Form 4 or 4/A or lacks a CIK.
    """
    try:
        root = ElementTree.fromstring(data)  # noqa: S314 (its size is capped by web.read)
    except ElementTree.ParseError:
        return None
    doc_type = (root.findtext("./documentType") or "").strip()
    cik_text = (root.findtext("./issuer/issuerCik") or "").strip()  # pragma: no mutate, equivalent
    if doc_type not in FORMS or not cik_text.isdigit():
        return None
    fields = dict.fromkeys(FIELDS, 0.0) | {
        FILINGS: 1.0,
        AMENDMENTS: float(doc_type == "4/A"),
        PLANNED: float(_flag(root, "./aff10b5One")),
    }
    # A role counts once per filing across all reporting owners, matching days().
    for owner in root.findall("./reportingOwner/reportingOwnerRelationship"):
        for tag, role in XML_ROLES.items():
            if _flag(owner, f"./{tag}"):
                fields[role] = 1.0
    for tx in root.findall("./nonDerivativeTable/nonDerivativeTransaction"):
        code = (tx.findtext("./transactionCoding/transactionCode") or "").strip()
        if code in TRADES:
            count, worth = TRADES[code]
            shares = _number(tx.findtext("./transactionAmounts/transactionShares/value") or "")
            price = _number(
                tx.findtext("./transactionAmounts/transactionPricePerShare/value") or ""
            )
            fields[count] += shares
            fields[worth] += shares * price
    return int(cik_text), fields


def _pages(cik: int, earliest: str, get: Get) -> list[dict[str, Any]]:
    """The EDGAR submission pages for ``cik`` that may hold filings on or after ``earliest``.

    Args:
        cik: The issuer's CIK.
        earliest: The earliest filing date needed (YYYY-MM-DD).
        get: Reads one URL of the SEC's.

    Returns:
        The ``recent`` block followed by any archive pages ending on or after ``earliest``.
    """
    try:
        payload = json.loads(get(spinoffs.SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return []
    filings = payload["filings"]
    pages = [filings["recent"]]
    for extra in filings.get("files", []):
        if extra["filingTo"] >= earliest:
            name = spinoffs.check_name(extra["name"], spinoffs.SUBMISSION, "submissions")
            pages.append(json.loads(get(spinoffs.SUBMISSIONS_URL.format(name=name))))
    return pages


def _quarter_of(filed: str) -> Quarter:
    """The ``(year, quarter)`` of an ISO filing date string (YYYY-MM-DD).

    Args:
        filed: The filing date.

    Returns:
        ``(year, quarter)``.
    """
    return (int(filed[:4]), (int(filed[5:7]) - 1) // 3 + 1)


def _accepted_at(filed: str, accepted: str) -> float:
    """When a Form 4 filing became public, in UTC seconds since 1970.

    Args:
        filed: The filing date (YYYY-MM-DD).
        accepted: The EDGAR acceptance timestamp, or empty to fall back to next-day midnight.

    Returns:
        The POSIX timestamp.
    """
    if accepted:
        return datetime.fromisoformat(accepted).timestamp()
    return (datetime.fromisoformat(filed).replace(tzinfo=UTC) + timedelta(days=1)).timestamp()


def from_filings(cik: int, missing: set[Quarter], get: Get, since: str | None = None) -> list[Bar]:
    """Build daily insider-trade bars from EDGAR Form 4 XML filings for unpublished quarters (#907).

    Each bar sits at 00:00 UTC on the filing date. :data:`KNOWN` is the latest acceptance
    time of that day's Form 4 filings.

    Args:
        cik: The issuer's CIK.
        missing: The quarters with no published quarterly zip yet.
        get: Reads one URL of the SEC's, paced under its limit.
        since: Optional YYYY-MM-DD cutoff to skip filings older than the overlap window.

    Returns:
        The bars, in time order.
    """
    first_q = min(missing)
    earliest = f"{first_q[0]:04d}-{(first_q[1] - 1) * 3 + 1:02d}-01"
    cutoff = max(earliest, since) if since else earliest
    by_day: dict[str, dict[str, float]] = {}
    known_at: dict[str, float] = {}
    # Read each matching Form 4 XML; skip filings where cik is a reporting owner, not the issuer.
    for page in _pages(cik, cutoff, get):
        for form, filed, accepted, accession, doc in zip(
            page["form"], page["filingDate"], page["acceptanceDateTime"],
            page["accessionNumber"], page["primaryDocument"], strict=True,
        ):  # fmt: skip
            if form not in FORMS or filed < cutoff or _quarter_of(filed) not in missing or not doc:
                continue
            folder = spinoffs.check_name(accession, spinoffs.ACCESSION, "accession").replace(
                "-", ""
            )
            doc_name = spinoffs.check_name(doc.rpartition("/")[2], spinoffs.DOCUMENT, "document")
            url = spinoffs.FILING_URL.format(cik=cik, folder=folder, name=doc_name)
            parsed = parse_xml(get(url))
            if parsed is None or parsed[0] != cik:
                continue
            day = by_day.setdefault(filed, dict.fromkeys(FIELDS, 0.0))
            for name, amount in parsed[1].items():
                day[name] += amount
            at = _accepted_at(filed, accepted)
            known_at[filed] = max(known_at.get(filed, at), at)
    return [
        Bar(datetime.fromisoformat(f).replace(tzinfo=UTC).isoformat(), ds | {KNOWN: known_at[f]})
        for f, ds in sorted(by_day.items())
    ]


def fetch(symbol: str, horizon: str, last: str | None, get: Get) -> list[Bar]:
    """Pull one issuer's insider trades, a bar for each day with a Form 4.

    Reads the SEC's quarterly zips where published, and falls back to individual EDGAR
    Form 4 XML filings for unpublished quarters (#907).

    Args:
        symbol: The issuer's central index key (CIK), such as "320193".
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last bar, or None for every quarter from 2006.
        get: Reads one URL of the SEC's, with its contact.

    Returns:
        The bars, in time order, from the quarter of a week before ``last``.

    Raises:
        ValueError: The symbol isn't a CIK.
    """
    del horizon  # a filing has no horizon
    if not symbol.isdigit():
        raise ValueError(f"{symbol!r} is not a CIK, such as 320193")
    cik = int(symbol)
    start, since_day = FIRST, None
    if last:
        since = datetime.fromisoformat(last) - OVERLAP
        since_day = since.date().isoformat()
        start = max(FIRST, (since.year, (since.month - 1) // 3 + 1))
    now = datetime.now(UTC)
    bars: list[Bar] = []
    missing: set[Quarter] = set()
    # Read published quarters from the zip; defer 404 quarters to live Form 4 XML filings.
    wanted = quarters(start, (now.year, (now.month - 1) // 3 + 1))
    progress = Progress(f"Form 4 quarters read for CIK {cik}", len(wanted))
    for which in wanted:
        progress.step()
        data = quarter(get, which)
        if _read[which] is None:
            missing.add(which)
            continue
        for filed, fields in data.get(cik, {}).items():
            day = datetime.fromisoformat(filed).replace(tzinfo=UTC)
            known = (day + timedelta(days=1)).timestamp()
            bars.append(Bar(day.isoformat(), fields | {KNOWN: known}))
    if missing:
        bars.extend(from_filings(cik, missing, get, since=since_day))
    return sorted(bars, key=lambda bar: bar.time)
