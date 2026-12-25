"""Institutional equity holdings from SEC EDGAR Form 13F data sets (#909).

Institutional investment managers with over 100 million USD in Section 13(f) securities
file Form 13F-HR within 45 days of each quarter end. Amendments (13F-HR/A) either restate a
prior filing (``RESTATEMENT``) or add newly disclosed positions such as expired confidential
holdings (``NEW HOLDINGS``). The SEC publishes the parsed XML tables as quarterly bulk zip
files starting from 2013 Q2.

A symbol is a security's 9-character CUSIP, such as ``037833100``. Each bar sits at 00:00 UTC
on the report quarter end (``PERIODOFREPORT``). Its :data:`KNOWN` timestamp is 00:00 UTC on
the day after the filing date. Later filings and amendments emit new vintages for the same
report quarter so :meth:`Store.as_of` never leaks future disclosures back.

Fields per bar follow institutional breadth (Chen, Hong & Stein, 2002, #1008) and demand
(Gompers & Metrick, 2001, #1009):

- :data:`MANAGERS`: distinct 13F managers reporting positive long share holdings.
- :data:`SHARES` and :data:`VALUE`: total long shares and USD value. Pre-2023-01-03 values in
  thousands are multiplied by 1,000 so every quarter uses whole USD.
- :data:`PUTS` and :data:`CALLS`: reported put and call option underlying shares.
- :data:`AMENDMENTS`: ``13F-HR/A`` filings that changed this security's holdings in the quarter.
"""

from __future__ import annotations

import csv
import io
import itertools
import math
import re
import zipfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

SEC_ROOT = "https://www.sec.gov"
INDEX_URL = f"{SEC_ROOT}/data-research/sec-markets-data/form-13f-data-sets"
MAX_INDEX = 8 * 1024 * 1024  # max bytes read from the SEC index page
MAX_META = 64 * 1024 * 1024  # max uncompressed bytes for SUBMISSION.tsv / COVERPAGE.tsv
MAX_TABLE = 1024 * 1024 * 1024  # max uncompressed bytes streamed from INFOTABLE.tsv
OVERLAP = timedelta(days=100)  # re-read at least one prior quarter on incremental pulls
DOLLAR_CUTOFF = "2023-01-03"  # SEC switched Form 13F VALUE from thousands to whole dollars
FORMS = ("13F-HR", "13F-HR/A")
INFO_COLS = ("ACCESSION_NUMBER", "CUSIP", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL")
MAX_CACHED_ZIPS = 4  # keep recent zips in RAM for a tick without unbounded historical memory

MANAGERS, SHARES, VALUE = "managers", "shares", "value"
PUTS, CALLS, AMENDMENTS = "puts", "calls", "amendments"
FIELDS = (MANAGERS, SHARES, VALUE, PUTS, CALLS, AMENDMENTS)

_MONTHS = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}  # fmt: skip
_QUARTER_END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
_ZIP_LINK = re.compile(r'href="(/files/[A-Za-z0-9._/-]+\.zip)"', re.IGNORECASE)
_QUARTER_ZIP = re.compile(r"(\d{4})q([1-4])_form13f\.zip$", re.IGNORECASE)
_RANGE_ZIP = re.compile(r"\d{2}[a-z]{3}\d{4}-(\d{2})([a-z]{3})(\d{4})_form13f\.zip$", re.IGNORECASE)

Get = Callable[[str], bytes]  # reads one SEC URL, paced under SEC's rate limit
Holding = tuple[float, float, float, float]  # (shares, value_usd, puts, calls)
ZERO: Holding = (0.0, 0.0, 0.0, 0.0)


@dataclass(frozen=True)
class _Event:
    """One 13F-HR or 13F-HR/A filing event for a single manager and report quarter."""

    filed: str
    accession: str
    period: str
    cik: int
    amendment: bool
    add_only: bool
    holding: Holding | None


# Per-tick caches: discovered zip catalog and bounded recent zip bytes.
_catalog_cache: list[tuple[str, str]] | None = None
_zips: dict[str, bytes] = {}


def clear() -> None:
    """Drop cached 13F zip catalog and downloaded zip bytes between ticks (#909)."""
    global _catalog_cache  # noqa: PLW0603 (module-level per-tick cache, like insiders._read)
    _catalog_cache = None
    _zips.clear()


def _cusip(symbol: str) -> str:
    """Normalize and check a 9-character alphanumeric CUSIP.

    Args:
        symbol: The requested symbol.

    Returns:
        The uppercase 9-character CUSIP.

    Raises:
        ValueError: ``symbol`` is not a 9-character alphanumeric CUSIP.
    """
    clean = symbol.strip().upper()
    if len(clean) != 9 or not (clean.isascii() and clean.isalnum()):
        raise ValueError(f"{symbol!r} is not a 9-character CUSIP, such as 037833100")
    return clean


def _iso_date(text: str | None) -> str | None:
    """Parse an SEC ``DD-MON-YYYY`` date string to ``YYYY-MM-DD``, or None.

    Args:
        text: The raw date cell, or None.

    Returns:
        The ISO date, or None when empty or malformed.
    """
    if not text:
        return None
    parts = text.strip().upper().split("-")
    if len(parts) != 3 or parts[1] not in _MONTHS:
        return None
    if not (parts[0].isdigit() and parts[2].isdigit()):
        return None
    try:
        return datetime(int(parts[2]), _MONTHS[parts[1]], int(parts[0])).date().isoformat()
    except ValueError:
        return None


def _number(text: str) -> float:
    """Parse a numeric TSV cell, returning 0.0 when blank or non-numeric.

    Args:
        text: The raw cell text.

    Returns:
        The parsed float, or 0.0.
    """
    clean = text.strip()
    if not clean:
        return 0.0
    try:
        value = float(clean)
    except ValueError:
        return 0.0
    return value if math.isfinite(value) else 0.0


def _window_end(path: str) -> str | None:
    """Extract the filing-window end date ``YYYY-MM-DD`` from a Form 13F zip filename.

    Handles both legacy ``YYYYqQ_form13f.zip`` (2013q2–2023q4) and rolling
    ``DDmonYYYY-DDmonYYYY_form13f.zip`` (2024 onward) names.

    Args:
        path: The URL path to the zip file.

    Returns:
        The ISO window end date, or None if the filename does not match.
    """
    if match := _QUARTER_ZIP.search(path):
        return f"{match.group(1)}-{_QUARTER_END[int(match.group(2))]}"
    if match := _RANGE_ZIP.search(path):
        return _iso_date(f"{match.group(1)}-{match.group(2)}-{match.group(3)}")
    return None


def catalog(get: Get) -> list[tuple[str, str]]:
    """Discover all Form 13F bulk zip URLs from the SEC index page, oldest first.

    Args:
        get: Reads one SEC URL.

    Returns:
        Pairs of ``(window_end_iso, full_url)`` sorted chronologically.

    Raises:
        ValueError: The SEC index page exceeds :data:`MAX_INDEX`.
    """
    global _catalog_cache  # noqa: PLW0603 (cached once per tick, cleared by clear())
    if _catalog_cache is not None:
        return _catalog_cache
    raw = get(INDEX_URL)
    if len(raw) > MAX_INDEX:
        raise ValueError(f"{INDEX_URL} exceeds {MAX_INDEX} bytes")
    html = raw.decode("utf-8", errors="replace")  # pragma: no mutate
    found: dict[str, str] = {}
    for path in _ZIP_LINK.findall(html):
        if ".." in path or "form13f" not in path.lower():
            continue
        end = _window_end(path)
        if end is not None:
            found[f"{SEC_ROOT}{path}"] = end
    _catalog_cache = sorted(((end, url) for url, end in found.items()))
    return _catalog_cache


def _download(get: Get, url: str) -> bytes:
    """Download one 13F zip with a bounded per-tick cache.

    Args:
        get: Reads one SEC URL.
        url: The zip URL.

    Returns:
        The zip bytes.
    """
    if url in _zips:
        return _zips[url]
    raw = get(url)
    if len(_zips) >= MAX_CACHED_ZIPS:
        _zips.pop(next(iter(_zips)))
    _zips[url] = raw
    return raw


def zip_table(archive: zipfile.ZipFile, name: str) -> zipfile.ZipInfo:
    """Find a table of a 13F zip by its file name, at the top of the zip or in a folder.

    The SEC zip of 2025-06 to 2025-08 holds its tables in a folder (#3410). Every other zip
    holds them at the top.

    Args:
        archive: The open zip archive.
        name: The table's file name, such as ``SUBMISSION.tsv``.

    Returns:
        The entry of the first member whose last path part is ``name``.

    Raises:
        KeyError: The zip has no such table.
    """
    for info in archive.infolist():
        if info.filename.rpartition("/")[2] == name:
            return info
    raise KeyError(f"no {name} in the zip")


def _tsv_rows(archive: zipfile.ZipFile, name: str) -> Iterator[dict[str, str]]:
    """Yield rows of a small metadata TSV table from a 13F zip.

    Args:
        archive: The open zip archive.
        name: The TSV member name, such as ``SUBMISSION.tsv``.

    Yields:
        Each row keyed by column header.
    """
    body = web.unzip(archive, zip_table(archive, name), name, MAX_META)
    buf = io.BytesIO(body)
    # pragma: no mutate, equivalent: utf-8 case and default encoding on UTF-8 systems
    text = io.TextIOWrapper(buf, encoding="utf-8", errors="replace")  # pragma: no mutate
    yield from csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)


def _scan_infotable(
    archive: zipfile.ZipFile,
    cusip: str,
    subs: dict[str, tuple[str, str, int, bool]],
) -> dict[str, Holding]:
    """Stream ``INFOTABLE.tsv`` and aggregate holdings for one CUSIP per accession.

    Pre-filters raw bytes by CUSIP before decoding so scanning multi-million-row tables
    uses minimal memory and time.

    Args:
        archive: The open zip archive.
        cusip: The uppercase 9-character CUSIP.
        subs: Valid 13F-HR / 13F-HR/A submissions keyed by accession number.

    Returns:
        Aggregated ``(shares, value_usd, puts, calls)`` keyed by accession number.
    """
    needle = cusip.encode("ascii")
    by_acc: dict[str, list[float]] = {}
    # Stream line by line in bounded chunks so newline-free payloads cannot bypass MAX_TABLE.
    info = zip_table(archive, "INFOTABLE.tsv")
    web.check_zip_member(info, "INFOTABLE.tsv")
    with archive.open(info) as raw:
        lines = web.read_lines(raw, "INFOTABLE.tsv", MAX_TABLE)
        header_line = next(lines, b"")
        # pragma: no mutate, equivalent: error handler name case
        header = header_line.decode(errors="replace")  # pragma: no mutate
        cols = header.splitlines()[0].split("\t")
        idx = {name.strip(): i for i, name in enumerate(cols)}
        cols_idx = tuple(idx[c] for c in INFO_COLS)
        i_acc, i_cusip, i_val, i_qty, i_type, i_pc = cols_idx
        need = max(cols_idx)
        for line in lines:
            if needle not in line.upper():
                continue
            decoded = line.decode(errors="replace")  # pragma: no mutate
            parts = decoded.splitlines()[0].split("\t")
            if len(parts) <= need or parts[i_cusip].strip().upper() != cusip:
                continue
            acc = parts[i_acc].strip()
            sub = subs.get(acc)
            if sub is None:
                continue
            qty = _number(parts[i_qty])
            putcall = parts[i_pc].strip().upper()
            pos = by_acc.setdefault(acc, [0.0, 0.0, 0.0, 0.0])
            if putcall == "PUT":
                pos[2] += qty
            elif putcall == "CALL":
                pos[3] += qty
            elif parts[i_type].strip().upper() == "SH":
                scale = 1000.0 if sub[0] < DOLLAR_CUTOFF else 1.0
                pos[0] += qty
                pos[1] += _number(parts[i_val]) * scale
    return {acc: (p[0], p[1], p[2], p[3]) for acc, p in by_acc.items()}


def parse_zip(raw: bytes, cusip: str) -> list[_Event]:
    """Read one Form 13F zip and extract chronological filing events for one CUSIP.

    Args:
        raw: The zip file bytes.
        cusip: The uppercase 9-character CUSIP.

    Returns:
        The filing events from this zip (including empty restatements).
    """
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        subs: dict[str, tuple[str, str, int, bool]] = {}
        # Read SUBMISSION and COVERPAGE first so restatements that drop the CUSIP stay known.
        for row in _tsv_rows(archive, "SUBMISSION.tsv"):
            form = (row.get("SUBMISSIONTYPE") or "").strip()
            if form not in FORMS:
                continue
            filed = _iso_date(row.get("FILING_DATE"))
            period = _iso_date(row.get("PERIODOFREPORT"))
            cik_text = row.get("CIK")
            acc = (row.get("ACCESSION_NUMBER") or "").strip()
            if filed and period and cik_text and cik_text.strip().isdigit() and acc:
                subs[acc] = (filed, period, int(cik_text.strip()), form == "13F-HR/A")
        add_only: set[str] = set()
        for row in _tsv_rows(archive, "COVERPAGE.tsv"):
            acc = (row.get("ACCESSION_NUMBER") or "").strip()
            if acc in subs and (row.get("AMENDMENTTYPE") or "").strip().upper() == "NEW HOLDINGS":
                add_only.add(acc)
        found = _scan_infotable(archive, cusip, subs)
    events: list[_Event] = []
    for acc, (filed, period, cik, is_amend) in subs.items():
        pos = found.get(acc)
        is_add = acc in add_only
        if pos is not None or not is_add:
            events.append(_Event(filed, acc, period, cik, is_amend, is_add, pos))
    return events


def _apply(book: dict[int, Holding], event: _Event) -> bool:
    """Apply one filing event to a quarter's manager holdings book.

    Args:
        book: Current holdings for one report quarter, keyed by manager CIK.
        event: The filing event to apply.

    Returns:
        True when the quarter's aggregate book changed.
    """
    prev = book.get(event.cik)
    # NEW HOLDINGS adds delayed/confidential positions; original 13F-HR and RESTATEMENT replace.
    if event.add_only:
        base, add = prev or ZERO, event.holding or ZERO
        nxt: Holding = (
            base[0] + add[0],
            base[1] + add[1],
            base[2] + add[2],
            base[3] + add[3],
        )
        if nxt == prev:
            return False
        book[event.cik] = nxt
        return True
    if event.holding is None or event.holding == ZERO:
        if prev is None:
            return False
        del book[event.cik]
        return True
    if prev == event.holding:
        return False
    book[event.cik] = event.holding
    return True


def _snapshot(period: str, filed: str, book: dict[int, Holding], amends: int) -> Bar:
    """Build one point-in-time vintage bar for a quarter as known after ``filed``.

    Args:
        period: Report quarter end date ``YYYY-MM-DD``.
        filed: Filing date ``YYYY-MM-DD``.
        book: Current manager holdings for ``period``.
        amends: Cumulative amendments affecting ``period`` up to ``filed``.

    Returns:
        The vintage :class:`Bar`.
    """
    time = datetime.fromisoformat(period).replace(tzinfo=UTC).isoformat()
    known = (datetime.fromisoformat(filed).replace(tzinfo=UTC) + timedelta(days=1)).timestamp()
    managers = float(sum(1 for h in book.values() if h[0] > 0.0))
    return Bar(
        time,
        {
            MANAGERS: managers,
            SHARES: sum(h[0] for h in book.values()),
            VALUE: sum(h[1] for h in book.values()),
            PUTS: sum(h[2] for h in book.values()),
            CALLS: sum(h[3] for h in book.values()),
            AMENDMENTS: float(amends),
            KNOWN: known,
        },
    )


def bars_from_events(events: list[_Event], min_period: str | None = None) -> list[Bar]:
    """Replay filing events chronologically into point-in-time quarterly vintage bars.

    Filings on one date share one ``KNOWN`` timestamp. One snapshot bar is emitted per
    ``(period, filing_date)`` pair after applying all filings of that date.

    Args:
        events: Filing events across one or more 13F zips.
        min_period: Optional ``YYYY-MM-DD`` floor to skip older periods on incremental pulls.

    Returns:
        The bars sorted by ``(time, KNOWN)``.
    """
    ordered = sorted(events, key=lambda e: (e.filed, e.accession))
    books: dict[str, dict[int, Holding]] = {}
    amends: dict[str, int] = {}
    out: list[Bar] = []
    # Group by filing date so peak-day filings emit one vintage per quarter per filing date.
    for filed, group in itertools.groupby(ordered, key=lambda e: e.filed):
        touched: set[str] = set()
        for ev in group:
            if min_period is not None and ev.period < min_period:
                continue
            book = books.setdefault(ev.period, {})
            if _apply(book, ev):
                if ev.amendment:
                    amends[ev.period] = amends.get(ev.period, 0) + 1
                touched.add(ev.period)
        for period in sorted(touched):
            out.append(_snapshot(period, filed, books[period], amends.get(period, 0)))
    return sorted(out, key=lambda b: (b.time, b.values[KNOWN]))


def fetch(symbol: str, horizon: str, last: str | None, get: Get) -> list[Bar]:
    """Pull one security's quarterly Form 13F institutional holdings vintages (#909).

    Args:
        symbol: The security's 9-character CUSIP, such as ``037833100``.
        horizon: Unused: 13F filings are quarterly with per-filing vintages.
        last: The time of the series' last bar, or None for full history from 2013 Q2.
        get: Reads one SEC URL, paced under SEC's rate limit.

    Returns:
        The point-in-time bars, sorted by ``(time, KNOWN)``.
    """
    del horizon  # 13F filings have no bar horizon
    cusip = _cusip(symbol)
    min_period = (datetime.fromisoformat(last) - OVERLAP).date().isoformat() if last else None
    events: list[_Event] = []
    files = catalog(get)
    progress = Progress(f"13F quarterly files read for {symbol}", len(files))
    for end, url in files:
        progress.step()
        if min_period is not None and end < min_period:
            continue
        events.extend(parse_zip(_download(get, url), cusip))
    return bars_from_events(events, min_period)
