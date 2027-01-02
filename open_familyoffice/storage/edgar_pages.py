"""An issuer's list of filings on EDGAR, and when each became public (#907, #3904).

:mod:`insiders` and ``insider_owners`` read an issuer's newest Form 4s through these pages. The
SEC's data sets don't hold those quarters yet. :func:`closings` finds the takeovers.
"""

from __future__ import annotations

import json
import urllib.error
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice.data.filings import spinoffs

Get = Callable[[str], bytes]  # reads one URL of the SEC's, with its contact
Quarter = tuple[int, int]
# The items of a target's 8-K when a takeover closes: the deal, the delisting and the new owner.
# A spin-off's 8-K can have the first and the last, but not the delisting.
CLOSING = frozenset({"2.01", "3.01", "5.01"})


def next_day(filed: str) -> float:
    """When a filing with no acceptance time is known: 00:00 UTC on the day after it.

    Args:
        filed: The filing date.

    Returns:
        The POSIX time.
    """
    return (datetime.fromisoformat(filed).replace(tzinfo=UTC) + timedelta(days=1)).timestamp()


def quarter_of(filed: str) -> Quarter:
    """The ``(year, quarter)`` of an ISO filing date string (YYYY-MM-DD).

    Args:
        filed: The filing date.

    Returns:
        ``(year, quarter)``.
    """
    return (int(filed[:4]), (int(filed[5:7]) - 1) // 3 + 1)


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


def accepted_at(filed: str, accepted: str) -> float:
    """When a Form 4 filing became public, in UTC seconds since 1970.

    Args:
        filed: The filing date (YYYY-MM-DD).
        accepted: The EDGAR acceptance timestamp, or empty to fall back to next-day midnight.

    Returns:
        The POSIX timestamp.
    """
    if accepted:
        return datetime.fromisoformat(accepted).timestamp()
    return next_day(filed)


def pages(cik: int, earliest: str, get: Get) -> list[dict[str, Any]]:
    """The EDGAR submission pages for ``cik`` that may hold filings on or after ``earliest``.

    Args:
        cik: The issuer's CIK.
        earliest: The earliest filing date needed (YYYY-MM-DD).
        get: Reads one URL of the SEC's.

    Returns:
        The ``recent`` block followed by any archive pages ending on or after ``earliest``.
    """
    try:
        payload = json.loads(get(spinoffs.SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return []
    filings = payload["filings"]
    return [filings["recent"], *older(filings, earliest, get)]


def older(filings: dict[str, Any], earliest: str, get: Get) -> list[dict[str, Any]]:
    """The archive pages that a submissions document names, back to ``earliest`` (#2762).

    Args:
        filings: The document's ``filings``.
        earliest: The earliest filing date needed (YYYY-MM-DD), or "" for every page.
        get: Reads one URL of the SEC's.

    Returns:
        The pages, the newest first.
    """
    pages = []
    for extra in filings.get("files", []):
        if extra["filingTo"] >= earliest:
            name = spinoffs.check_name(extra["name"], spinoffs.SUBMISSION, "submissions")
            pages.append(json.loads(get(spinoffs.SUBMISSIONS_URL.format(name=name))))
    return pages


def closings(pages: Sequence[dict[str, Any]]) -> list[str]:
    """The days that takeovers of an issuer closed, from its 8-Ks (:data:`CLOSING`).

    Args:
        pages: The issuer's EDGAR submission pages.

    Returns:
        The report dates, as YYYY-MM-DD.
    """
    return [day for page in pages
            for form, day, items in zip(page["form"], page["reportDate"], page["items"],
                                        strict=True)  # pragma: no mutate, equivalent: one length
            if form == "8-K" and day
            and {i.strip() for i in items.split(",")} >= CLOSING]  # fmt: skip
