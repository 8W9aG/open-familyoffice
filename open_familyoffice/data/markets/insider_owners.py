"""Each insider's own Form 4 trades in an issuer, for tests of copying insiders (#3385).

The ``sec-insiders`` dataset (:mod:`insiders`) sums an issuer's Form 4 filings by day, so it
loses who traded. This dataset reads the same SEC quarterly zips and keeps the reporting owner.
A rule can then rank each insider on the trades that the insider made public before.

A bar is one reporting owner's Form 4 and 4/A filings of one day in one issuer. The filings
must hold an open-market purchase (code P) or sale (code S). Its fields:

- :data:`OWNER`: the owner's central index key (CIK), as a float. A float64 holds a CIK of ten
  digits exactly.
- ``buys``, ``sells``, ``buy_value`` and ``sell_value``: as in :mod:`insiders`, over the owner's
  filings of the day.
- ``officer``, ``director`` and ``ten_percent``: 1 when the owner has that role in a filing.

A filing can name more than one reporting owner, such as a fund and its general partner. Each
owner then gets the filing's trades in full. A bar sits at 00:00 UTC on the filing date. Two
bars of one day are a microsecond apart, in the order of their owners' CIKs. Each bar from a
quarterly zip is known from 00:00 UTC on the next day. A quarter with no zip yet is read from
the issuer's Form 4 XML filings (:func:`insiders.from_filings`), each known at its acceptance.
"""

from __future__ import annotations

import urllib.error
import zipfile
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from io import BytesIO
from xml.etree import ElementTree

from labinacan.progress import Progress

from open_familyoffice.data.filings import insiders, spinoffs
from open_familyoffice.storage import edgar_pages
from open_familyoffice.store.store import KNOWN, Bar

DATASET = "sec-insider-owners"  # the dataset's registry id
OWNER = "owner"  # the field of the reporting owner's CIK
ROLE_FIELDS = (insiders.OFFICER, insiders.DIRECTOR, insiders.TEN_PERCENT)
FIELDS = (OWNER, insiders.BUYS, insiders.SELLS, insiders.BUY_VALUE, insiders.SELL_VALUE,
          *ROLE_FIELDS)  # fmt: skip
TICK = timedelta(microseconds=1)  # the gap between two bars of one day

# The filing date, the owner's CIK, and the other fields in the order of FIELDS. A tuple of
# floats is a fifth of a dict's size, and a pull keeps every quarter's rows in memory.
Row = tuple[str, int, tuple[float, ...]]
Found = tuple[str, int, dict[str, float], float]  # a row's date, owner, fields and known time
Owners = dict[int, list[Row]]  # issuer CIK -> each owner's day with a trade

# Each quarter read in this process: None marks a 404 (not published yet).
_read: dict[edgar_pages.Quarter, Owners | None] = {}


def clear() -> None:
    """Drop the quarters read, so that the next pull reads them again."""
    _read.clear()


def _blank() -> dict[str, float]:
    """The fields of an owner's day with nothing in them.

    Returns:
        Each field but :data:`OWNER`, at 0.
    """
    return dict.fromkeys(FIELDS[1:], 0.0)


def _add(into: dict[str, float], fields: dict[str, float]) -> None:
    """Add one filing's fields to an owner's day: sums the trades, and keeps each role.

    Args:
        into: The day's fields.
        fields: The filing's fields.
    """
    for name, amount in fields.items():
        into[name] = max(into[name], amount) if name in ROLE_FIELDS else into[name] + amount


def _traded(fields: dict[str, float]) -> bool:
    """Whether fields hold an open-market purchase or sale.

    Args:
        fields: The fields.

    Returns:
        True when shares were bought or sold.
    """
    return fields[insiders.BUYS] > 0 or fields[insiders.SELLS] > 0


def owners(data: bytes) -> Owners:
    """Each issuer's owners' days with an open-market trade, from one quarter's zip.

    Args:
        data: The quarter's zip.

    Returns:
        The rows of each issuer, by its CIK.
    """
    archive = zipfile.ZipFile(BytesIO(data))
    where: dict[str, tuple[int, str]] = {}  # accession number -> issuer and filing date
    for row in insiders._rows(archive, "SUBMISSION.tsv"):
        if row["DOCUMENT_TYPE"] in insiders.FORMS:
            filed = datetime.strptime(row["FILING_DATE"], "%d-%b-%Y").date().isoformat()
            where[row["ACCESSION_NUMBER"]] = (int(row["ISSUERCIK"]), filed)
    trades: dict[str, dict[str, float]] = {}  # accession number -> its trades
    for row in insiders._rows(archive, "NONDERIV_TRANS.tsv"):
        code, accession = row["TRANS_CODE"], row["ACCESSION_NUMBER"]
        if accession in where and code in insiders.TRADES:
            count, worth = insiders.TRADES[code]
            shares = insiders._number(row["TRANS_SHARES"])
            fields = trades.setdefault(accession, _blank())
            fields[count] += shares
            fields[worth] += shares * insiders._number(row["TRANS_PRICEPERSHARE"])
    days: dict[tuple[int, str, int], dict[str, float]] = {}
    for row in insiders._rows(archive, "REPORTINGOWNER.tsv"):
        accession = row["ACCESSION_NUMBER"]
        if accession not in trades or not row["RPTOWNERCIK"].strip().isdecimal():
            continue
        issuer, filed = where[accession]
        roles = {insiders.ROLES[r] for r in row["RPTOWNER_RELATIONSHIP"].split(",")
                 if r in insiders.ROLES}  # fmt: skip
        fields = trades[accession] | {r: 1.0 for r in roles}
        _add(days.setdefault((issuer, filed, int(row["RPTOWNERCIK"])), _blank()), fields)
    out: Owners = {}
    for (issuer, filed, owner), fields in sorted(days.items()):
        if _traded(fields):
            out.setdefault(issuer, []).append((filed, owner, tuple(fields.values())))
    return out


def quarter(get: edgar_pages.Get, which: edgar_pages.Quarter) -> Owners | None:
    """One quarter's rows, read once in each process.

    Args:
        get: Reads one URL of the SEC's.
        which: The quarter.

    Returns:
        Its rows (:func:`owners`), or None when the SEC has not published it. Any other error
        from the SEC is raised again, and the quarter isn't kept.
    """
    if which not in _read:
        try:
            _read[which] = owners(get(insiders.URL.format(year=which[0], quarter=which[1])))
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            _read[which] = None
    return _read[which]


def parse_xml(data: bytes) -> tuple[int, list[tuple[int, dict[str, float]]]] | None:
    """One Form 4 or 4/A XML filing's issuer, and each reporting owner's fields.

    It follows the rules of :func:`owners` for the quarterly tables.

    Args:
        data: The filing's XML.

    Returns:
        The issuer's CIK and each owner's CIK and fields, or None when the XML isn't a Form 4
        or 4/A, or lacks the issuer's CIK. An owner with no CIK is left out.
    """
    parsed = insiders.parse_xml(data)
    if parsed is None:
        return None
    root = ElementTree.fromstring(data)  # noqa: S314 (insiders.parse_xml read it already)
    trades = {name: parsed[1][name] for name in FIELDS[1:5]}
    found = []
    for owner in root.findall("./reportingOwner"):
        cik = (owner.findtext("./reportingOwnerId/rptOwnerCik") or "").strip()
        if not cik.isdecimal():
            continue
        relation = owner.find("./reportingOwnerRelationship")
        roles = {role: 1.0 for tag, role in insiders.XML_ROLES.items()
                 if relation is not None and insiders._flag(relation, f"./{tag}")}  # fmt: skip
        found.append((int(cik), _blank() | trades | roles))
    return parsed[0], found


def bars(rows: Iterable[Found]) -> list[Bar]:
    """The bars of one issuer's rows, a microsecond apart within a day.

    Args:
        rows: Each row's filing date, owner's CIK, fields and the POSIX time it was known.

    Returns:
        The bars, in time order: by day, then by owner.
    """
    out: list[Bar] = []
    place: dict[str, int] = {}  # each day's next bar's microseconds
    for filed, owner, fields, known in sorted(rows, key=lambda r: (r[0], r[1])):
        n = place.get(filed, 0)
        place[filed] = n + 1
        at = datetime.fromisoformat(filed).replace(tzinfo=UTC) + n * TICK
        out.append(Bar(at.isoformat(), fields | {OWNER: float(owner), KNOWN: known}))
    return out


def from_filings(cik: int, missing: set[edgar_pages.Quarter], get: edgar_pages.Get,
                 since: str | None = None) -> list[Found]:  # fmt: skip
    """Each owner's days with a trade, from the issuer's Form 4 XML filings.

    It reads the quarters that have no zip yet.

    Args:
        cik: The issuer's CIK.
        missing: The quarters with no zip yet.
        get: Reads one URL of the SEC's.
        since: The first filing date to read, YYYY-MM-DD, or None for each missing quarter.

    Returns:
        The rows, each with the latest acceptance time of the owner's filings that day.
    """
    first = min(missing)
    earliest = f"{first[0]:04d}-{(first[1] - 1) * 3 + 1:02d}-01"
    cutoff = max(earliest, since) if since else earliest
    days: dict[tuple[str, int], dict[str, float]] = {}
    known: dict[tuple[str, int], float] = {}
    for page in edgar_pages.pages(cik, cutoff, get):
        # pragma: no mutate, equivalent: EDGAR's columns of a page have one length
        for form, filed, accepted, accession, doc in zip(
            page["form"], page["filingDate"], page["acceptanceDateTime"],
            page["accessionNumber"], page["primaryDocument"], strict=True,  # pragma: no mutate
        ):  # fmt: skip
            if (form not in insiders.FORMS or filed < cutoff or not doc
                    or edgar_pages.quarter_of(filed) not in missing):  # fmt: skip
                continue
            folder = spinoffs.check_name(accession, spinoffs.ACCESSION, "accession")
            name = spinoffs.check_name(doc.rpartition("/")[2], spinoffs.DOCUMENT, "document")
            url = spinoffs.FILING_URL.format(cik=cik, folder=folder.replace("-", ""), name=name)
            parsed = parse_xml(get(url))
            if parsed is None or parsed[0] != cik:
                continue
            at = edgar_pages.accepted_at(filed, accepted)
            for owner, fields in parsed[1]:
                _add(days.setdefault((filed, owner), _blank()), fields)
                known[filed, owner] = max(known.get((filed, owner), at), at)
    return [(f, o, fs, known[f, o]) for (f, o), fs in days.items() if _traded(fs)]


def fetch(symbol: str, horizon: str, last: str | None, get: edgar_pages.Get) -> list[Bar]:
    """Pull one issuer's insiders' trades: a bar for each owner's day with a trade.

    Args:
        symbol: The issuer's CIK, such as "320193".
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last bar, or None for every quarter from 2006.
        get: Reads one URL of the SEC's, with its contact.

    Returns:
        The bars, in time order, from the quarter of a week before ``last``.

    Raises:
        ValueError: The symbol isn't a CIK.
    """
    del horizon  # a filing has no horizon
    if not symbol.isdecimal():
        raise ValueError(f"{symbol!r} is not a CIK, such as 320193")
    cik, start, since = int(symbol), insiders.FIRST, None
    if last:
        back = datetime.fromisoformat(last) - insiders.OVERLAP
        since = back.date().isoformat()
        start = max(insiders.FIRST, (back.year, (back.month - 1) // 3 + 1))
    now = datetime.now(UTC)
    wanted = insiders.quarters(start, (now.year, (now.month - 1) // 3 + 1))
    rows, missing = [], set()
    progress = Progress(f"Form 4 quarters read for the owners of CIK {cik}", len(wanted))
    for which in wanted:
        progress.step()
        found = quarter(get, which)
        if found is None:
            missing.add(which)
            continue
        for filed, owner, values in found.get(cik, []):
            day = datetime.fromisoformat(filed).replace(tzinfo=UTC)
            # pragma: no mutate, equivalent: owners() makes each tuple from FIELDS[1:]
            fields = dict(zip(FIELDS[1:], values, strict=True))  # pragma: no mutate
            rows.append((filed, owner, fields, (day + timedelta(days=1)).timestamp()))
    if missing:
        rows += from_filings(cik, missing, get, since=since)
    return bars(rows)
