"""A company's corporate events from its EDGAR filings, for ``sec-edgar`` (#273, #2762).

EDGAR lists a company's filings in one document. Its ``recent`` block holds at least a year's
filings, or the last 1,000. Older pages, which ``filings.files`` names, hold the rest. A bank
that files many prospectuses fills the block in a year, and JPMorgan Chase has 73 older pages.

So a series reads the older pages once (:func:`events` with no ``last``), and each later pull
reads only the one document. The store's state notes that a series has its whole history
(:func:`noted`). A series that the store held before #2762 has no note, so its next pull reads
the older pages too (:func:`start`).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings import earnings
from open_familyoffice.data.filings.filing_times import utc_text
from open_familyoffice.storage import edgar_pages
from open_familyoffice.storage.state import HISTORY
from open_familyoffice.store.store import Bar, series_key

if TYPE_CHECKING:
    from open_familyoffice.store.store import Store
    from open_familyoffice.units import Source

DATASET = "sec-edgar"
EDGAR_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
# The EDGAR forms that mark an event, and the 8-K items that do (#273).
EDGAR_FORMS = ("25", "25-NSE", "15-12B", "15-12G", "15-15D")  # delisting, deregistration
EDGAR_ITEMS = ("2.01", "2.02", "3.01", "5.01")  # acquisition, earnings, delisting notice, control
NAME_CHANGE = "name change"  # the field of a former name's end
EARNINGS_CLOSE = "8-K 2.02 close"  # the first close after an earnings release (#567)


def events(cik: int, last: str | None, get: Callable[[str], bytes],
           paced: Callable[[str], bytes]) -> list[Bar]:  # fmt: skip
    """Pull a company's events: all of them on a first pull, else those of the recent block.

    Args:
        cik: The company's central index key.
        last: The time of the series' last known value, or None to read the older pages too.
        get: Reads one URL of the SEC's, with its contact.
        paced: ``get`` at the SEC's pace, for the older pages.

    Returns:
        The events, merged by time.
    """
    document = json.loads(get(EDGAR_URL.format(cik=cik)))
    older = edgar_pages.older(document["filings"], "", paced) if last is None else []
    return edgar_events(document, older)


def edgar_events(submissions: dict[str, Any],
                 older: Sequence[dict[str, Any]] = ()) -> list[Bar]:  # fmt: skip
    """The events in an EDGAR submissions document, as bars merged by time.

    Args:
        submissions: The parsed JSON of ``data.sec.gov/submissions/CIK##########.json``.
        older: The columns of each older page, as ``filings.recent`` has them.

    Returns:
        The bars, in time order.
    """
    found: dict[str, dict[str, float]] = {}
    for page in (submissions["filings"]["recent"], *older):
        for n, form in enumerate(page["form"]):
            if form in EDGAR_FORMS:
                names = [form]
            elif form == "8-K":
                items = (x.strip() for x in page["items"][n].split(","))
                names = [f"8-K {i}" for i in items if i in EDGAR_ITEMS]
            else:
                continue
            when = utc_text(page["acceptanceDateTime"][n])
            for name in names:
                found.setdefault(when, {})[name] = 1.0
            if "8-K 2.02" in names:  # an earnings release: the close that can first react (#567)
                found[when][EARNINGS_CLOSE] = earnings.first_close(datetime.fromisoformat(when))
    for former in submissions.get("formerNames", []):
        found.setdefault(utc_text(former["to"]), {})[NAME_CHANGE] = 1.0
    return [Bar(time, found[time]) for time in sorted(found)]


def _unread(store: Store, source: Source) -> bool:
    """Whether a series is a company's events, and no pull has read its whole history yet.

    Args:
        store: The store.
        source: The series. A company's symbol starts with its CIK. ``spin-offs`` and
            ``rights-offerings`` are other series, which read on from their last value.

    Returns:
        True when the next pull must read the older pages.
    """
    company = source.dataset == DATASET and source.symbol[0].isdigit()
    return company and store.last_action(HISTORY, series_key(source)) is None


def start(store: Store, source: Source, last: str | None) -> str | None:
    """The last value's time that a pull of a series gives to its fetcher.

    Args:
        store: The store.
        source: The series, of any dataset.
        last: The time of the last value that the store holds, or None.

    Returns:
        None for a company's events whose older pages no pull has read, else ``last``.
    """
    return None if _unread(store, source) else last


def noted(store: Store, source: Source, now: datetime) -> None:
    """Note a company's whole history as read, after a pull that worked.

    Args:
        store: The store.
        source: The series, of any dataset. Only a company's events get a note, and only once.
        now: The tick's time.
    """
    if _unread(store, source):
        store.acted(HISTORY, series_key(source), now)
