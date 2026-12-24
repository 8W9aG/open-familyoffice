"""Form 10 text cleaning and spin-off term extraction (#803, #996)."""

from __future__ import annotations

import html
import re
from datetime import UTC, datetime

SUBMISSIONS_URL = "https://data.sec.gov/submissions/{name}"
FILING_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/{name}"
ACCESSION = re.compile(r"\d{10}-\d{2}-\d{6}")
DOCUMENT = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*(?:/[A-Za-z0-9_-][A-Za-z0-9._-]*)*")
SUBMISSION = re.compile(r"[A-Za-z0-9_-]+\.json")

RATIO = "ratio"  # spinco shares for each parent share
RECORD = "record date"  # the distribution's record date, in seconds since 1970 (UTC)
DISTRIBUTION = "distribution date"  # the distribution's date, in seconds since 1970 (UTC)
DISTRIBUTED = "distributed"  # the share of the spinco's stock that the parent distributes

UUENCODE = b"\nbegin 644 "  # start of uuencoded binary attachments in SGML .txt submissions
TAG = re.compile(r"<[^<>]{1,500}>")  # bounded tag regex: linear time on unclosed '<'
SPACE = re.compile(r"\s+")

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")  # fmt: skip
DATE = r"((?:" + "|".join(MONTHS) + r") \d{1,2}, \d{4})"
WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}  # fmt: skip
PARTS = {"half": 2, "halves": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4,
         "fourth": 4, "fourths": 4, "fifth": 5, "fifths": 5, "sixth": 6, "sixths": 6,
         "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "tenths": 10}  # fmt: skip
SHARES = (
    r"(?:[^.]|\.\d){0,120}?common stock(?:[^.]|\.\d){0,100}?for (?:each|every) "
    r"(?P<b>[\w.-]{0,12}?)\s*shares? of"
)
RATIO_TEXT = (
    re.compile(
        r"(?:received?|dividend of) (?P<a>[\w\s().,/-]{0,40}?)\s*shares? of " + SHARES,
        re.I,
    ),
    re.compile(r"of (?P<a>[\w\s().,/-]{0,40}?)\s*shares? of " + SHARES, re.I),
)
RECORD_TEXT = (
    re.compile(DATE + r",? (?:\(the [\"“]record date[\"”]\)|the record date)", re.I),
    re.compile(
        r"record date (?:for the distribution )?(?:is|will be|of) (?:approximately |on )?" + DATE,
        re.I,
    ),
)
DISTRIBUTION_TEXT = (
    re.compile(
        r"on (?:or about )?"
        + DATE
        + r",? (?:\(the [\"“]distribution date[\"”]\)|the distribution date)",
        re.I,
    ),
    re.compile(
        r"distribution (?:of our common stock )?(?:is expected to|will) (?:occur|take "
        r"place|be made|be effected) on (?:or about )?" + DATE,
        re.I,
    ),
    re.compile(r"distribution date (?:is|will be) (?:on or about )?" + DATE, re.I),
    re.compile(r"distributed by [^.]{1,60}? to you on (?:or about )?" + DATE, re.I),
    re.compile(
        r"\bon " + DATE + r", (?:[^.]|\b(?:Inc|Co|Corp|Ltd)\.){1,160}?\b"
        r"(?:distributed to (?:the )?holders"
        r"|completed the (?:previously announced )?(?:spin[- ]?off|separation|distribution))\b",
        re.I,
    ),
)
PERCENT_TEXT = re.compile(
    r"distribution of (?:approximately )?(\d+(?:\.\d+)?)% of the "
    r"(?:issued and )?(?:outstanding )?(?:shares|common)",
    re.I,
)
ALL_TEXT = re.compile(
    r"(?:distribute(?:d)? [^.]{0,160}?all|distribute 100%) of the "
    r"(?:issued and )?(?:outstanding )?(?:shares|common stock)"
    r"|distribution of (?:all of )?the (?:issued and )?outstanding (?:shares|common stock)",
    re.I,
)
SPIN_OFF = re.compile(r"spin[- ]?off", re.I)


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
        below = int(fraction.group(2))
        return int(fraction.group(1)) / below if below else None
    if not words:
        return 1.0
    if re.fullmatch(r"\d+(?:\.\d+)?", words):
        return float(words)
    part = re.match(r"(\w+)[- ](\w+)", words)
    if part and part.group(1) in WORDS and part.group(2) in PARTS:
        return WORDS[part.group(1)] / PARTS[part.group(2)]
    return float(WORDS[words]) if words in WORDS else None


def _seconds(day: str) -> float | None:
    """A date such as "February 12, 2025", at 00:00 UTC, in seconds since 1970.

    Args:
        day: The date, with the month's full name.

    Returns:
        The time, or None when the calendar has no such day, such as "February 30, 2025".
    """
    try:
        return datetime.strptime(day, "%B %d, %Y").replace(tzinfo=UTC).timestamp()
    except ValueError:
        return None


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
    for pattern in RATIO_TEXT:
        ratio = pattern.search(words)
        mine, theirs = (_number(ratio["a"]), _number(ratio["b"])) if ratio else (None, None)
        if mine and theirs:
            found[RATIO] = mine / theirs
            break
    for name, patterns in ((RECORD, RECORD_TEXT), (DISTRIBUTION, DISTRIBUTION_TEXT)):
        stated = [m for m in (p.search(words) for p in patterns) if m]
        when = _seconds(min(stated, key=lambda m: m.start()).group(1)) if stated else None
        if when is not None:
            found[name] = when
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
