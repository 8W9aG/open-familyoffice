"""The text of 10-K, 10-Q and S-1 filings from SEC EDGAR, by section, and its measures (#568).

Each filing's primary document is read once. Its tables of numbers and its markup are
dropped, and its main sections are split out. The text is kept on the Volume, one file a
filing, at ``filings/<CIK>/<accession>.json``. Only the measures go into the store, as the
series ``sec-text``. Each is a 10-K's or 10-Q's similarity to the same form a year before.
Cohen, Malloy and Nguyen (2020) find that it predicts returns
(``docs/literature/lazy-prices.md``).

A section's heading also appears in the table of contents. So a section is the longest span
from its heading to the next section's heading. A span under :data:`MIN_WORDS` counts as not
found.
"""

from __future__ import annotations

import json
import math
import re
import urllib.error
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple, cast

from labinacan.progress import Progress

from open_familyoffice.data.filings import tone
from open_familyoffice.data.filings.spinoffs import FILING_URL, SUBMISSIONS_URL, Get, text
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

DATASET = "sec-text"  # the measures' dataset; a symbol is the company's CIK
FOLDER = "filings"  # the Volume's folder of the filings' text
FORMS = ("10-K", "10-Q", "S-1")  # an amendment adds "/A"
MEASURED = ("10-K", "10-Q")  # the forms with a year before to compare
PARTS = ("full", "risk", "mdna")  # the whole text and the two sections
NUMERIC = 0.15  # the share of digits above which a table is numbers, and is dropped
MIN_WORDS = 200  # the fewest words a section needs, so a contents entry isn't one
YEAR = (timedelta(days=300), timedelta(days=430))  # how long before "a year before" is
ITEM = r"item\s*{n}\s*\.?\s*[-–—:]?\s*"  # a section's heading, such as "Item 1A. "
SECTIONS = {  # each form's sections: the start of its heading, and of the next heading
    "10-K": {"risk": (ITEM.format(n="1a") + r"risk\s+factors",
                      ITEM.format(n="1b") + "|" + ITEM.format(n="2") + r"properties"),
             "mdna": (ITEM.format(n="7") + r"management.{0,3}s\s+discussion",
                      ITEM.format(n="7a") + "|" + ITEM.format(n="8") + r"financial\s+state")},
    "10-Q": {"risk": (ITEM.format(n="1a") + r"risk\s+factors",
                      ITEM.format(n="2") + r"unregistered|" + ITEM.format(n="6") + "exhibits"),
             "mdna": (ITEM.format(n="2") + r"management.{0,3}s\s+discussion",
                      ITEM.format(n="3") + r"quantitative|" + ITEM.format(n="4") + "controls")},
    "S-1": {"risk": (r"\brisk\s+factors\b",
                     r"(?:special|cautionary)\s+note\s+regarding\s+forward|use\s+of\s+proceeds")},
}  # fmt: skip
TABLE_TAG = re.compile(r"<table\b|</table\s*>", re.I)
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")
ACCESSION = re.compile(r"\d{10}-\d{2}-\d{6}")  # an SEC accession number
DOCUMENT = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*(?:/[A-Za-z0-9_-][A-Za-z0-9._-]*)*")
SUBMISSION = re.compile(r"[A-Za-z0-9_-]+\.json")  # an older submissions page's file name


class Filing(NamedTuple):
    """One filing of a company, from its EDGAR submissions."""

    accepted: str  # the acceptance time, ISO 8601 in UTC
    form: str  # such as "10-K" or "10-K/A"
    accession: str  # such as "0000320193-25-000079"
    document: str  # the primary document's file name


NOT_FOUND = 404  # EDGAR's answer for a listed document it no longer serves
# Each measure a filing's bar can hold. A rule reads one by name with text (#1255). They are the
# similarities, the sections found, and the Loughran-McDonald tone of each part.
FIELDS = (*(f"{m}_{p}" for m in ("cosine", "jaccard") for p in PARTS),
          *(f"{p}_found" for p in PARTS[1:]),
          *(f"tone_{n}_{k}_{p}" for n in tone.LISTS for k in ("share", "tfidf")
            for p in PARTS))  # fmt: skip


def listed(pages: list[dict[str, list[str]]]) -> list[Filing]:
    """A company's 10-K, 10-Q and S-1 filings, amendments included, in time order.

    Args:
        pages: The columns of each submissions page: ``filings.recent``, then each older page.

    Returns:
        The filings. A filing that EDGAR lists with no primary document, as it does for some
        filed before 2001, is left out: it has no document to read.
    """
    found = []
    for page in pages:
        for n, form in enumerate(page["form"]):
            if form.removesuffix("/A") in FORMS and page["primaryDocument"][n]:
                when = datetime.fromisoformat(page["acceptanceDateTime"][n])
                found.append(Filing(when.isoformat(), form, page["accessionNumber"][n],
                                    page["primaryDocument"][n]))  # fmt: skip
    return sorted(found)


def _strip_numeric_tables(words: str) -> str:
    """Drop numeric HTML tables in linear time without backtracking on unclosed tags.

    Some filers set a section's heading in a table, so a table of words is kept.

    Args:
        words: The decoded HTML or plain-text document.

    Returns:
        The document with numeric tables replaced by spaces.
    """
    out: list[str] = []
    pos = 0
    open_at: int | None = None
    # Match open/close table tokens linearly so unclosed <table> tags never backtrack.
    for match in TABLE_TAG.finditer(words):
        if match.group(0).startswith("</"):
            if open_at is not None:
                chunk = words[open_at : match.end()]
                inner = text(chunk.encode())
                digits = sum(c.isdigit() for c in inner)
                letters = sum(c.isalpha() for c in inner)
                out.append(" " if digits > NUMERIC * (digits + letters) else chunk)
                pos = match.end()
                open_at = None
        elif open_at is None:
            out.append(words[pos : match.start()])
            open_at = match.start()
    out.append(words[pos if open_at is None else open_at :])
    return "".join(out)


def clean(raw: bytes) -> str:
    """A document's words, with its tables of numbers and its markup dropped.

    Loughran and McDonald (2011) note that tables add words that carry no news.

    Args:
        raw: The HTML or plain-text document.

    Returns:
        The text.
    """
    words = raw.decode("utf-8", "replace")  # pragma: no mutate, equivalent: a codec's case
    return text(_strip_numeric_tables(words).encode()).strip()


def section(words: str, start: str, end: str, min_words: int = MIN_WORDS) -> str | None:
    """The longest span from a heading to the next section's heading.

    Args:
        words: The filing's text.
        start: The pattern of the section's heading.
        end: The pattern of the next section's heading.
        min_words: Fewest words a span needs so a contents entry is skipped.

    Returns:
        The section, or None when no span has ``min_words`` words.
    """
    ends = re.compile(end, re.I)
    first = last = 0  # the longest span so far
    stop = -1  # where the next section starts, for every heading before it
    for head in re.finditer(start, words, re.I):
        # Search again only past the last stop, so the text is searched once in all.
        if stop < head.end():
            found = ends.search(words, head.end())
            stop = found.start() if found else len(words)
        if stop - head.start() > last - first:
            first, last = head.start(), stop
    best = words[first:last]
    return best.strip() if len(best.split()) >= min_words else None


def split(words: str, form: str) -> dict[str, str]:
    """A filing's whole text and the sections that its form has and that were found.

    Args:
        words: The filing's text.
        form: Its form, an amendment's included.

    Returns:
        The text by part: "full", then "risk" and "mdna" where found.
    """
    parts = {"full": words}
    for name, (start, end) in SECTIONS[form.removesuffix("/A")].items():
        found = section(words, start, end)
        if found:
            parts[name] = found
    return parts


def similarity(first: str, second: str) -> tuple[float, float]:
    """The cosine similarity of two texts' word counts, and the Jaccard of their word sets.

    A curly apostrophe counts as a straight one, so "management’s" is one word.

    Args:
        first: One text.
        second: The other.

    Returns:
        The cosine and the Jaccard similarity, each from 0 to 1.
    """
    a, b = (Counter(WORD.findall(t.lower().replace("’", "'"))) for t in (first, second))
    dot = sum(n * b[w] for w, n in a.items())
    norm = math.sqrt(sum(n * n for n in a.values()) * sum(n * n for n in b.values()))
    union = len(a.keys() | b.keys())
    return (dot / norm if norm else 0.0), (len(a.keys() & b.keys()) / union if union else 0.0)


def measures(now: dict[str, str], before: dict[str, str]) -> dict[str, float]:
    """A filing's similarity to the same form a year before, for each part both have.

    Args:
        now: The filing's parts (:func:`split`).
        before: The earlier filing's parts.

    Returns:
        ``cosine_<part>`` and ``jaccard_<part>``, and ``<part>_found``: 1 when the filing has
        the section, else 0.
    """
    out = {f"{part}_found": float(part in now) for part in PARTS[1:]}
    for part in PARTS:
        if part in now and part in before:
            out[f"cosine_{part}"], out[f"jaccard_{part}"] = similarity(now[part], before[part])
    return out


def _priors(filings: list[Filing], filing: Filing) -> list[Filing]:
    """Earlier filings of the same form accepted within :data:`YEAR` before ``filing``.

    Args:
        filings: The company's filings, in time order.
        filing: The filing to compare.

    Returns:
        Matching earlier filings, in the order of ``filings``.
    """
    when = datetime.fromisoformat(filing.accepted)
    return [f for f in filings if f.form == filing.form
            and YEAR[0] <= when - datetime.fromisoformat(f.accepted) <= YEAR[1]]  # fmt: skip


def year_before(filings: list[Filing], filing: Filing) -> Filing | None:
    """The latest filing of the same form, not an amendment, accepted about a year before.

    Args:
        filings: The company's filings.
        filing: The filing to compare.

    Returns:
        The earlier filing, or None.
    """
    found = _priors(filings, filing)
    return found[-1] if found else None


def path(root: Path, cik: int, accession: str) -> Path:
    """Where a filing's text is kept.

    Args:
        root: The store's root.
        cik: The company's CIK.
        accession: The filing's accession number.

    Returns:
        The file's path.

    Raises:
        ValueError: The accession number isn't in SEC form.
    """
    if not ACCESSION.fullmatch(accession):
        raise ValueError(f"{accession!r} is not an SEC accession number")
    return root / FOLDER / str(cik) / f"{accession}.json"


def read(root: Path, cik: int, filing: Filing, get: Get) -> dict[str, str]:
    """A filing's parts, from the Volume, or from EDGAR and then kept on the Volume.

    Args:
        root: The store's root.
        cik: The company's CIK.
        filing: The filing.
        get: Reads one URL of the SEC's, with its contact.

    Returns:
        The filing's parts (:func:`split`).

    Raises:
        ValueError: The filing's accession number or document name is not sound.
    """
    kept = path(root, cik, filing.accession)
    if kept.is_file():
        parts = json.loads(kept.read_text())["parts"]
        return cast("dict[str, str]", parts)  # pragma: no mutate, equivalent: a type's name
    if not DOCUMENT.fullmatch(filing.document):
        raise ValueError(f"{filing.document!r} is not a filing document")
    folder = filing.accession.replace("-", "")
    raw = get(FILING_URL.format(cik=cik, folder=folder, name=filing.document))
    parts = split(clean(raw), filing.form)
    # Whole, so that a pull that is stopped leaves no part of a file (#3624).
    write_atomic(kept, json.dumps({"accepted": filing.accepted, "form": filing.form,
                                   "parts": parts}))  # fmt: skip
    return parts


def readable(root: Path, cik: int, filings: list[Filing], get: Get) -> dict[str, dict[str, str]]:
    """Each filing's parts, by accession number, leaving out a filing whose document is gone.

    EDGAR's index lists some documents that its archive no longer serves. One such filing
    gives no text, so it is left out, as a filing with no primary document is (:func:`listed`).

    Args:
        root: The store's root.
        cik: The company's CIK.
        filings: The filings.
        get: Reads one URL of the SEC's, with its contact.

    Returns:
        The parts (:func:`read`) of each filing that could be read. Any error from EDGAR
        other than 404 Not Found is raised as it came.
    """
    out = {}
    progress = Progress(f"filings read for CIK {cik}", len(filings))  # one request each, at most
    for filing in filings:
        progress.step()
        try:
            out[filing.accession] = read(root, cik, filing, get)
        except urllib.error.HTTPError as error:
            if error.code != NOT_FOUND:
                raise
    return out


def _submissions(cik: int, get: Get, cutoff: datetime | None) -> list[dict[str, list[str]]]:
    """EDGAR's submissions pages for ``cik``, skipping archive pages too old for ``cutoff``.

    With ``cutoff``, any needed prior lies at most ``YEAR[1]`` earlier. One extra day covers
    the UTC/Eastern date boundary.

    Args:
        cik: The company's CIK.
        get: Reads one URL of the SEC's, with its contact.
        cutoff: Acceptance time of the latest stored bar, or None to read every page.

    Returns:
        The recent page followed by each needed archive page.

    Raises:
        ValueError: A submissions file's name is not sound.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages = [main["filings"]["recent"]]
    earliest = (cutoff - YEAR[1] - timedelta(days=1)).date().isoformat() if cutoff else None
    for entry in main["filings"].get("files", []):
        name = entry["name"]
        if not SUBMISSION.fullmatch(name):
            raise ValueError(f"{name!r} is not a submissions file")
        filing_to = entry.get("filingTo")
        if earliest is not None and filing_to and filing_to < earliest:
            continue
        pages.append(json.loads(get(SUBMISSIONS_URL.format(name=name))))
    return pages


def _needed(all_filings: list[Filing], cutoff: datetime, with_tone: bool) -> list[Filing]:
    """Filings whose text is needed to measure filings accepted after ``cutoff`` (#1478).

    Args:
        all_filings: Every listed filing in time order (:func:`listed`).
        cutoff: Acceptance time of the latest bar already in the store.
        with_tone: True when a tone dictionary is available, so a new measured filing without
            a year-before counterpart still produces a bar.

    Returns:
        The subset of ``all_filings`` to read, in time order.
    """
    wanted: set[str] = set()
    for filing in all_filings:
        if filing.form not in MEASURED or datetime.fromisoformat(filing.accepted) <= cutoff:
            continue
        priors = _priors(all_filings, filing)
        if priors or with_tone:
            wanted.add(filing.accession)
            wanted.update(f.accession for f in priors)
    return [f for f in all_filings if f.accession in wanted]


def bars(
    root: Path,
    cik: int,
    get: Get,
    dictionary: tone.Dictionary | None = None,
    since: str | None = None,
    opened: str = "",
) -> list[Bar]:
    """Keep each filing's text under ``root``, and give each 10-K's and 10-Q's measures.

    A filing already kept is read from ``root`` (:func:`read`), so a later call reads only the
    submissions index and the new filings. With ``since``, it reads only filings needed for
    10-Ks and 10-Qs accepted after ``since``. It returns only those new bars (#1478). When
    ``dictionary`` is given or cached (:func:`tone.cached_dictionary`), each 10-K and 10-Q bar
    also carries point-in-time tone (#927).

    Args:
        root: The store's root, which holds the filings' folder.
        cik: The company's CIK.
        get: Reads one URL of the SEC's, with its contact.
        dictionary: Optional Loughran–McDonald word lists. Defaults to the Volume cache if any.
        since: Acceptance time of the latest stored bar, or None to measure every filing.
        opened: The first acceptance date to read, YYYY-MM-DD, or "" for every filing. An
            earlier filing under the CIK is another company's, so no filing is compared with
            it (#4329).

    Returns:
        One bar at each measured filing's acceptance time.
    """
    cutoff = datetime.fromisoformat(since) if since is not None else None
    listing = listed(_submissions(cik, get, cutoff))
    # A time is after its own date as text, so ">" and ">=" give the same filings.
    all_filings = [f for f in listing if f.accepted >= opened]  # pragma: no mutate, equivalent
    words = dictionary or tone.cached_dictionary(root)
    to_read = all_filings if cutoff is None else _needed(all_filings, cutoff, words is not None)
    if not to_read:
        return []
    parts = readable(root, cik, to_read, get)
    filings = [f for f in to_read if f.accession in parts]  # those with a document
    # Score point-in-time tone across all cached 10-Ks and 10-Qs when a dictionary is available.
    tones = tone.score_filings(tone.corpus_documents(root), words) if words is not None else {}
    found_bars = []
    for filing in filings:
        if filing.form not in MEASURED:
            continue
        if cutoff is not None and datetime.fromisoformat(filing.accepted) <= cutoff:
            continue
        found: dict[str, float] = {}
        before = year_before(filings, filing)
        if before:
            found.update(measures(parts[filing.accession], parts[before.accession]))
        if words is not None:
            found.update(tones[f"{cik}/{filing.accession}"])
        if found:
            found_bars.append(Bar(filing.accepted, found))
    return found_bars


def pull(
    store: Store,
    cik: int,
    get: Get,
    now: datetime,
    dictionary: tone.Dictionary | None = None,
) -> tuple[int, int]:
    """Keep each filing's text on the Volume, and record each 10-K's and 10-Q's measures.

    Args:
        store: The store, whose root holds the filings' folder.
        cik: The company's CIK.
        get: Reads one URL of the SEC's, with its contact.
        now: The time of the pull.
        dictionary: Optional Loughran–McDonald word lists (:func:`bars`).

    Returns:
        The new and the revised values that the store recorded.
    """
    return store.record(Source(DATASET, str(cik)), bars(store.root, cik, get, dictionary), now)


def fetch(symbol: str, horizon: str, last: str | None, get: Get,
          root: Path | None = None, since: str = "") -> list[Bar]:  # fmt: skip
    """The tick's fetcher of a company's filing measures (#1254, #1478).

    When ``last`` is None, every measured filing's bar is returned. With ``last``, it reads
    only filings needed for 10-Ks and 10-Qs accepted after ``last``. A Volume-seeded cache then
    skips historical filings on EDGAR. A filing's text is kept under the store's root, so the
    tick passes it (``fetchers.ROOTED``).

    Args:
        symbol: The company's CIK, such as "320193".
        horizon: Unused: a filing has no horizon.
        last: Acceptance time of the latest stored bar, or None for all filings.
        get: Reads one URL of the SEC's, with its contact.
        root: The store's root, or None when the caller has no store.
        since: The first acceptance date to read, or "" for every filing. It is the first date
            of a windowed CIK (:func:`symbol_windows.windowed`).

    Returns:
        The bars (:func:`bars`).

    Raises:
        ValueError: No root was given, so the filings' text has nowhere to go.
    """
    del horizon  # a filing has no horizon
    if root is None:
        raise ValueError("no store root: sec-text keeps each filing's text in the store")
    return bars(root, int(symbol), get, since=last, opened=since)
