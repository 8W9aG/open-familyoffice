"""Rights offerings from SEC EDGAR, as dated events: each final prospectus and its terms (#4813).

In a rights offering, an issuer gives its holders the right to buy new shares at a set price for
a few weeks. Its final prospectus is a 424B form, or a 497 form for a fund. One search wording
misses offers, because issuers name the same parts of an offer in different ways. So the search
uses each of :data:`QUERIES`, and the text of each filing found is read.

Each prospectus of an offer is a bar at its acceptance time. It holds the issuer's CIK, and the
rights' record date and expiry date. It also holds the subscription price in dollars, where the
text states it. A strategy sees only what was filed by its time. A later prospectus of the same
offer, such as one that extends it, is another bar.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.filings.spinoff_terms import (
    ACCESSION,
    DOCUMENT,
    FILING_URL,
    SUBMISSION,
    SUBMISSIONS_URL,
    check_name,
    text,
)
from open_familyoffice.data.filings.spinoffs import Get
from open_familyoffice.data.markets import web
from open_familyoffice.spinoff.size import check_finite, record_event
from open_familyoffice.store.store import Bar

SYMBOL = "rights-offerings"  # the series of ``sec-edgar`` that this module reads
FIRST = date(2003, 1, 1)  # the first day that the study of #4487 searched
FUND_FORM = "497"  # a fund's final prospectus
FORMS = (FUND_FORM, "424B1", "424B2", "424B3", "424B4", "424B5")
QUERIES = (
    '"rights offering" "subscription price" "over-subscription privilege"',
    '"rights offering" "additional subscription"',
    '"rights offering" "expiration date" "primary subscription"',
    '"rights offering" "subscription agent"',
    '"basic subscription right"',
    '"non-transferable rights" "subscription price" "closed-end"',
    '"transferable rights" "subscription price" "closed-end"',
    '"non-transferable subscription rights"',
    '"transferable subscription rights"',
)
# The search answers about one request in four with a server error, and the next one well.
SEARCH_TRIES, SEARCH_WAIT = 10, 0.5
MAX_DOC_BYTES = 1_500_000  # a prospectus states its terms at its start
MAX_WORDS = 200_000  # how much of the text to read, in characters
EXPIRES_WITHIN = 90  # days from the filing to the expiry, at most
RECORD_BEFORE, RECORD_AFTER = 30, 30  # days from the record date to the filing, and back, at most
MENTIONS = 15  # how often a company's prospectus names the offering, at least
BEFORE, AFTER = 160, 80  # characters around a date that say what it is

FILER = "filer"  # the field of the issuer's CIK
FUND = "fund"  # the field of a fund's offer: 1 for a fund, 0 for another company
RECORD = "record"  # the field of the record date, in seconds since 1970
EXPIRY = "expiry"  # the field of the rights' expiry date, in seconds since 1970
PRICE = "price"  # the field of the subscription price, in dollars a share

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December")  # fmt: skip
DAY = re.compile(rf"(?:{'|'.join(MONTHS)}) \d{{1,2}}, 20\d\d")
EXPIRES = re.compile(r"expir")
OFFERED = re.compile(r"right|offer|subscri")
RECORDED = re.compile(r"record")
CLOSED_END = re.compile(r"closed-end (?:\w+ ){0,2}investment company", re.I)  # also a BDC's words
NAMED = re.compile(r"rights? offering", re.I)
# The last digit of a number is enough: a long number is then read once.
RATIO = re.compile(r"(?:one|\d) .{0,40}for (?:each|every) .{0,40}rights", re.I)
PRICED = re.compile(r"(?:subscription price (?:of|is|equal to|will be)[^.]{0,25}"
                    r"|(?:purchase|subscribe for)[^.]{0,120}(?:at|for) a "
                    r"(?:subscription |purchase |exercise )?price of )\$ ?(\d+(?:\.\d+)?)",
                    re.I)  # fmt: skip


def _day(words: str) -> date | None:
    """The day that a date's words name.

    Args:
        words: A date such as "February 12, 2025".

    Returns:
        The day, or None when the calendar has no such day.
    """
    try:
        day = datetime.strptime(words, "%B %d, %Y")
        return day.replace(tzinfo=UTC).date()  # pragma: no mutate, equivalent: only the day counts
    except ValueError:
        return None


def _seconds(day: date) -> float:
    """A day's start in seconds, for a bar's field.

    Args:
        day: The day.

    Returns:
        The seconds from 1970 to 00:00 UTC on that day.
    """
    return datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp()


def terms(words: str, filed: date, form: str) -> dict[str, float]:
    """The record date, the expiry date and the price that a prospectus states.

    A prospectus names each date many times, and other dates too. So a date counts as the expiry
    when the words around it say so, and the most frequent one is taken. The record date is found
    the same way. A prospectus of a shelf, which describes a future offer, has no such dates.

    Args:
        words: The filing's text, from :func:`spinoff_terms.text`.
        filed: The day of the filing.
        form: The filing's form. Recent funds also file 424B forms, so the text decides those.

    Returns:
        :data:`FUND`, :data:`RECORD` and :data:`EXPIRY`, and :data:`PRICE` when it is stated in
        dollars. Empty when the text isn't the prospectus of an offer with stated terms.
    """
    words = words[:MAX_WORDS]
    expiries: Counter[date] = Counter()
    records: Counter[date] = Counter()
    for found in DAY.finditer(words):
        day = _day(found.group())
        if day is None:
            continue
        around = (words[max(0, found.start() - BEFORE) : found.start()]
                  + words[found.end() : found.end() + AFTER]).lower()  # fmt: skip
        ahead = (day - filed).days
        if 0 <= ahead <= EXPIRES_WITHIN and EXPIRES.search(around) and OFFERED.search(around):
            expiries.update([day])
        if -RECORD_BEFORE <= ahead <= RECORD_AFTER and RECORDED.search(around):
            records.update([day])
    if not expiries or not records:
        return {}
    [(expiry, _)], [(record, _)] = expiries.most_common(1), records.most_common(1)
    price = PRICED.search(words)
    if record >= expiry or not (price or RATIO.search(words)):
        return {}
    fund = form == FUND_FORM or bool(CLOSED_END.search(words))
    if not fund and len(NAMED.findall(words)) < MENTIONS:
        return {}
    stated = {FUND: float(fund), RECORD: _seconds(record), EXPIRY: _seconds(expiry)}
    return {**stated, PRICE: float(price.group(1))} if price else stated


def _window(get: Get, query: str, form: str, start: date, end: date) -> set[tuple[int, str, str]]:
    """The filings of one form that match one query from ``start`` to ``end``.

    Args:
        get: Reads one URL.
        query: The words to search for.
        form: The form's type.
        start: The first day.
        end: The last day.

    Returns:
        Each filing as its filer's CIK, its accession number and its document.

    Raises:
        ValueError: The search gives more than ``web.MAX_PAGES`` pages.
    """
    found: set[tuple[int, str, str]] = set()
    offset = 0
    for _ in range(web.MAX_PAGES):
        asked = {"q": query, "forms": form, "dateRange": "custom", "startdt": start.isoformat(),
                 "enddt": end.isoformat(), "from": offset}  # fmt: skip
        url = f"{spinoffs.EFTS_URL}?{urllib.parse.urlencode(asked)}"
        block = json.loads(get(url))["hits"]
        total = int(block["total"]["value"])
        if total >= spinoffs.EFTS_CAP and start < end:
            middle = date.fromordinal((start.toordinal() + end.toordinal()) // 2)
            return _window(get, query, form, start, middle) | _window(
                get, query, form, middle + timedelta(days=1), end
            )
        for hit in block["hits"]:
            accession, _, name = hit["_id"].partition(":")
            found.add((int(hit["_source"]["ciks"][0]), accession, name))
        offset += len(block["hits"])
        if not block["hits"] or offset >= total:
            return found
    raise ValueError(web.too_many_pages("sec-efts"))


def discover(get: Get, start: date, end: date) -> dict[int, dict[str, str]]:
    """The filings from ``start`` to ``end`` that can be the prospectus of a rights offering.

    Args:
        get: Reads one URL.
        start: The first day.
        end: The last day.

    Returns:
        For each filer's CIK, the document of each accession number.
    """
    found: dict[int, dict[str, str]] = {}
    windows = spinoffs._year_windows(start, end)
    progress = Progress("rights-offering searches read", len(windows) * len(QUERIES) * len(FORMS))
    for first, last in windows:
        for query in QUERIES:
            for form in FORMS:
                progress.step()
                for cik, accession, name in _window(get, query, form, first, last):
                    found.setdefault(cik, {})[accession] = name
    return found


def _pages(cik: int, get: Get) -> Iterator[dict[str, Any]]:
    """The pages of a filer's submissions, the newest first.

    Args:
        cik: The filer's CIK.
        get: Reads one URL.

    Yields:
        Each page's columns, by the column's name.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    yield main["filings"]["recent"]
    for page in main["filings"].get("files", []):
        name = check_name(page["name"], SUBMISSION, "submissions")
        yield json.loads(get(SUBMISSIONS_URL.format(name=name)))


def offers(cik: int, wanted: dict[str, str], get: Get) -> list[tuple[str, dict[str, float]]]:
    """A filer's prospectuses of rights offerings, each with its acceptance time and terms.

    Args:
        cik: The filer's CIK.
        wanted: The document of each accession number to read.
        get: Reads one URL.

    Returns:
        Each prospectus's acceptance time (ISO 8601, UTC) and its fields, in time order. Raises
        ValueError for a price that the store can't keep (:func:`check_finite`).
    """
    left, found = dict(wanted), []
    for page in _pages(cik, get):
        for n, accession in enumerate(page["accessionNumber"]):
            name = left.pop(accession, None)
            if name is None:
                continue
            check_name(accession, ACCESSION, "accession")
            url = FILING_URL.format(cik=cik, folder=accession.replace("-", ""),
                                    name=check_name(name, DOCUMENT, "document"))  # fmt: skip
            when = datetime.fromisoformat(page["acceptanceDateTime"][n]).astimezone(UTC)
            stated = terms(text(get(url), MAX_DOC_BYTES), when.date(), page["form"][n])
            if stated:
                check_finite({when: stated})
                found.append((when.isoformat(), {FILER: float(cik), **stated}))
        if not left:
            break
    return sorted(found, key=lambda offer: offer[0])


def bars(get: Get, start: date, end: date) -> list[Bar]:
    """The prospectuses of rights offerings from ``start``, as bars at acceptance time.

    Args:
        get: Reads one URL of the SEC's, and doesn't ask again after an error.
        start: The first day of filings to keep.
        end: The last day of filings to search.

    Returns:
        One bar for each prospectus, in time order. Two with the same acceptance time are a
        microsecond apart, so neither overwrites the other.
    """
    found = discover(spinoffs.retried(get, SEARCH_TRIES, SEARCH_WAIT), start, end)
    get = spinoffs.retried(get)
    events: dict[datetime, dict[str, float]] = {}
    progress = Progress("candidate rights-offering filers read", len(found))
    for cik in sorted(found):
        progress.step()
        try:
            mine = offers(cik, found[cik], get)
        except (urllib.error.HTTPError, ValueError) as err:
            msg = f"rights-offerings: skipped the filer {cik} ({err})"
            print(msg, file=sys.stderr, flush=True)  # pragma: no mutate, equivalent: the flush
            continue
        for when, fields in mine:
            record_event(events, when, start, fields)
    return [Bar(m.isoformat(), events[m]) for m in sorted(events)]
