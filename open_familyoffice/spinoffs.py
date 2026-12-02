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

import html
import json
import re
import time
import urllib.error
import urllib.parse
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import web
from open_familyoffice.store import Bar

SYMBOL = "spin-offs"  # the series of ``sec-edgar`` that this module reads
GAP = 0.12  # seconds between requests, under the SEC's limit of 10 a second
EFTS_URL = "https://efts.sec.gov/LATEST/search-index"  # full-text Form 10 discovery (#996)
EFTS_QUERIES = ('"spin-off" "distribution"', '"spinoff" "distribution"')
EFTS_CAP = 10_000  # EFTS pagination cap; wider windows split recursively
INDEX_URL = "https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{quarter}/form.gz"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/{name}"  # a filer's filings, in pages
FILING_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/{name}"
MAX_DOC_BYTES = 3 * 1024 * 1024  # cap Form 10 reads to summary prefix (#996)
UUENCODE = b"\nbegin 644 "  # start of uuencoded binary attachments in SGML .txt submissions
TAG = re.compile(r"<[^<>]{1,500}>")  # bounded tag regex: linear time on unclosed '<'
SPACE = re.compile(r"\s+")
ACCESSION = re.compile(r"\d{10}-\d{2}-\d{6}")  # an SEC accession number
DOCUMENT = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*(?:/[A-Za-z0-9_-][A-Za-z0-9._-]*)*")
SUBMISSION = re.compile(r"[A-Za-z0-9_-]+\.json")  # an older submissions page's file name
FORMS = ("10-12B", "10-12G")  # a Form 10's types; an amendment adds "/A"
FIRST = date(1993, 1, 1)  # the first quarter of EDGAR's index
SPINCO = "spinco"  # the field of the spinco's CIK
REGISTRATION = "registration"  # the field of a spinco's first Form 10 filing
AMENDMENT = "amendment"  # the field of each later Form 10 filing
RATIO = "ratio"  # spinco shares for each parent share
RECORD = "record date"  # the distribution's record date, in seconds since 1970 (UTC)
DISTRIBUTION = "distribution date"  # the distribution's date, in seconds since 1970 (UTC)
DISTRIBUTED = "distributed"  # the share of the spinco's stock that the parent distributes

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")  # fmt: skip
DATE = r"((?:" + "|".join(MONTHS) + r") \d{1,2}, \d{4})"
WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}  # fmt: skip
PARTS = {"half": 2, "halves": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4,
         "fourth": 4, "fourths": 4, "fifth": 5, "fifths": 5, "sixth": 6, "sixths": 6,
         "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "tenths": 10}  # fmt: skip
SHARES = r"[^.]{0,80}?common stock for (?:each|every) (?P<b>[\w.-]{0,12}?)\s*shares? of"
RATIO_TEXT = re.compile(r"receive (?P<a>[\w\s().,/-]{0,40}?)\s*shares? of " + SHARES, re.I)
RECORD_TEXT = (re.compile(DATE + r",? (?:\(the “record date”\)|the record date)", re.I),
               re.compile(r"record date (?:for the distribution )?(?:is|will be|of) "
                          r"(?:approximately |on )?" + DATE, re.I))  # fmt: skip
DISTRIBUTION_TEXT = (
    re.compile(r"on (?:or about )?" + DATE + r",? the distribution date", re.I),
    re.compile(r"distribution (?:of our common stock )?(?:is expected to|will) (?:occur|take "
               r"place|be made|be effected) on (?:or about )?" + DATE, re.I),
    re.compile(r"distribution date (?:is|will be) (?:on or about )?" + DATE, re.I),
    re.compile(r"distributed by [^.]{1,60}? to you on (?:or about )?" + DATE, re.I),
)  # fmt: skip
PERCENT_TEXT = re.compile(r"distribution of (?:approximately )?(\d+(?:\.\d+)?)% of the "
                          r"(?:issued and )?(?:outstanding )?(?:shares|common)", re.I)  # fmt: skip
ALL_TEXT = re.compile(r"distribute (?:all|100%) of the (?:issued and )?(?:outstanding )?shares",
                      re.I)  # fmt: skip
EXHIBIT = re.compile(r"ex-?99(?:[._-]?0?1)(?!\d)", re.I)  # the information statement's file
SPIN_OFF = re.compile(r"spin[- ]?off", re.I)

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


def check_name(value: str, pattern: re.Pattern[str], what: str) -> str:
    """Validate an SEC file or accession identifier before using it in a URL.

    Args:
        value: The identifier from SEC metadata.
        pattern: The allowed full-match regular expression.
        what: A label for error messages.

    Returns:
        The validated identifier.

    Raises:
        ValueError: ``value`` does not match ``pattern``.
    """
    if not pattern.fullmatch(value):
        raise ValueError(f"unexpected SEC {what}: {value!r}")
    return value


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
        payload = json.loads(get(f"{EFTS_URL}?{params}"))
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


def text(raw: bytes, max_bytes: int | None = None) -> str:
    """A filing's words, with no markup and with each run of spaces made one.

    Truncates before embedded uuencoded binary blocks and uses a bounded tag regex so
    parsing stays linear-time even on full SGML submissions (#996).

    Args:
        raw: An HTML or a plain-text document.
        max_bytes: Optional byte cap applied before decoding.

    Returns:
        The text.
    """
    if max_bytes is not None:
        raw = raw[:max_bytes]
    cut = raw.find(UUENCODE)
    if cut != -1:
        raw = raw[:cut]
    decoded = raw.decode("utf-8", "replace")  # pragma: no mutate, equivalent: a codec's case
    words = html.unescape(TAG.sub(" ", decoded))
    return SPACE.sub(" ", words)


def _number(words: str) -> float | None:
    """A count of shares as a filing writes it: "one", "2", "0.25" or "one-third (1/3) of one".

    Args:
        words: The words before "share" in the ratio's sentence, or "" for "each share".

    Returns:
        The number, or None when the words aren't one.
    """
    words = words.strip().lower()
    fraction = re.search(r"\((\d+)\s*/\s*(\d+)\)", words)
    if fraction:
        return int(fraction.group(1)) / int(fraction.group(2))
    if not words:
        return 1.0
    if re.fullmatch(r"\d+(?:\.\d+)?", words):
        return float(words)
    part = re.match(r"(\w+)[- ](\w+)", words)
    if part and part.group(1) in WORDS and part.group(2) in PARTS:
        return WORDS[part.group(1)] / PARTS[part.group(2)]
    return float(WORDS[words]) if words in WORDS else None


def _seconds(day: str) -> float:
    """A date such as "February 12, 2025", at 00:00 UTC, in seconds since 1970.

    Args:
        day: The date, with the month's full name.

    Returns:
        The time.
    """
    return datetime.strptime(day, "%B %d, %Y").replace(tzinfo=UTC).timestamp()


def terms(words: str) -> dict[str, float]:
    """The distribution's terms that a Form 10's text states: each only when it is there.

    The first sentence that states a term counts. The information statement states its terms
    in its summary, before the details.

    Args:
        words: The filing's text (:func:`text`).

    Returns:
        :data:`RATIO`, :data:`RECORD`, :data:`DISTRIBUTION` and :data:`DISTRIBUTED`, for
        the terms the text gives.
    """
    found: dict[str, float] = {}
    ratio = RATIO_TEXT.search(words)
    mine, theirs = (_number(ratio["a"]), _number(ratio["b"])) if ratio else (None, None)
    if mine and theirs:
        found[RATIO] = mine / theirs
    for name, patterns in ((RECORD, RECORD_TEXT), (DISTRIBUTION, DISTRIBUTION_TEXT)):
        stated = [m for m in (p.search(words) for p in patterns) if m]
        if stated:
            found[name] = _seconds(min(stated, key=lambda m: m.start()).group(1))
    percent = PERCENT_TEXT.search(words)
    if percent:
        found[DISTRIBUTED] = float(percent.group(1)) / 100
    elif ALL_TEXT.search(words):
        found[DISTRIBUTED] = 1.0
    return found


def is_spin_off(words: str) -> bool:
    """Whether a Form 10's text describes a spin-off: it names one and a distribution.

    Args:
        words: The filing's text (:func:`text`).

    Returns:
        True for a spin-off.
    """
    return bool(SPIN_OFF.search(words)) and bool(re.search(r"\bdistribution\b", words, re.I))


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


def spinco(cik: int, get: Get) -> list[tuple[str, str, dict[str, float]]]:
    """A filer's Form 10 filings with their terms, or none when it isn't a spin-off.

    Args:
        cik: The filer's CIK.
        get: Reads one URL.

    Returns:
        Each filing's acceptance time, form and terms, in time order. Empty when no filing's
        text describes a spin-off (:func:`is_spin_off`).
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
        return []
    return [(when, form, terms(words)) for when, form, words in found]


def bars(get: Get, start: date, end: date) -> list[Bar]:
    """The spin-offs' Form 10 filings from ``start``, as bars at their acceptance times.

    Args:
        get: Reads one URL of the SEC's.
        start: The first day of filings to keep. The index is read from its quarter.
        end: The last day of the index to read.

    Returns:
        One bar for each filing, in time order. Two filings with the same acceptance time are
        a microsecond apart, so neither overwrites the other.
    """
    try:
        ciks = efts_filers(get, start, end)
    except (urllib.error.HTTPError, urllib.error.URLError, ValueError, KeyError):
        ciks = index_filers(get, start, end)
    events: dict[datetime, dict[str, float]] = {}
    progress = Progress("candidate spin-off filers read", len(ciks))  # hours at the SEC's pace
    for cik in sorted(ciks):
        progress.step()
        try:
            rows = spinco(cik, get)
        except (urllib.error.HTTPError, ValueError):
            continue
        for n, (when, form, stated) in enumerate(rows):
            kind = AMENDMENT if n or form.endswith("/A") else REGISTRATION
            moment = datetime.fromisoformat(when)
            while moment in events:
                moment = moment.replace(microsecond=moment.microsecond + 1)
            if moment.date() >= start:
                events[moment] = {SPINCO: float(cik), kind: 1.0, **stated}
    return [Bar(m.isoformat(), events[m]) for m in sorted(events)]
