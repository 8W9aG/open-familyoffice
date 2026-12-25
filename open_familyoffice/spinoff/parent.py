"""Parent CIK lookup and parent 8-K events for SEC EDGAR spin-offs (#880).

A spinco's Form 10 names its parent, often through an alias in the summary.
Looking up that name in EDGAR's historical index (:data:`CIK_LOOKUP_URL`) finds renamed and
delisted parents back to 1993.

Once the parent's CIK is known, :func:`parent_events` reads its Form 8-K filings in the
spin-off window.
It emits the announcement and completed distribution at their UTC acceptance times.
"""

from __future__ import annotations

import contextlib
import json
import re
import urllib.error
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

from open_familyoffice.data.filings.spinoff_terms import (
    ACCESSION,
    DOCUMENT,
    FILING_URL,
    SUBMISSION,
    SUBMISSIONS_URL,
    check_name,
    terms,
    text,
)

Get = Callable[[str], bytes]  # reads one URL of the SEC's, with its contact

# Bar fields added to ``sec-edgar/spin-offs`` (#880).
PARENT = "parent"  # Parent company's CIK.
ANNOUNCEMENT = "announcement"  # Parent's 8-K announcing the spin-off.
COMPLETED = "completed"  # Parent's 8-K reporting the completed distribution.

CIK_LOOKUP_URL = "https://www.sec.gov/Archives/edgar/cik-lookup-data.txt"
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"

# 8-K items (post-2004 dotted and pre-2004 single-digit) that report spin-offs.
ANNOUNCE_ITEMS = frozenset({"7.01", "8.01", "1.01", "5"})
COMPLETE_ITEMS = frozenset({"2.01", "8.01", "2", "5"})
LOOKBACK_DAYS = 1100  # Lookback before the first Form 10 for announcement 8-Ks.
LOOKAHEAD_DAYS = 180  # Lookahead after Form 10 or distribution date for completion 8-Ks.
MAX_8K_BYTES = 100_000  # Cap 8-K reads to summary text.
SCAN_CHARS = 80_000  # Prefix of a Form 10 scanned for parent names and aliases.

SUFFIXES = {
    "corporation": "corp",
    "incorporated": "inc",
    "company": "co",
    "limited": "ltd",
}
GENERIC_TOKENS = frozenset((
    "a", "an", "and", "co", "company", "companies", "corp", "corporation", "de",
    "enterprises", "group", "holding", "holdings", "inc", "incorporated", "international",
    "limited", "llc", "lp", "ltd", "new", "of", "old", "plc", "technologies", "the",
))  # fmt: skip
LEGAL_SUFFIX = (
    r"(?:Corporation|Corp\.?|Incorporated|Inc\.?|Company|Companies|Co\.?|"
    r"Limited|Ltd\.?|PLC|plc|LLC|L\.P\.)"
)
LEGAL_WORD = r"[A-Z][A-Za-z0-9&'’.\-]{0,40}"  # bounded, so a long run costs linear time
LEGAL_NAME = (
    r"(?:The\s+)?"
    + LEGAL_WORD
    + r"(?:(?:\s+(?:of|and|&|the)|,\s+(?=Inc|Ltd|LLC|L\.P\.|PLC|Corp|Co)|\s+"
    + LEGAL_WORD
    + r")){0,6}\s+"
    + LEGAL_SUFFIX
)
ALIAS_DEF = re.compile(
    r"\b(" + LEGAL_NAME + r")\s*\(\s*(?:referred to (?:herein )?as\s+)?[\"'“”]"
    r"([A-Za-z0-9][A-Za-z0-9&.,'’\- ]{0,29})[\"'“”]"
)
LEAD_NOISE = re.compile(
    r"^(?:(?:The\s+)?Annual\s+Meeting\s+of\s+|Meeting\s+of\s+|Board\s+of\s+Directors\s+of\s+|"
    r"Stockholders\s+of\s+|Shareholders\s+of\s+|Subsidiary\s+of\s+)+",
    re.I,
)
PARENT_PATTERNS = (
    re.compile(
        r"Dear\s+(?:Stockholders?\s+of\s+|Shareholders?\s+of\s+)?"
        r"([A-Z][A-Za-z0-9&.,'’\- ]{1,60}?)\s*(?:Stockholders?|Shareholders?)?:"
    ),
    re.compile(
        r"(?:indirect\s+)?wholly[- ]owned subsidiary of\s+(?:the\s+)?"
        r"([A-Z][A-Za-z0-9&.,'’\- ]{1,60}?)(?:\s*\(|[.,;])"
    ),
    re.compile(
        r"for (?:each|every)\s+[\w.-]{0,12}?\s*shares? of\s+"
        r"([A-Z][A-Za-z0-9&.,'’\- ]{1,50}?)\s+(?:common\s+stock|common\s+shares|ordinary\s+shares)",
        re.I,
    ),
    re.compile(
        r"holders of\s+([A-Z][A-Za-z0-9&.,'’\- ]{1,50}?)\s+"
        r"(?:common\s+stock|common\s+shares|ordinary\s+shares)",
        re.I,
    ),
    re.compile(r"distributed by\s+([A-Z][A-Za-z0-9&.,'’\- ]{1,50}?)\s+to\s+"),
    re.compile(
        r"Proxy Statement[^.]{0,60}?of\s+(?:The\s+)?([A-Z][A-Za-z0-9&.,'’\- ]{1,60}?)\s+"
        r"(?:included|dated)"
    ),
)
SPINOFF_8K = re.compile(
    r"spin[- ]?off|separat(?:e|ion)\s+into\s+two|previously\s+announced\s+separation|"
    r"(?:distribution\s+of|intends\s+to\s+distribute)\s+[^.]{0,80}?common\s+stock|"
    r"distributed\s+to\s+the\s+holders",
    re.I,
)
COMPLETE_8K = re.compile(
    r"(?:completed|consummated)\s+the\s+(?:previously\s+announced\s+)?"
    r"(?:spin[- ]?off|separation|distribution)|"
    r"\bdistributed\s+to\s+(?:the\s+)?holders\b|"
    r"is\s+now\s+an\s+independent\s+public\s+company",
    re.I,
)
ANNOUNCE_8K = re.compile(
    r"announced\s+(?:plans?|its\s+plan|its\s+intention|that\s+its\s+board)|"
    r"authorized\s+management\s+to\s+pursue\s+a\s+plan|"
    r"intends\s+to\s+distribute|"
    r"board\s+of\s+directors[^.]{0,80}?approved\s+the\s+(?:spin[- ]?off|separation|distribution)",
    re.I,
)


def normalize_name(name: str) -> str:
    """Normalize a company name to match EDGAR's historical CIK lookup entries.

    >>> normalize_name("The Promus Companies Incorporated")
    'promus companies inc'
    >>> normalize_name("Hewlett-Packard Company")
    'hewlett packard co'

    Args:
        name: Raw company name from a filing or EDGAR list.

    Returns:
        Lowercase ASCII words with punctuation stripped, leading ``the`` dropped and legal
        suffixes standardized.
    """
    words = re.sub(r"[^a-z0-9]+", " ", name.lower()).split()
    if words and words[0] == "the":
        words = words[1:]
    return " ".join(SUFFIXES.get(word, word) for word in words)


def parse_cik_lookup(raw: bytes) -> dict[str, set[int]]:
    """Parse EDGAR's ``cik-lookup-data.txt`` into normalized name -> CIKs.

    >>> parse_cik_lookup(b"WESTERN DIGITAL CORP:0000106040:\\n")
    {'western digital corp': {106040}}

    Args:
        raw: Bytes of ``cik-lookup-data.txt`` (colon-delimited ``NAME:CIK:`` lines).

    Returns:
        Mapping from :func:`normalize_name` to the set of matching integer CIKs.
    """
    index: dict[str, set[int]] = {}
    for line in raw.decode("latin-1").splitlines():  # pragma: no mutate, equivalent: codec case
        parts = line.rsplit(":", 2)
        if len(parts) == 3 and parts[1].isdigit():
            key = normalize_name(parts[0])
            if key:
                index.setdefault(key, set()).add(int(parts[1]))
    return index


def parse_tickers(raw: bytes) -> dict[str, int]:
    """Parse EDGAR's ``company_tickers.json`` into uppercase ticker -> CIK.

    >>> parse_tickers(b'{"0": {"cik_str": 106040, "ticker": "WDC", "title": "WD"}}')
    {'WDC': 106040}

    Args:
        raw: Bytes of ``company_tickers.json``.

    Returns:
        Mapping from uppercase ticker symbol to integer CIK.
    """
    payload = json.loads(raw)
    return {
        str(row["ticker"]).upper(): int(row["cik_str"])
        for row in payload.values()
        if row.get("ticker") and row.get("cik_str") is not None
    }


def load_lookup(get: Get) -> tuple[dict[str, set[int]], dict[str, int]]:
    """Fetch EDGAR's historical name list and current ticker map once per pull (#880).

    Args:
        get: Reads one SEC URL.

    Returns:
        ``(names_by_normalized, ciks_by_ticker)``, each empty on fetch/parse error.
    """
    names: dict[str, set[int]] = {}
    tickers: dict[str, int] = {}
    with contextlib.suppress(urllib.error.HTTPError, ValueError):
        names = parse_cik_lookup(get(CIK_LOOKUP_URL))
    with contextlib.suppress(urllib.error.HTTPError, ValueError):
        tickers = parse_tickers(get(TICKERS_URL))
    return names, tickers


def _aliases(words: str) -> dict[str, str]:
    """Extract ``Legal Name ("Alias")`` definitions from the summary of a Form 10.

    Args:
        words: Plain text of the Form 10 or information statement.

    Returns:
        Mapping from short alias to cleaned full legal name.
    """
    found: dict[str, str] = {}
    for match in ALIAS_DEF.finditer(words[:SCAN_CHARS]):
        full = LEAD_NOISE.sub("", match.group(1).strip()).strip()
        short = match.group(2).strip()
        found.setdefault(short, full)
    return found


def parent_candidates(words: str) -> list[str]:
    """Extract ordered candidate parent names from a Form 10's text.

    >>> parent_candidates('Dear Western Digital Corporation Stockholder: ("WDC")')
    ['Western Digital Corporation']

    Args:
        words: Plain text of the Form 10 or information statement.

    Returns:
        Deduplicated candidate parent names, with aliases expanded first.
    """
    head = words[:SCAN_CHARS]
    aliases = _aliases(head)
    out: list[str] = []
    seen: set[str] = set()
    for pattern in PARENT_PATTERNS:
        for match in pattern.finditer(head):
            raw = match.group(1).strip().rstrip(",.")
            for cand in (aliases.get(raw), raw):
                if cand and cand not in seen:
                    seen.add(cand)
                    out.append(cand)
    return out


def resolve_parent(
    words: str,
    spinco_cik: int,
    names: Mapping[str, set[int]],
    tickers: Mapping[str, int] | None = None,
) -> int | None:
    """Resolve a spinco's parent CIK from its Form 10 text and EDGAR lookup tables.

    >>> resolve_parent("Dear Western Digital Corporation Stockholder:", 2023554,
    ...                {"western digital corp": {106040}})
    106040

    Args:
        words: Plain text of the Form 10 or information statement.
        spinco_cik: The spinco's own CIK, excluded from matches.
        names: Normalized company name -> CIKs from :func:`parse_cik_lookup`.
        tickers: Optional uppercase ticker -> CIK fallback from :func:`parse_tickers`.

    Returns:
        The parent's integer CIK, or None when no candidate matches.
    """
    cands = parent_candidates(words)
    ticker_ciks = set(tickers.values()) if tickers else set()
    for cand in cands:
        matches = names.get(normalize_name(cand), set()) - {spinco_cik}
        if len(matches) == 1:
            return next(iter(matches))
        if matches:
            active = matches & ticker_ciks
            return min(active) if active else min(matches)
    if tickers:
        for cand in cands:
            cik = tickers.get(cand.upper())
            if cik and cik != spinco_cik:
                return cik
    return None


def _spinco_tokens(name: str) -> tuple[str, ...]:
    """Distinctive lowercase tokens of a spinco's name for matching parent 8-Ks.

    Args:
        name: The spinco's EDGAR company name.

    Returns:
        Tuple of non-generic tokens with at least 3 characters.
    """
    tokens = re.findall(r"[a-z0-9]+", name.lower())
    return tuple(t for t in tokens if len(t) >= 3 and t not in GENERIC_TOKENS)


def _parent_pages(parent_cik: int, start: date, end: date, get: Get) -> list[dict[str, Any]]:
    """Read a parent's EDGAR submissions pages overlapping ``[start, end]``.

    Args:
        parent_cik: The parent company's CIK.
        start: Inclusive start of the spin-off window.
        end: Inclusive end of the spin-off window.
        get: Reads one SEC URL.

    Returns:
        The ``recent`` block followed by any archive pages overlapping ``[start, end]``.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{parent_cik:010d}.json")))
    pages = [main["filings"]["recent"]]
    s_iso, e_iso = start.isoformat(), end.isoformat()
    for extra in main["filings"].get("files", []):
        if extra.get("filingTo", "9999") >= s_iso and extra.get("filingFrom", "0000") <= e_iso:
            name = check_name(extra["name"], SUBMISSION, "submissions")
            pages.append(json.loads(get(SUBMISSIONS_URL.format(name=name))))
    return pages


def _eight_ks(
    pages: list[dict[str, Any]],
    start: date,
    end: date,
) -> list[tuple[str, str, str, frozenset[str]]]:
    """Filter a parent's 8-K filings in ``[start, end]`` carrying spin-off items.

    Args:
        pages: Submissions pages from :func:`_parent_pages`.
        start: Inclusive start date.
        end: Inclusive end date.

    Returns:
        Sorted list of ``(accepted_iso_utc, accession, primary_document, items)``.
    """
    wanted = ANNOUNCE_ITEMS | COMPLETE_ITEMS
    found: list[tuple[str, str, str, frozenset[str]]] = []
    for page in pages:
        items_col = page.get("items") or [""] * len(page["form"])
        for n, form in enumerate(page["form"]):
            accepted = page["acceptanceDateTime"][n]
            if form != "8-K" or not accepted:
                continue
            raw_items = items_col[n]
            parsed = (
                frozenset(raw_items)
                if isinstance(raw_items, list)
                else frozenset(i.strip() for i in str(raw_items).split(",") if i.strip())
            )
            if not (parsed & wanted):
                continue
            when = datetime.fromisoformat(accepted).astimezone(UTC)
            if start <= when.date() <= end:
                found.append((when.isoformat(), page["accessionNumber"][n],
                              page["primaryDocument"][n], parsed))  # fmt: skip
    return sorted(found)


def _read_8k(parent_cik: int, accession: str, primary: str, get: Get) -> str:
    """Read a parent 8-K's primary document (or full submission when unnamed).

    Args:
        parent_cik: The parent company's CIK.
        accession: The 8-K accession number.
        primary: Primary document filename, or empty string for pre-2001 filings.
        get: Reads one SEC URL.

    Returns:
        Cleaned plain text of the 8-K, capped at :data:`MAX_8K_BYTES`.
    """
    folder = check_name(accession, ACCESSION, "accession").replace("-", "")
    name = check_name(primary, DOCUMENT, "document") if primary else f"{accession}.txt"
    return text(get(FILING_URL.format(cik=parent_cik, folder=folder, name=name)), MAX_8K_BYTES)


def _classify_8k(words: str, items: frozenset[str]) -> str | None:
    """Classify a spin-off-related parent 8-K as announcement or completed distribution.

    Args:
        words: Plain text of the 8-K.
        items: 8-K item codes reported in EDGAR metadata.

    Returns:
        :data:`COMPLETED`, :data:`ANNOUNCEMENT`, or None when unrelated.
    """
    if not SPINOFF_8K.search(words):
        return None
    if (items & COMPLETE_ITEMS) and COMPLETE_8K.search(words):
        return COMPLETED
    if (items & ANNOUNCE_ITEMS) and ANNOUNCE_8K.search(words):
        return ANNOUNCEMENT
    return None


def _pick_parent_events(
    candidates: list[tuple[str, str, bool, dict[str, float]]],
    first_f10: date,
    distribution: float | None,
) -> list[tuple[str, str, dict[str, float]]]:
    """Select at most one announcement and one completed 8-K from classified candidates.

    Args:
        candidates: Time-ordered ``(accepted_iso, kind, mentions_spinco, stated_terms)``.
        first_f10: Date of the spinco's first Form 10 filing.
        distribution: Optional distribution date (POSIX UTC) from the Form 10.

    Returns:
        Selected ``(accepted_iso, kind, stated_terms)`` events in time order.
    """
    min_done = (
        min(first_f10, datetime.fromtimestamp(distribution, UTC).date() - timedelta(days=7))
        if distribution is not None
        else first_f10
    )
    done_pool = [c for c in candidates if c[1] == COMPLETED
                 and datetime.fromisoformat(c[0]).date() >= min_done]  # fmt: skip
    done_named = [c for c in done_pool if c[2]]
    completed = (done_named or done_pool)[0] if (done_named or done_pool) else None

    cutoff = completed[0] if completed else None
    ann_pool = [c for c in candidates if c[1] == ANNOUNCEMENT
                and (cutoff is None or c[0] < cutoff)]  # fmt: skip
    ann_named = [c for c in ann_pool if c[2]]
    announced = (ann_named or ann_pool)[0] if (ann_named or ann_pool) else None

    out = [(ev[0], ev[1], ev[3]) for ev in (announced, completed) if ev is not None]
    return sorted(out)


def parent_events(
    parent_cik: int,
    spinco_name: str,
    form10_times: list[str],
    distribution: float | None,
    get: Get,
) -> list[tuple[str, str, dict[str, float]]]:
    """Find a parent's announcement and completed distribution 8-Ks for one spin-off.

    Args:
        parent_cik: The parent company's CIK.
        spinco_name: The spinco's EDGAR company name (for disambiguating multi-spin parents).
        form10_times: ISO acceptance times of the spinco's Form 10 filings, in time order.
        distribution: Latest distribution date (POSIX UTC) from the Form 10s, or None.
        get: Reads one SEC URL.

    Returns:
        List of ``(accepted_iso, kind, terms_dict)`` for the parent's announcement and/or
        completed distribution 8-K, in time order.
    """
    if not form10_times:
        return []
    first_f10 = datetime.fromisoformat(form10_times[0]).date()
    last_f10 = datetime.fromisoformat(form10_times[-1]).date()
    anchor_end = (
        max(last_f10, datetime.fromtimestamp(distribution, UTC).date())
        if distribution is not None
        else last_f10
    )
    # Span the announcement lookback before the first Form 10 and completion after distribution.
    start = first_f10 - timedelta(days=LOOKBACK_DAYS)
    end = anchor_end + timedelta(days=LOOKAHEAD_DAYS)
    pages = _parent_pages(parent_cik, start, end, get)
    tokens = _spinco_tokens(spinco_name)
    classified: list[tuple[str, str, bool, dict[str, float]]] = []
    for accepted, accession, primary, items in _eight_ks(pages, start, end):
        try:
            words = _read_8k(parent_cik, accession, primary, get)
        except (urllib.error.HTTPError, ValueError):
            continue
        kind = _classify_8k(words, items)
        if kind is None:
            continue
        # Track whether the 8-K names this spinco so multi-spin parents pick the right match.
        low = words.lower()
        named = bool(tokens) and any(tok in low for tok in tokens)
        classified.append((accepted, kind, named, terms(words)))
    return _pick_parent_events(classified, first_f10, distribution)
