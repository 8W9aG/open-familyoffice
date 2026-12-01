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
"""

from __future__ import annotations

import csv
import io
import urllib.error
import zipfile
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta

from open_familyoffice import web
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
TRADES = {"P": (BUYS, BUY_VALUE), "S": (SELLS, SELL_VALUE)}

Get = Callable[[str], bytes]  # reads one URL of the SEC's, with its contact
Quarter = tuple[int, int]
Days = dict[int, dict[str, dict[str, float]]]  # issuer CIK -> filing date -> fields

_read: dict[Quarter, Days] = {}  # the quarters read in this process, for every issuer


def _rows(archive: zipfile.ZipFile, name: str) -> Iterator[dict[str, str]]:
    """The rows of one table of a quarter's zip.

    Args:
        archive: The quarter's zip.
        name: The table's file, such as ``SUBMISSION.tsv``.

    Yields:
        Each row, by column name.
    """
    with archive.open(name) as raw:
        body = web.read(raw, name, MAX_TABLE)
    # pragma: no mutate, equivalent: the case of "utf-8", or the default on a UTF-8 system
    buf = io.BytesIO(body)
    text = io.TextIOWrapper(buf, encoding="utf-8", errors="replace")  # pragma: no mutate
    yield from csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)


def _number(text: str) -> float:
    """A number of the tables, or 0 when the cell is empty or not a number.

    Args:
        text: The cell.

    Returns:
        The number.
    """
    try:
        return float(text)
    except ValueError:
        return 0.0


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
            filings[row["ACCESSION_NUMBER"]] = dict.fromkeys(FIELDS, 0.0) | {
                FILINGS: 1.0, AMENDMENTS: float(row["DOCUMENT_TYPE"] == "4/A"),
                PLANNED: float(row["AFF10B5ONE"].lower() in ("1", "true"))}  # fmt: skip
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
            _read[which] = {}
    return _read[which]


def fetch(symbol: str, horizon: str, last: str | None, get: Get) -> list[Bar]:
    """Pull one issuer's insider trades, a bar for each day with a Form 4.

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
    start = FIRST
    if last:
        since = datetime.fromisoformat(last) - OVERLAP
        start = max(FIRST, (since.year, (since.month - 1) // 3 + 1))
    now = datetime.now(UTC)
    bars = []
    for which in quarters(start, (now.year, (now.month - 1) // 3 + 1)):
        for filed, fields in quarter(get, which).get(int(symbol), {}).items():
            day = datetime.fromisoformat(filed).replace(tzinfo=UTC)
            known = (day + timedelta(days=1)).timestamp()
            bars.append(Bar(day.isoformat(), fields | {KNOWN: known}))
    return sorted(bars, key=lambda bar: bar.time)
