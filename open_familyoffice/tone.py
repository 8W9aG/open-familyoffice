"""Filing tone by Loughran–McDonald word lists with point-in-time tf.idf (#927).

Reads the authors' Master Dictionary CSV at run time into the Volume, never into the repo.
It records the dictionary version and scores each filing and section on ``sec-text``.
Document frequencies count only filings known at each filing's acceptance time, so later
filings never alter earlier weights (``docs/literature/loughran-mcdonald-dictionaries.md``).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import urllib.request
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

from open_familyoffice.data.markets import web  # noqa: F401 (installs SameHostRedirects)

DICTIONARY_FOLDER = "dictionaries"  # Volume subfolder holding runtime word lists
DICTIONARY_FILE = "loughran-mcdonald.json"  # cached dictionary and version metadata
FILINGS_FOLDER = "filings"  # Volume subfolder holding cached filing text JSON files
MAX_BYTES = 50 * 1024 * 1024  # cap on the downloaded dictionary CSV (about 15 MB today)
MEASURED = ("10-K", "10-Q")  # forms scored for point-in-time document frequency
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")  # matches filings.WORD

# Canonical field name -> SRAF Master Dictionary CSV column (Fin-Neg first).
LISTS: dict[str, str] = {
    "negative": "Negative",
    "positive": "Positive",
    "uncertainty": "Uncertainty",
    "litigious": "Litigious",
    "strong_modal": "Strong_Modal",
    "weak_modal": "Weak_Modal",
}

Get = Callable[[str], bytes]


@dataclass(frozen=True)
class Dictionary:
    """Loughran–McDonald word lists with their recorded source version (#927).

    Attributes:
        version: Explicit version label or SHA-256 fingerprint of the source CSV.
        lists: Canonical list name mapped to lowercase word set.
        source: Source URL or path recorded when loaded, if any.
    """

    version: str
    lists: dict[str, frozenset[str]]
    source: str = ""


@dataclass(frozen=True)
class Document:
    """One filing's text parts at its SEC acceptance timestamp (#927).

    Attributes:
        doc_id: Unique filing identifier, such as ``<cik>/<accession>``.
        accepted: ISO 8601 acceptance timestamp in UTC.
        parts: Text by section name (``full``, ``risk``, ``mdna``).
    """

    doc_id: str
    accepted: str
    parts: Mapping[str, str]


def _words(body: str) -> Counter[str]:
    """Count lowercase word tokens in one text section.

    Args:
        body: Cleaned section text.

    Returns:
        Word frequencies, treating curly apostrophes as straight ones.
    """
    return Counter(WORD.findall(body.lower().replace("’", "'")))


def parse_dictionary(text: str, *, version: str | None = None, source: str = "") -> Dictionary:
    """Parse a Loughran–McDonald Master Dictionary CSV into word sets (#927).

    In SRAF's CSV, each list column holds the positive year a word was added. A 0 or negative
    year means the word is not in that list.

    Args:
        text: The CSV file text.
        version: Optional version label. Defaults to a SHA-256 prefix of ``text``.
        source: Optional source URL or path to record beside the version.

    Returns:
        The parsed dictionary with its recorded version.

    Raises:
        ValueError: The CSV header lacks ``Word`` or ``Negative``.
    """
    reader = csv.DictReader(io.StringIO(text))
    fields = set(reader.fieldnames or ())
    if "Word" not in fields or "Negative" not in fields:
        raise ValueError("Master Dictionary CSV must include 'Word' and 'Negative' columns")
    present = {name: col for name, col in LISTS.items() if col in fields}
    buckets: dict[str, set[str]] = {name: set() for name in present}
    for row in reader:
        word = (row.get("Word") or "").strip().lower()
        if not word:
            continue
        for name, col in present.items():
            raw = (row.get(col) or "").strip()
            if raw and int(raw) > 0:
                buckets[name].add(word)
    tag = version or f"sha256:{hashlib.sha256(text.encode()).hexdigest()[:16]}"
    return Dictionary(tag, {k: frozenset(v) for k, v in buckets.items()}, source)


def dictionary_path(root: Path) -> Path:
    """Return where the cached Master Dictionary lives on the Volume.

    Args:
        root: The store's root directory.

    Returns:
        Path to ``<root>/dictionaries/loughran-mcdonald.json``.
    """
    return root / DICTIONARY_FOLDER / DICTIONARY_FILE


def save_dictionary(root: Path, dictionary: Dictionary) -> Path:
    """Write a parsed dictionary and its version metadata to the Volume.

    Args:
        root: The store's root directory.
        dictionary: The parsed dictionary.

    Returns:
        The written file path.
    """
    target = dictionary_path(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": dictionary.version,
        "source": dictionary.source,
        "lists": {k: sorted(v) for k, v in dictionary.lists.items()},
    }
    target.write_text(json.dumps(payload))
    return target


def cached_dictionary(root: Path) -> Dictionary | None:
    """Read the cached Master Dictionary from the Volume, or None if absent.

    Args:
        root: The store's root directory.

    Returns:
        The cached dictionary, or None.
    """
    target = dictionary_path(root)
    if not target.is_file():
        return None
    data = json.loads(target.read_text())
    lists = {k: frozenset(v) for k, v in data["lists"].items()}
    return Dictionary(data["version"], lists, data["source"])


def _fetch(url: str) -> bytes:
    """Download an HTTPS dictionary CSV with a size limit.

    Args:
        url: HTTPS URL of the Master Dictionary CSV.

    Returns:
        Raw bytes of the CSV.

    Raises:
        ValueError: The URL is not HTTPS or exceeds :data:`MAX_BYTES`.
    """
    if not url.startswith("https://"):
        raise ValueError(f"dictionary URL must use https://: {url!r}")
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (https validated above)
        raw: bytes = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"dictionary CSV exceeds {MAX_BYTES} bytes")
    return raw


def load_dictionary(
    root: Path,
    *,
    url: str | None = None,
    get: Get | None = None,
    version: str | None = None,
) -> Dictionary:
    """Return the Volume's cached Master Dictionary, or download and cache it at run time.

    Args:
        root: The store's root directory.
        url: HTTPS URL to download when the Volume cache is missing.
        get: Optional download function taking ``url`` and returning CSV bytes.
        version: Optional explicit version label to record.

    Returns:
        The loaded dictionary.

    Raises:
        FileNotFoundError: No cached dictionary exists and no ``url`` was supplied.
    """
    cached = cached_dictionary(root)
    if cached is not None:
        return cached
    if url is None:
        raise FileNotFoundError(f"no cached dictionary at {dictionary_path(root)}; pass url")
    reader = _fetch if get is None else get
    raw = reader(url)
    text = raw.decode("utf-8-sig", errors="replace")  # pragma: no mutate (a codec's case)
    found = parse_dictionary(text, version=version, source=url)
    save_dictionary(root, found)
    return found


def _score_part(
    tf: Counter[str],
    df: Mapping[str, int],
    n_docs: int,
    part: str,
    dictionary: Dictionary,
) -> dict[str, float]:
    """Compute share and Loughran–McDonald (2011) Eq. (1) tf.idf for one filing part.

    Args:
        tf: Word counts in the section.
        df: Document frequencies across known filings for this section.
        n_docs: Total known filings containing this section at the acceptance time.
        part: Section name (``full``, ``risk``, or ``mdna``).
        dictionary: Word lists.

    Returns:
        Mapping of ``tone_<list>_share_<part>`` and ``tone_<list>_tfidf_<part>`` values.
    """
    total = sum(tf.values())
    if total == 0:
        out: dict[str, float] = {}
        for name in dictionary.lists:
            out[f"tone_{name}_share_{part}"] = 0.0
            out[f"tone_{name}_tfidf_{part}"] = 0.0
        return out
    norm = 1.0 + math.log(total / len(tf))
    out = {}
    for name, words in dictionary.lists.items():
        matched = [w for w in tf if w in words]
        out[f"tone_{name}_share_{part}"] = sum(tf[w] for w in matched) / total
        out[f"tone_{name}_tfidf_{part}"] = sum(
            ((1.0 + math.log(tf[w])) / norm) * math.log(n_docs / df[w]) for w in matched
        )
    return out


def score_filings(docs: Sequence[Document], dictionary: Dictionary) -> dict[str, dict[str, float]]:
    """Score filings in chronological order using strictly point-in-time tf.idf (#927).

    Document frequencies for each section count only filings accepted at or before the scored
    filing's acceptance timestamp. Adding later filings never alters an earlier filing's weights.

    Args:
        docs: Filings with acceptance timestamps and section texts.
        dictionary: Parsed Loughran–McDonald word lists.

    Returns:
        Mapping from ``doc_id`` to tone field values across every section present.
    """
    ordered = sorted(docs, key=lambda d: (d.accepted, d.doc_id))
    df: dict[str, Counter[str]] = {}
    counts: Counter[str] = Counter()
    scored: dict[str, dict[str, float]] = {}
    # Group by acceptance timestamp so ties share the same known corpus without order bias.
    for _, group in groupby(ordered, key=lambda d: d.accepted):
        batch = list(group)
        token_maps = [
            (doc, {part: _words(body) for part, body in doc.parts.items()}) for doc in batch
        ]
        for _, part_tfs in token_maps:
            for part, tf in part_tfs.items():
                counts[part] += 1
                df.setdefault(part, Counter()).update(tf.keys())
        for doc, part_tfs in token_maps:
            values: dict[str, float] = {}
            for part, tf in part_tfs.items():
                values.update(_score_part(tf, df[part], counts[part], part, dictionary))
            scored[doc.doc_id] = values
    return scored


def corpus_documents(root: Path) -> list[Document]:
    """Read all cached 10-K and 10-Q filings on the Volume for point-in-time df counts.

    Args:
        root: The store's root directory.

    Returns:
        Documents for every cached 10-K and 10-Q filing.
    """
    base = root / FILINGS_FOLDER
    if not base.is_dir():
        return []
    docs: list[Document] = []
    for cik_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        for item in sorted(cik_dir.glob("*.json")):
            data = json.loads(item.read_text())
            if data.get("form") in MEASURED:
                docs.append(
                    Document(f"{cik_dir.name}/{item.stem}", data["accepted"], data["parts"])
                )
    return docs
