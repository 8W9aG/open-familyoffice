"""Daily prices of spun-off companies, keyed by CIK, for the survivors only (#889).

Each spinco in ``sec-edgar/spin-offs`` (#803) is named by its CIK. Its ticker as filed comes
from ``dei:TradingSymbol`` on the cover page of its first 10-K or 10-Q with XBRL. That tag is
in filings from about 2009, and required from 2019. EDGAR's submissions list only today's
tickers, so they aren't read.

Yahoo gives the daily bars for that ticker. Yahoo drops delisted symbols, so a spinco that was
later acquired or delisted has no prices there (#231). For each spinco that Yahoo drops,
Alpha Vantage's bars go in :data:`DELISTED` instead, which the maintainer chose on #970. Each
series' dataset so names its prices' source.

A delisted symbol can pass to a new company. So the first Yahoo bar must fall within
:data:`WINDOW` of the spin-off's distribution date, or the spinco is dropped as a mismatch.
"""

from __future__ import annotations

import bisect
import json
import re
import urllib.error
from collections import Counter
from collections.abc import Callable, Iterable
from datetime import UTC, datetime, timedelta
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.filings.spinoffs import FILING_URL, SUBMISSIONS_URL, Get
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

DATASET = "spinco-prices"  # the dataset of the spincos' Yahoo bars, one series for each CIK
DELISTED = "spinco-prices-av"  # the Alpha Vantage bars of the spincos that Yahoo drops (#970)
PERIODIC = ("10-K", "10-Q")  # the filings whose cover page names the ticker
TRIES = 3  # the first periodic filings to read for a ticker
WINDOW = timedelta(days=45)  # how far the first bar may be from the distribution date
TAG = r"dei:TradingSymbol"
INLINE = re.compile(r"name=\"" + TAG + r"\"[^>]*>(?:\s*<[^>]+>)*\s*([A-Za-z][A-Za-z.-]{0,9})")
INSTANCE = re.compile(r"<" + TAG + r"[^>]*>\s*([A-Za-z][A-Za-z.-]{0,9})\s*</" + TAG + ">")
LINKBASES = ("_cal.xml", "_def.xml", "_lab.xml", "_pre.xml")  # XBRL files with no facts
History = Callable[[str], list[Bar]]  # reads a Yahoo symbol's daily bars
RangeHistory = Callable[[str, str, str | None], list[Bar]]  # reads Yahoo bars with horizon/last

# The reasons a spinco has no series, and the count of those kept
NO_DATE = "no distribution date"
NO_TICKER = "no ticker"
NO_PRICES = "no prices"
MISMATCH = "mismatch"
KEPT = "kept"
KEPT_DELISTED = "kept from Alpha Vantage"


def periodic(pages: Iterable[dict[str, Any]]) -> list[tuple[str, str, str]]:
    """A filer's 10-K and 10-Q filings with XBRL, from the columns of its submissions' pages.

    Args:
        pages: Each page's columns, as ``data.sec.gov`` gives them.

    Returns:
        Each filing's acceptance time, accession number and primary document, in time order.
    """
    found = []
    for page in pages:
        for n, form in enumerate(page["form"]):
            if form in PERIODIC and page["isXBRL"][n] and page["acceptanceDateTime"][n]:
                when = datetime.fromisoformat(page["acceptanceDateTime"][n]).astimezone(UTC)
                found.append((when.isoformat(), page["accessionNumber"][n],
                              page["primaryDocument"][n]))  # fmt: skip
    return sorted(found)


def ticker_in(raw: bytes) -> str | None:
    """The ticker that a filing's XBRL tags as ``dei:TradingSymbol``, in Yahoo's form.

    Args:
        raw: An inline XBRL page, or an XBRL instance.

    Returns:
        The ticker, in capitals and with a dash for a class's dot ("BRK.B" is "BRK-B"), or
        None when the document doesn't tag one.
    """
    words = raw.decode(errors="replace")  # a stray byte mustn't stop the read
    found = INLINE.search(words) or INSTANCE.search(words)
    return found.group(1).upper().replace(".", "-") if found else None


def instances(names: Iterable[str]) -> list[str]:
    """The files of a filing's folder that may be its XBRL instance.

    Args:
        names: The folder's file names.

    Returns:
        The ``.xml`` files that are neither a linkbase nor the filing summary.
    """
    return [n for n in names if n.endswith(".xml") and not n.endswith(LINKBASES)
            and n != "FilingSummary.xml"]  # fmt: skip


def _pages(cik: int, get: Get) -> list[dict[str, Any]]:
    """Every EDGAR submissions page for ``cik``, recent first.

    Args:
        cik: The filer's CIK.
        get: Reads one URL of the SEC's.

    Returns:
        The ``recent`` block followed by any older archive pages.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages = [main["filings"]["recent"]]
    pages += [
        json.loads(
            get(
                SUBMISSIONS_URL.format(
                    name=spinoffs.check_name(f["name"], spinoffs.SUBMISSION, "submissions")
                )
            )
        )
        for f in main["filings"].get("files", [])
    ]
    return pages


def _symbol_from_pages(cik: int, pages: list[dict[str, Any]], get: Get) -> str | None:
    """A spinco's ticker as filed, given its already-loaded EDGAR submissions pages.

    Args:
        cik: The spinco's CIK.
        pages: The submissions pages from :func:`_pages`.
        get: Reads one URL of the SEC's.

    Returns:
        The ticker in Yahoo's form, or None when none of its first :data:`TRIES` periodic
        filings with XBRL tags one.
    """
    # Check the primary document first, then fall back to XBRL instance files in index.json.
    for _, accession, primary in periodic(pages)[:TRIES]:
        folder = spinoffs.check_name(accession, spinoffs.ACCESSION, "accession").replace("-", "")
        spinoffs.check_name(primary, spinoffs.DOCUMENT, "document")
        found = ticker_in(get(FILING_URL.format(cik=cik, folder=folder, name=primary)))
        if found:
            return found
        listing = json.loads(get(FILING_URL.format(cik=cik, folder=folder, name="index.json")))
        for name in instances(item["name"] for item in listing["directory"]["item"]):
            spinoffs.check_name(name, spinoffs.DOCUMENT, "document")
            found = ticker_in(get(FILING_URL.format(cik=cik, folder=folder, name=name)))
            if found:
                return found
    return None


def symbol(cik: int, get: Get) -> str | None:
    """A spinco's ticker as filed: the first that its 10-K or 10-Q filings tag.

    Args:
        cik: The spinco's CIK.
        get: Reads one URL of the SEC's.

    Returns:
        The ticker in Yahoo's form, or None when none of its first :data:`TRIES` periodic
        filings with XBRL tags one.
    """
    return _symbol_from_pages(cik, _pages(cik, get), get)


def distribution_date(cik: int, pages: list[dict[str, Any]], get: Get) -> float | None:
    """A spinco's latest stated distribution date from its Form 10 filings, newest first (#1121).

    Walking filings newest-first avoids reading earlier amendments once a distribution date
    and spin-off wording are confirmed.

    Args:
        cik: The spinco's CIK.
        pages: The submissions pages from :func:`_pages`.
        get: Reads one URL of the SEC's.

    Returns:
        The distribution date in seconds since 1970 (UTC), or None if no Form 10 confirms a
        spin-off with a stated distribution date.
    """
    found: float | None = None
    saw_spin_off = False
    for _, _, accession, _ in reversed(spinoffs.filings(pages)):
        words = spinoffs.document(cik, accession, get)
        saw_spin_off |= spinoffs.is_spin_off(words)
        if found is None:
            found = spinoffs.terms(words).get(spinoffs.DISTRIBUTION)
        if saw_spin_off and found is not None:
            return found
    return None


def fetch(
    cik_text: str,
    horizon: str,
    last: str | None,
    get: Get,
    history: RangeHistory,
) -> list[Bar]:
    """Pull one spinco's Yahoo bars by CIK, with the 45-day reused-symbol check (#1121).

    On a full pull (``last is None``), reads EDGAR submissions once for the XBRL ticker and
    the latest Form 10 distribution date. It then checks :data:`WINDOW`. On an incremental pull
    (``last is not None``), it skips Form 10 reads and pulls recent Yahoo bars from ``last``.

    Args:
        cik_text: The spinco's CIK as digits, such as ``"1164863"``.
        horizon: The bar horizon passed to Yahoo (typically ``"daily"``).
        last: The last stored bar's ISO time, or None for a full pull.
        get: Reads one URL of the SEC's, paced under its limit.
        history: Fetches Yahoo bars for ``(ticker, horizon, last)``.

    Returns:
        The spinco's bars, or empty when no ticker, distribution date, or matching prices exist.

    Raises:
        ValueError: ``cik_text`` is not a numeric CIK.
    """
    if not cik_text.isdigit():
        raise ValueError(f"spinco-prices symbol must be a numeric CIK: {cik_text!r}")
    cik = int(cik_text)
    try:
        pages = _pages(cik, get)
        ticker = _symbol_from_pages(cik, pages, get)
        if ticker is None:
            return []
        if last is not None:
            return history(ticker, horizon, last)
        dist = distribution_date(cik, pages, get)
    except (urllib.error.HTTPError, ValueError):
        return []
    if dist is None:
        return []
    bars, _ = prices(ticker, dist, lambda t: history(t, horizon, None))
    return bars


def distributions(events: Iterable[Bar]) -> dict[int, float | None]:
    """Each spinco's distribution date, as its latest Form 10 filing states it.

    Args:
        events: The bars of ``sec-edgar/spin-offs``, in time order.

    Returns:
        The date in seconds since 1970 (UTC) by the spinco's CIK, or None when no filing
        states one.
    """
    found: dict[int, float | None] = {}
    for bar in events:
        cik = int(bar.values[spinoffs.SPINCO])
        found[cik] = bar.values.get(spinoffs.DISTRIBUTION, found.get(cik))
    return found


def prices(ticker: str, distribution: float, history: History) -> tuple[list[Bar], str]:
    """A spinco's Yahoo bars, if they start near its distribution date.

    Args:
        ticker: Its ticker as filed, in Yahoo's form.
        distribution: Its distribution date, in seconds since 1970 (UTC).
        history: Reads a Yahoo symbol's daily bars.

    Returns:
        The bars and :data:`KEPT`, or no bars and the reason: :data:`NO_PRICES` or
        :data:`MISMATCH`.
    """
    bars = history(ticker)
    if not bars:
        return [], NO_PRICES
    first = datetime.fromisoformat(bars[0].time)
    if abs(first - datetime.fromtimestamp(distribution, UTC)) > WINDOW:
        return [], MISMATCH  # a later company's symbol, or a series that starts late
    return bars, KEPT


def pull(store: Store, get: Get, history: History, now: datetime,
         delisted: History | None = None) -> Counter[str]:  # fmt: skip
    """Record each spinco's Yahoo bars, keyed by its CIK, and count each outcome.

    Args:
        store: The store, which holds ``sec-edgar/spin-offs``.
        get: Reads one URL of the SEC's.
        history: Reads a Yahoo symbol's daily bars.
        now: The time of the pull.
        delisted: Reads a symbol's daily bars where Yahoo has none or a later company's, into
            :data:`DELISTED`. None reads Yahoo alone.

    Returns:
        How many spincos each outcome has: :data:`KEPT`, :data:`KEPT_DELISTED`, or a reason
        to drop the spinco.
    """
    events = store.bars(Source("sec-edgar", spinoffs.SYMBOL))
    outcomes: Counter[str] = Counter()
    found = sorted(distributions(events).items())
    progress = Progress("spin-off companies resolved", len(found))  # minutes at the SEC's pace
    for cik, distribution in found:
        progress.step()
        if distribution is None:
            outcomes[NO_DATE] += 1
            continue
        try:
            ticker = symbol(cik, get)
        except (urllib.error.HTTPError, ValueError):
            ticker = None
        if ticker is None:
            outcomes[NO_TICKER] += 1
            continue
        bars, outcome = prices(ticker, distribution, history)
        dataset = DATASET
        if not bars and delisted is not None:
            bars, _ = prices(ticker, distribution, delisted)  # a failure keeps Yahoo's reason
            if bars:
                outcome, dataset = KEPT_DELISTED, DELISTED
        outcomes[outcome] += 1
        if bars:
            store.record(Source(dataset, str(cik)), bars, now)
    return outcomes


def dated(events: Iterable[Bar]) -> dict[int, list[tuple[str, float]]]:
    """Each spinco's filings that state a distribution date, as filed (#829).

    Args:
        events: The bars of ``sec-edgar/spin-offs``, in time order.

    Returns:
        Each filing's acceptance time and stated date, in time order, by the spinco's CIK.
    """
    found: dict[int, list[tuple[str, float]]] = {}
    for e in events:
        if spinoffs.SPINCO in e.values and spinoffs.DISTRIBUTION in e.values:
            found.setdefault(int(e.values[spinoffs.SPINCO]), []).append(
                (e.time, e.values[spinoffs.DISTRIBUTION]))  # fmt: skip
    return found


def days_since(prices: Iterable[Bar], filings: list[tuple[str, float]]) -> list[Bar]:
    """Calendar days from a spinco's distribution date to each of its price bars (#829).

    Each bar reads the latest date that a filing accepted by its time states, so a later
    amendment never leaks back.

    Args:
        prices: The spinco's price bars. A bar with no ``Close`` is left out.
        filings: Its filings' acceptance times and dates, in time order (:func:`dated`).

    Returns:
        The bars, each with ``days``, in time order. None before its first such filing.
    """
    out, accepted = [], [time for time, _ in filings]
    for bar in prices:
        if "Close" not in bar.values:
            continue
        filed = bisect.bisect_right(accepted, bar.time)  # the filings accepted by the bar
        if filed:
            dist = filings[filed - 1][1]  # the latest one's date
            days = (datetime.fromisoformat(bar.time).timestamp() - dist) / 86_400.0
            out.append(Bar(bar.time, {"days": days}))
    return out
