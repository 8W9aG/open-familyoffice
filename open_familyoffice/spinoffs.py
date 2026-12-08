"""Spin-offs from SEC EDGAR, as dated events: each spinco's Form 10 filings and their terms (#803).

A spinco registers its shares on Form 10 (10-12B for an exchange, 10-12G otherwise), and amends
it until the distribution. EDGAR's quarterly index lists every such filing from 1993. Many
Form 10s aren't spin-offs: a shell or a small company that registers its shares files one too.
So a filer counts only when the text of one of its Form 10 filings describes a spin-off.

Each Form 10 filing of a spin-off is a bar at its acceptance time. It holds the spinco's CIK, a
field for a registration or an amendment, and the terms that this filing states (:func:`terms`).
The terms come from the information statement, usually EX-99.1. An early amendment often leaves
them blank, and a later one fills them, so a strategy sees only what was filed by its time.
"""

from __future__ import annotations

import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import spinoff_sections, web
from open_familyoffice.spinoff.parent import ANNOUNCEMENT, COMPLETED, PARENT, load_lookup
from open_familyoffice.spinoff.size import (
    RELATIVE_SIZE,
    add_spinco_events,
    record_event,
    size_from_prices,
)
from open_familyoffice.spinoff_sections import (
    DEBT_TO_ASSETS,
    DEBT_TO_EQUITY,
    INCENTIVE_SHARE,
    PRO_FORMA_DEBT,
)
from open_familyoffice.spinoff_terms import (
    ACCESSION,
    DISTRIBUTED,
    DISTRIBUTION,
    DOCUMENT,
    FILING_URL,
    RATIO,
    RECORD,
    SUBMISSION,
    SUBMISSIONS_URL,
    _number,
    check_name,
    is_spin_off,
    terms,
    text,
)
from open_familyoffice.store import Bar

__all__ = [
    "ACCESSION", "AMENDMENT", "ANNOUNCEMENT", "COMPLETED", "DEBT_TO_ASSETS", "DEBT_TO_EQUITY",
    "DISTRIBUTED", "DISTRIBUTION", "DOCUMENT", "FILING_URL", "INCENTIVE_SHARE", "PARENT",
    "PRO_FORMA_DEBT", "RATIO", "RECORD", "REGISTRATION", "RELATIVE_SIZE", "SPINCO", "SUBMISSION",
    "SUBMISSIONS_URL", "SYMBOL", "_number", "bars", "check_name", "discover", "document",
    "efts_filers", "filers", "filings", "index_filers", "is_spin_off", "paced", "quarters",
    "retried", "size_from_prices", "spinco", "terms", "text",
]  # fmt: skip

SYMBOL = "spin-offs"  # the series of ``sec-edgar`` that this module reads
GAP = 0.12  # seconds between requests, under the SEC's limit of 10 a second
TRIES, WAIT = 4, 30.0  # asks in all, and the first pause, after a server error (retried)
SERVER = 500  # the first HTTP status of a server error
EFTS_URL = "https://efts.sec.gov/LATEST/search-index"  # full-text Form 10 discovery (#996)
EFTS_QUERIES = ('"spin-off" "distribution"', '"spinoff" "distribution"')
EFTS_CAP = 10_000  # EFTS pagination cap; wider windows split recursively
EFTS_FIRST = date(2001, 1, 1)  # SEC EFTS does not index pre-2001 filings (#1154)
PRE_EFTS_END = date(2000, 12, 31)  # last day covered by pre-2001 quarterly indexes (#1154)
EFTS_RETRIES = 3  # retries on EFTS 5xx or timeout before falling back (#1154)
EFTS_BACKOFF = 0.5  # base pause in seconds before retrying a failed EFTS page (#1154)
EFTS_ERRORS = (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, KeyError)
INDEX_URL = "https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{quarter}/form.gz"
MAX_DOC_BYTES = 10 * 1024 * 1024  # cap Form 10 reads while covering later sections (#881, #996)
FORMS = ("10-12B", "10-12G")  # a Form 10's types; an amendment adds "/A"
FIRST = date(1993, 1, 1)  # the first quarter of EDGAR's index
SPINCO = "spinco"  # the field of the spinco's CIK
REGISTRATION = "registration"  # the field of a spinco's first Form 10 filing
AMENDMENT = "amendment"  # the field of each later Form 10 filing
EXHIBIT = re.compile(r"ex-?99(?:[._-]?0?1)(?!\d)", re.I)  # the information statement's file

Get = Callable[[str], bytes]  # reads one URL of the SEC's, with its contact


def paced(get: Get, gap: float = GAP) -> Get:
    """``get``, with ``gap`` seconds before each request, to stay under the SEC's limit.

    Args:
        get: Reads one URL.
        gap: The pause before each request, in seconds.

    Returns:
        The paced reader.
    """

    def read(url: str) -> bytes:
        """Wait, then read the URL.

        Args:
            url: The URL.

        Returns:
            Its bytes.
        """
        time.sleep(gap)
        return get(url)

    return read


def retried(get: Get, tries: int = TRIES, wait: float = WAIT,
            sleep: Callable[[float], None] = time.sleep) -> Get:  # fmt: skip
    """``get``, asked again after a server error or a time-out, as a long first pull meets.

    A 5xx answer, such as 504 Gateway Time-out, or a time-out, is tried again after
    ``wait``, then twice ``wait``, and so on. Any other error, such as 404, is raised at once.

    Args:
        get: Reads one URL.
        tries: How many times to ask in all.
        wait: The first pause before asking again, in seconds.
        sleep: Pauses, for the tests.

    Returns:
        The reader.
    """

    def read(url: str) -> bytes:
        """Read the URL, asking again after a server error or a time-out.

        Args:
            url: The URL.

        Returns:
            Its bytes.

        Raises:
            urllib.error.HTTPError: A client error, or a server error on the last try.
            TimeoutError: A time-out on the last try.
        """
        for n in range(tries - 1):  # each try but the last
            try:
                return get(url)
            except (urllib.error.HTTPError, TimeoutError) as error:
                if isinstance(error, urllib.error.HTTPError) and error.code < SERVER:
                    raise
                sleep(wait * (n + 1))
        return get(url)  # the last try, whose error is raised

    return read


def quarters(start: date, end: date) -> list[tuple[int, int]]:
    """The quarters of EDGAR's index from ``start``'s to ``end``'s, both included.

    Args:
        start: The first day to read.
        end: The last day to read.

    Returns:
        Each quarter as (year, quarter), in order.
    """
    first, last = start.year * 4 + (start.month - 1) // 3, end.year * 4 + (end.month - 1) // 3
    return [(n // 4, n % 4 + 1) for n in range(first, last + 1)]


def filers(index: str) -> set[int]:
    """The CIKs of the companies that filed a Form 10, or an amendment, in one quarter's index.

    Args:
        index: The text of a quarter's ``form.idx``: the form, the company, the CIK, the date
            and the file, in columns.

    Returns:
        The CIKs.
    """
    found = set()
    for line in index.splitlines():
        form = line.split("  ", 1)[0].strip()
        if form.removesuffix("/A") in FORMS:
            cik = re.search(r"\s(\d+)\s+\d{4}-\d{2}-\d{2}\s", line)
            if cik:
                found.add(int(cik.group(1)))
    return found


def filings(pages: list[dict[str, Any]]) -> list[tuple[str, str, str, str]]:
    """A filer's Form 10 filings, from the columns of its submissions' pages.

    Args:
        pages: Each page's columns: ``filings.recent`` of the main document, then each older
            page, as ``data.sec.gov`` gives them.

    Returns:
        Each filing's acceptance time (ISO 8601, UTC), form, accession number and primary
        document, in time order.
    """
    found = []
    for page in pages:
        for n, form in enumerate(page["form"]):
            if form.removesuffix("/A") in FORMS and page["acceptanceDateTime"][n]:
                when = datetime.fromisoformat(page["acceptanceDateTime"][n]).astimezone(UTC)
                found.append((when.isoformat(), form, page["accessionNumber"][n],
                              page["primaryDocument"][n]))  # fmt: skip
    return sorted(found)


def _efts_get(get: Get, url: str) -> bytes:
    """Fetch one EFTS URL, retrying 5xx and timeouts with growing pauses (#1154).

    Args:
        get: Reads one URL.
        url: The EFTS search URL.

    Returns:
        The response bytes.
    """
    attempt = 0
    while True:
        try:
            return get(url)
        except urllib.error.HTTPError as err:
            if err.code < 500 or attempt >= EFTS_RETRIES:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt >= EFTS_RETRIES:
                raise
        time.sleep(max(GAP, EFTS_BACKOFF * (2**attempt)))
        attempt += 1


def _efts_window(get: Get, query: str, start: date, end: date) -> set[int]:
    """Query one EFTS search string across ``[start, end]``, splitting if capped (#996).

    Args:
        get: Reads one URL.
        query: EFTS search query string.
        start: Inclusive start date.
        end: Inclusive end date.

    Returns:
        Candidate CIK integers from matching Form 10 filings.
    """
    ciks: set[int] = set()
    offset = 0
    for _ in range(web.MAX_PAGES):
        params = urllib.parse.urlencode(
            {
                "q": query,
                "forms": ",".join(FORMS),
                "dateRange": "custom",
                "startdt": start.isoformat(),
                "enddt": end.isoformat(),
                "from": offset,
            }
        )
        payload = json.loads(_efts_get(get, f"{EFTS_URL}?{params}"))
        hits_block = payload["hits"]
        total = int(hits_block["total"]["value"])
        if total > EFTS_CAP and start < end:
            # Split capped ranges in half so pagination stays under EFTS's 10,000-hit limit.
            mid = date.fromordinal((start.toordinal() + end.toordinal()) // 2)
            return _efts_window(get, query, start, mid) | _efts_window(
                get, query, mid + timedelta(days=1), end
            )
        hits = hits_block["hits"]
        for hit in hits:
            for cik in hit["_source"]["ciks"]:
                ciks.add(int(cik))
        offset += len(hits)
        if not hits or offset >= total:
            return ciks
    raise ValueError(web.too_many_pages("sec-efts"))


def _year_windows(start: date, end: date) -> list[tuple[date, date]]:
    """Split ``[start, end]`` into calendar-year windows so EFTS fallbacks stay narrow (#1154).

    Args:
        start: Inclusive start date.
        end: Inclusive end date.

    Returns:
        Contiguous ``(window_start, window_end)`` pairs covering ``[start, end]``.
    """
    return [
        (max(start, date(year, 1, 1)), min(end, date(year, 12, 31)))
        for year in range(start.year, end.year + 1)
    ]


def efts_filers(get: Get, start: date, end: date) -> set[int]:
    """Discover candidate spin-off CIKs in ``[start, end]`` using SEC EFTS (#996).

    Args:
        get: Reads one URL of the SEC's.
        start: Inclusive start date.
        end: Inclusive end date.

    Returns:
        Candidate CIK integers from EFTS matches across :data:`EFTS_QUERIES`.
    """
    ciks: set[int] = set()
    for query in EFTS_QUERIES:
        ciks |= _efts_window(get, query, start, end)
    return ciks


def index_filers(get: Get, start: date, end: date) -> set[int]:
    """Read Form 10 CIKs from EDGAR's gzipped quarterly ``form.gz`` index (#996).

    Args:
        get: Reads one URL of the SEC's.
        start: First day to cover.
        end: Last day to cover.

    Returns:
        Candidate CIK integers across every quarter from ``start`` to ``end``.
    """
    ciks: set[int] = set()
    found = quarters(start, end)
    progress = Progress("EDGAR quarterly indexes read", len(found))  # it can take minutes (#1120)
    for year, quarter in found:
        progress.step()
        raw = get(INDEX_URL.format(year=year, quarter=quarter))
        body = web.gunzip(raw, "form.gz", web.MAX_BYTES) if raw[:2] == b"\x1f\x8b" else raw
        # A codec's name ignores case.
        ciks |= filers(body.decode("latin-1"))  # pragma: no mutate, equivalent
    return ciks


def discover(get: Get, start: date, end: date) -> set[int]:
    """Find candidate spin-off CIKs across ``[start, end]``, logging the route taken (#1154).

    Pre-2001 quarters always use :func:`index_filers` because EFTS begins on
    :data:`EFTS_FIRST`. From :data:`EFTS_FIRST` on, EFTS runs per calendar year and falls
    back to :func:`index_filers` only for a window that keeps failing after retries.

    Args:
        get: Reads one URL of the SEC's.
        start: Inclusive start date.
        end: Inclusive end date.

    Returns:
        Candidate CIK integers across ``[start, end]``.
    """
    efts_ciks: set[int] = set()
    index_ciks: set[int] = set()
    used_efts = used_index = False
    if start < EFTS_FIRST:
        # Pre-2001 filings are absent from EFTS, so always read their quarterly indexes.
        index_ciks |= index_filers(get, start, min(end, PRE_EFTS_END))
        used_index = True
    if end >= EFTS_FIRST:
        for w_start, w_end in _year_windows(max(start, EFTS_FIRST), end):
            try:
                efts_ciks |= efts_filers(get, w_start, w_end)
                used_efts = True
            except EFTS_ERRORS as err:
                msg = (
                    f"spin-offs: EFTS failed for {w_start}..{w_end} ({err}); "
                    "falling back to quarterly indexes"
                )
                print(msg, file=sys.stderr, flush=True)  # pragma: no mutate, equivalent: stderr
                index_ciks |= index_filers(get, w_start, w_end)
                used_index = True
    ciks = efts_ciks | index_ciks
    parts = []
    if used_efts:
        parts.append(f"search ({len(efts_ciks)} candidates)")
    if used_index:
        parts.append(f"indexes ({len(index_ciks)} candidates)")
    summary = f"spin-offs: discovery used {' and '.join(parts)} ({len(ciks)} total)"
    print(summary, file=sys.stderr, flush=True)  # pragma: no mutate, equivalent: stderr
    return ciks


def document(cik: int, accession: str, get: Get) -> str:
    """A Form 10 filing's text: its information statement, or the whole submission.

    Args:
        cik: The filer's CIK.
        accession: The filing's accession number, such as "0001193125-25-013282".
        get: Reads one URL.

    Returns:
        The text of the file named EX-99.1, or of the full submission when there is none.
    """
    folder = check_name(accession, ACCESSION, "accession").replace("-", "")
    listing = json.loads(get(FILING_URL.format(cik=cik, folder=folder, name="index.json")))
    names = [item["name"] for item in listing["directory"]["item"]]
    exhibit = next((n for n in names if EXHIBIT.search(n)), f"{accession}.txt")
    check_name(exhibit, DOCUMENT, "document")
    return text(get(FILING_URL.format(cik=cik, folder=folder, name=exhibit)), MAX_DOC_BYTES)


def _spinco_docs(cik: int, get: Get) -> tuple[str, list[tuple[str, str, str]]]:
    """A filer's company name and Form 10 texts, or empty when it isn't a spin-off.

    Args:
        cik: The filer's CIK.
        get: Reads one URL.

    Returns:
        ``(company_name, [(when, form, words), ...])`` in time order, or ``("", [])``.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages = [main["filings"]["recent"]]
    pages += [
        json.loads(
            get(SUBMISSIONS_URL.format(name=check_name(f["name"], SUBMISSION, "submissions")))
        )
        for f in main["filings"].get("files", [])
    ]
    found = [(when, form, document(cik, accession, get))
             for when, form, accession, _ in filings(pages)]  # fmt: skip
    if not any(is_spin_off(words) for _, _, words in found):
        return "", []
    return str(main.get("name", "")), found


def spinco(cik: int, get: Get) -> list[tuple[str, str, dict[str, float]]]:
    """A filer's Form 10 filings with their terms, or none when it isn't a spin-off.

    Args:
        cik: The filer's CIK.
        get: Reads one URL.

    Returns:
        Each filing's acceptance time, form and terms, in time order. Empty when no filing's
        text describes a spin-off (:func:`is_spin_off`).
    """
    _, docs = _spinco_docs(cik, get)
    return [
        (when, form, {**terms(words), **spinoff_sections.extract(words)})
        for when, form, words in docs
    ]


def _check_finite(events: Mapping[datetime, Mapping[str, float]]) -> None:
    """Refuse a filer's events when one has a value that the store can't keep.

    Args:
        events: The filer's values by time.

    Raises:
        ValueError: A value is infinite or not a number, such as one with 400 digits.
    """
    if not all(math.isfinite(v) for values in events.values() for v in values.values()):
        raise ValueError("a value is not finite")


def bars(get: Get, start: date, end: date) -> list[Bar]:
    """The spin-offs' Form 10 and parent 8-K filings from ``start``, as bars at acceptance time.

    Args:
        get: Reads one URL of the SEC's.
        start: The first day of filings to keep. The index is read from its quarter.
        end: The last day of the index to read.

    Returns:
        One bar for each filing, in time order. Two filings with the same acceptance time are
        a microsecond apart, so neither overwrites the other.
    """
    ciks = discover(get, start, end)
    events: dict[datetime, dict[str, float]] = {}
    lookup: tuple[dict[str, set[int]], dict[str, int]] | None = None
    facts_cache: dict[int, Mapping[str, Any] | None] = {}
    fields = (SPINCO, REGISTRATION, AMENDMENT)
    progress = Progress("candidate spin-off filers read", len(ciks))  # hours at the SEC's pace
    for cik in sorted(ciks):
        progress.step()
        try:
            name, docs = _spinco_docs(cik, get)
        except (urllib.error.HTTPError, ValueError):
            continue
        if not docs:
            continue
        if lookup is None:
            lookup = load_lookup(get)
        # One filer's bad text must not lose the other filers' events.
        mine: dict[datetime, dict[str, float]] = {}
        try:
            add_spinco_events(cik, name, docs, start, get, lookup, facts_cache, mine, fields)
            _check_finite(mine)
        except (ValueError, ArithmeticError) as err:
            print(f"spin-offs: skipped the filer {cik} ({err})", file=sys.stderr, flush=True)
            continue
        for moment in sorted(mine):
            record_event(events, moment.isoformat(), start, mine[moment])
    return [Bar(m.isoformat(), events[m]) for m in sorted(events)]
