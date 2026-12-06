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

from open_familyoffice import tone
from open_familyoffice.spinoffs import FILING_URL, SUBMISSIONS_URL, Get, text
from open_familyoffice.store import Bar, Store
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
    best = ""  # pragma: no mutate, equivalent: any short start is under min_words
    for head in re.finditer(start, words, re.I):
        stop = re.compile(end, re.I).search(words, head.end())
        span = words[head.start() : stop.start() if stop else len(words)]
        best = max(best, span, key=len)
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


def year_before(filings: list[Filing], filing: Filing) -> Filing | None:
    """The latest filing of the same form, not an amendment, accepted about a year before.

    Args:
        filings: The company's filings.
        filing: The filing to compare.

    Returns:
        The earlier filing, or None.
    """
    when = datetime.fromisoformat(filing.accepted)
    found = [f for f in filings if f.form == filing.form
             and YEAR[0] <= when - datetime.fromisoformat(f.accepted) <= YEAR[1]]  # fmt: skip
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
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(json.dumps({"accepted": filing.accepted, "form": filing.form,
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


def bars(root: Path, cik: int, get: Get, dictionary: tone.Dictionary | None = None) -> list[Bar]:
    """Keep each filing's text under ``root``, and give each 10-K's and 10-Q's measures.

    A filing already kept is read from ``root`` (:func:`read`), so a later call reads only the
    submissions index and the new filings. When ``dictionary`` is given or cached
    (:func:`tone.cached_dictionary`), each 10-K and 10-Q bar also carries point-in-time tone
    (#927).

    Args:
        root: The store's root, which holds the filings' folder.
        cik: The company's CIK.
        get: Reads one URL of the SEC's, with its contact.
        dictionary: Optional Loughran–McDonald word lists. Defaults to the Volume cache if any.

    Returns:
        One bar at each measured filing's acceptance time.

    Raises:
        ValueError: A submissions file's name is not sound.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages = [main["filings"]["recent"]]
    for entry in main["filings"].get("files", []):
        name = entry["name"]
        if not SUBMISSION.fullmatch(name):
            raise ValueError(f"{name!r} is not a submissions file")
        pages.append(json.loads(get(SUBMISSIONS_URL.format(name=name))))
    parts = readable(root, cik, listed(pages), get)
    filings = [f for f in listed(pages) if f.accession in parts]  # those with a document
    # Score point-in-time tone across all cached 10-Ks and 10-Qs when a dictionary is available.
    words = dictionary or tone.cached_dictionary(root)
    tones = tone.score_filings(tone.corpus_documents(root), words) if words is not None else {}
    found_bars = []
    for filing in filings:
        if filing.form not in MEASURED:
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
          root: Path | None = None) -> list[Bar]:  # fmt: skip
    """The tick's fetcher of a company's filing measures (#1254).

    Each pull gives every measured filing's bar, and the store records the new ones. A
    filing's text is kept under the store's root, so the tick passes it
    (``fetchers.ROOTED``).

    Args:
        symbol: The company's CIK, such as "320193".
        horizon: Unused: a filing has no horizon.
        last: Unused: a pull after the first reads only the new filings' documents.
        get: Reads one URL of the SEC's, with its contact.
        root: The store's root, or None when the caller has no store.

    Returns:
        The bars (:func:`bars`).

    Raises:
        ValueError: No root was given, so the filings' text has nowhere to go.
    """
    del horizon, last  # a filing has no horizon, and kept filings aren't read again
    if root is None:
        raise ValueError("no store root: sec-text keeps each filing's text in the store")
    return bars(root, int(symbol), get)
