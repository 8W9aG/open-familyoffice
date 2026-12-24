"""Spinco size against its parent from Form 10 pro forma figures or prices (#880).

At Form 10 acceptance time, :func:`pro_forma_assets` reads the spinco's pro forma
``Total assets`` in USD.
:func:`parent_assets_as_of` reads the parent's latest ``us-gaap:Assets`` filed by that date
in EDGAR XBRL ``companyfacts``.
For pre-XBRL filings, it falls back to the parent's summary table in the same document.

When both companies' daily prices exist after the distribution, :func:`size_from_prices`
computes ``(ratio / distributed) * (P_spinco / P_parent)`` without share counts.
"""

from __future__ import annotations

import json
import math
import re
import urllib.error
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, date, datetime, timedelta
from itertools import islice
from typing import Any

from open_familyoffice.data.filings import spinoff_sections
from open_familyoffice.data.filings.spinoff_terms import DISTRIBUTION, terms
from open_familyoffice.spinoff.parent import (
    PARENT,
    parent_events,
    resolve_parent,
)
from open_familyoffice.store.store import Bar

Get = Callable[[str], bytes]  # Reads one SEC URL with the required contact header.

RELATIVE_SIZE = "relative size"  # Spinco size divided by parent size.
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
MAX_RELATIVE_SIZE = 1.5  # Guard against unit mismatches, such as thousands vs millions.
PRICE_WINDOW_DAYS = 45  # Max days after distribution to match spinco and parent prices.
MAX_ASSET_ROWS = 500  # the most Total assets rows to read: a real filing has far fewer
ROW_WINDOW = 200  # Lookahead chars after Total assets for the row's numbers.
SCALE_WINDOW = 3500  # Lookback chars before Total assets for table unit headers.
PF_SHEET_WINDOW = 2500  # Lookback chars for a pro forma balance sheet heading.
PF_WINDOW = 1800  # Lookback chars for a summary pro forma mention.
LIAB_WINDOW = 140  # Lookahead chars after Total assets for a Liabilities heading.

SCALES = {"thousands": 1e3, "millions": 1e6, "billions": 1e9}
SCALE_RE = re.compile(r"\(?(?:\$\s*)?in\s+(billions|millions|thousands)\b", re.I)
SHARE_UNIT = re.compile(r"\bshares?\s*\(?$", re.I)
PF_SHEET_RE = re.compile(r"pro forma[^.]{0,60}balance sheet", re.I)
LIABILITIES = re.compile(r"\bliabilities\b", re.I)
ASSETS_ROW = re.compile(r"\btotal assets\b", re.I)
NUM_TOKEN = re.compile(r"\$?\s*(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)")
NEXT_ROW = re.compile(
    r"\b(?:liabilities|long[- ]term\s+debt|total\s+debt|stockholders|shareholders|equity|"
    r"current\s+liabilities|total\s+assets\s+of)\b",
    re.I,
)


def _scale_before(before: str) -> float:
    """Detect the dollar unit multiplier preceding a balance sheet row.

    Args:
        before: Text immediately preceding ``Total assets``.

    Returns:
        Multiplier (``1e3``, ``1e6``, ``1e9``), or ``1.0`` when unstated.
    """
    scale = 1.0
    for match in SCALE_RE.finditer(before):
        # Ignore per-line share-count units such as "shares (in thousands)".
        if not SHARE_UNIT.search(before[max(0, match.start() - 12) : match.start()]):
            scale = SCALES[match.group(1).lower()]
    return scale


def _row_numbers(after: str) -> list[float]:
    """Parse numeric columns immediately following ``Total assets`` on one table row.

    Args:
        after: Text immediately after ``Total assets``.

    Returns:
        Floats on that row before the next financial-statement line label.
    """
    # Allow footnote markers like "(b)" or "(2)" and dot leaders before the first number.
    rest = re.sub(
        r"^[\s.:$–—-]{0,50}(?:\([a-z0-9]\))?[\s.:$–—-]{0,50}", "", after, count=1, flags=re.I
    )
    if not re.match(r"\$?\s*\d", rest):
        return []
    stop = NEXT_ROW.search(rest)
    row = rest[: stop.start()] if stop else rest[:100]
    return [float(n.replace(",", "")) for n in NUM_TOKEN.findall(row)]


def pro_forma_assets(words: str) -> tuple[float | None, float | None]:
    """Extract spinco pro forma total assets (and optional parent assets) in USD from a Form 10.

    >>> pro_forma_assets(
    ...     "Pro Forma Balance Sheet (in millions) Total assets $ 100 $ 120 Liabilities"
    ... )
    (120000000.0, None)

    Args:
        words: Plain text of the Form 10 or information statement.

    Returns:
        ``(spinco_assets_usd, parent_assets_usd)``. ``parent_assets_usd`` is populated only when
        a combined Form 10 / proxy statement presents a larger consolidated historical balance
        sheet before the spinco's pro forma table (for pre-XBRL filings).
    """
    pf_sheet: float | None = None
    pf_summary: float | None = None
    pre_pf_hist: float | None = None
    for match in islice(ASSETS_ROW.finditer(words), MAX_ASSET_ROWS):
        row = words[match.end() : match.end() + ROW_WINDOW]
        nums = _row_numbers(row)
        if not nums:
            continue
        before = words[max(0, match.start() - SCALE_WINDOW) : match.start()]
        scale = _scale_before(before)
        after = words[match.end() : match.end() + LIAB_WINDOW]
        is_pf_sheet = bool(PF_SHEET_RE.search(before[-PF_SHEET_WINDOW:])) and bool(
            LIABILITIES.search(after)
        )
        is_pf = is_pf_sheet or bool(re.search(r"pro forma", before[-PF_WINDOW:], re.I))
        if is_pf:
            if is_pf_sheet and len(nums) >= 2 and pf_sheet is None:
                # Horizontal pro forma balance sheet: Historical | Adjustments | Pro Forma.
                pf_sheet = nums[-1] * scale
            elif pf_summary is None:
                pf_summary = nums[0] * scale
        elif pf_sheet is None and pf_summary is None and pre_pf_hist is None:
            pre_pf_hist = nums[0] * scale
    spinco_usd = pf_sheet if pf_sheet is not None else pf_summary
    parent_usd = (
        pre_pf_hist
        if pre_pf_hist is not None and spinco_usd is not None and pre_pf_hist > spinco_usd
        else None
    )
    return spinco_usd, parent_usd


def parent_facts(
    parent_cik: int,
    get: Get,
    cache: dict[int, Mapping[str, Any] | None],
) -> Mapping[str, Any] | None:
    """Fetch and cache a parent's XBRL ``companyfacts`` JSON for point-in-time assets (#880).

    Args:
        parent_cik: The parent company's CIK.
        get: Reads one SEC URL.
        cache: Mutable per-pull cache keyed by parent CIK.

    Returns:
        Parsed ``companyfacts`` dict, or None when unavailable.
    """
    if parent_cik not in cache:
        try:
            cache[parent_cik] = json.loads(get(FACTS_URL.format(cik=parent_cik)))
        except (urllib.error.HTTPError, ValueError):
            cache[parent_cik] = None
    return cache[parent_cik]


def parent_assets_as_of(facts: Mapping[str, Any], as_of: date) -> float | None:
    """Latest parent consolidated USD ``Assets`` filed on or before ``as_of`` in XBRL facts.

    >>> doc = {"facts": {"us-gaap": {"Assets": {"units": {"USD": [
    ...     {"form": "10-Q", "end": "2024-09-27", "filed": "2024-10-31", "val": 24771000000}]}}}}}
    >>> parent_assets_as_of(doc, date(2025, 1, 27))
    24771000000.0

    Args:
        facts: Parsed JSON of EDGAR's ``companyfacts/CIK<cik>.json``.
        as_of: Acceptance date of the Form 10 (prevents look-ahead).

    Returns:
        Latest known positive parent assets in USD, or None when unavailable.
    """
    entries = (
        facts.get("facts", {}).get("us-gaap", {}).get("Assets", {}).get("units", {}).get("USD", [])
    )
    cutoff = as_of.isoformat()
    known = [
        (str(e.get("end", "")), str(e["filed"]), float(e["val"]))
        for e in entries
        if e.get("form") in ("10-K", "10-Q")
        and e.get("filed")
        and str(e["filed"]) <= cutoff
        and e.get("val")
        and float(e["val"]) > 0
    ]
    return max(known)[2] if known else None


def relative_size(spinco_usd: float | None, parent_usd: float | None) -> float | None:
    """Compute ``spinco / parent`` size ratio when both are positive and within bounds.

    >>> round(relative_size(15_171e6, 24_771e6), 4)
    0.6125

    Args:
        spinco_usd: Spinco's pro forma assets in USD.
        parent_usd: Parent's pre-spin consolidated assets in USD.

    Returns:
        ``spinco_usd / parent_usd`` when in ``(0, MAX_RELATIVE_SIZE]``, else None.
    """
    if spinco_usd is None or parent_usd is None or spinco_usd <= 0 or parent_usd <= 0:
        return None
    ratio = spinco_usd / parent_usd
    return ratio if ratio <= MAX_RELATIVE_SIZE else None


def form10_relative_size(
    words: str,
    as_of: date,
    parent_cik: int | None,
    get: Get,
    facts_cache: dict[int, Mapping[str, Any] | None],
) -> float | None:
    """Spinco pro forma relative size for one Form 10 at its acceptance date (#880).

    Args:
        words: Plain text of the Form 10 or information statement.
        as_of: Form 10 acceptance date (UTC).
        parent_cik: Resolved parent CIK, or None.
        get: Reads one SEC URL.
        facts_cache: Per-pull cache of parent XBRL ``companyfacts`` payloads.

    Returns:
        Spinco-to-parent asset ratio when available and within bounds, else None.
    """
    spinco_usd, doc_parent_usd = pro_forma_assets(words)
    if spinco_usd is None:
        return None
    facts = parent_facts(parent_cik, get, facts_cache) if parent_cik is not None else None
    parent_usd = (
        parent_assets_as_of(facts, as_of) if facts is not None else None
    ) or doc_parent_usd
    return relative_size(spinco_usd, parent_usd)


def size_from_prices(
    spinco_prices: Iterable[Bar],
    parent_prices: Iterable[Bar],
    distribution: float,
    ratio: float,
    distributed: float = 1.0,
) -> float | None:
    """Spinco market cap against parent market cap from prices and distribution terms (#880).

    In a pro rata spin-off, ``N_spinco = (ratio / distributed) * N_parent``.
    Share counts cancel out, leaving ``(ratio / distributed) * (P_spinco / P_parent)``.

    Args:
        spinco_prices: Spinco daily price bars (with ``Close``).
        parent_prices: Parent daily price bars (with ``Close``).
        distribution: Distribution date in seconds since 1970 (UTC).
        ratio: Spinco shares received per parent share.
        distributed: Fraction of spinco shares distributed (defaults to ``1.0``).

    Returns:
        Relative market value on the first shared day within :data:`PRICE_WINDOW_DAYS`.
        Returns None when no matching day exists or inputs are non-positive.

    Examples:
        >>> s = [Bar("2025-02-24", {"Close": 50.0})]
        >>> p = [Bar("2025-02-24", {"Close": 100.0})]
        >>> size_from_prices(s, p, 1740096000.0, 0.5)
        0.25
    """
    if ratio <= 0 or distributed <= 0:
        return None
    start = datetime.fromtimestamp(distribution, UTC).date()
    end = start + timedelta(days=PRICE_WINDOW_DAYS)
    parent_close = {
        datetime.fromisoformat(b.time).date(): b.values["Close"]
        for b in parent_prices
        if "Close" in b.values and b.values["Close"] > 0
    }
    for bar in sorted(spinco_prices, key=lambda b: b.time):
        if "Close" not in bar.values or bar.values["Close"] <= 0:
            continue
        day = datetime.fromisoformat(bar.time).date()
        if start <= day <= end and day in parent_close:
            return (ratio / distributed) * (bar.values["Close"] / parent_close[day])
    return None


def record_event(
    events: dict[datetime, dict[str, float]],
    when: str,
    start: date,
    values: dict[str, float],
) -> None:
    """Insert one dated spin-off bar at ``when`` (if ``>= start``), avoiding timestamp collisions.

    Args:
        events: Mutable mapping from UTC timestamp to bar values.
        when: ISO 8601 UTC acceptance time.
        start: Earliest date to keep.
        values: Bar field values.
    """
    moment = datetime.fromisoformat(when)
    if moment.date() < start:
        return
    while moment in events:
        moment = moment.replace(microsecond=moment.microsecond + 1)
    events[moment] = values


def check_finite(events: Mapping[datetime, Mapping[str, float]]) -> None:
    """Refuse a filer's events when one has a value that the store can't keep.

    Args:
        events: The filer's values by time.

    Raises:
        ValueError: A value is infinite or not a number, such as one with 400 digits.
    """
    if not all(math.isfinite(v) for values in events.values() for v in values.values()):
        raise ValueError("a value is not finite")


def add_spinco_events(
    cik: int,
    name: str,
    docs: list[tuple[str, str, str]],
    start: date,
    get: Get,
    lookup: tuple[dict[str, set[int]], dict[str, int]],
    facts_cache: dict[int, Mapping[str, Any] | None],
    events: dict[datetime, dict[str, float]],
    fields: tuple[str, str, str],
) -> None:
    """Emit Form 10 and parent 8-K bars for one confirmed spin-off (#803, #880).

    Args:
        cik: The spinco's CIK.
        name: The spinco's EDGAR company name.
        docs: Time-ordered ``(when, form, words)`` Form 10 filings.
        start: Earliest date to keep.
        get: Reads one SEC URL.
        lookup: ``(names, tickers)`` from ``spinoff.parent.load_lookup``.
        facts_cache: Per-pull parent XBRL facts cache.
        events: Mutable timestamp -> values map updated in place.
        fields: ``(spinco_field, registration_field, amendment_field)`` names.
    """
    spinco_key, reg_key, amd_key = fields
    names, tickers = lookup
    parent_cik: int | None = None
    latest_dist: float | None = None
    for n, (when, form, words) in enumerate(docs):
        kind = amd_key if n or form.endswith("/A") else reg_key
        stated = terms(words)
        latest_dist = stated.get(DISTRIBUTION, latest_dist)
        # Resolve the parent only from filings accepted by this time to avoid look-ahead.
        if parent_cik is None:
            parent_cik = resolve_parent(words, cik, names, tickers)
        values: dict[str, float] = {
            spinco_key: float(cik),
            kind: 1.0,
            **stated,
            **spinoff_sections.extract(words),
        }
        if parent_cik is not None:
            values[PARENT] = float(parent_cik)
        size = form10_relative_size(
            words, datetime.fromisoformat(when).date(), parent_cik, get, facts_cache
        )
        if size is not None:
            values[RELATIVE_SIZE] = size
        record_event(events, when, start, values)
    if parent_cik is None:
        return
    # Emit the parent's announcement and completion 8-Ks alongside the spinco's Form 10s.
    try:
        p_events = parent_events(parent_cik, name, [w for w, _, _ in docs], latest_dist, get)
    except (urllib.error.HTTPError, ValueError, OverflowError):
        return
    for when, kind, ev_terms in p_events:
        record_event(
            events,
            when,
            start,
            {spinco_key: float(cik), PARENT: float(parent_cik), kind: 1.0, **ev_terms},
        )
