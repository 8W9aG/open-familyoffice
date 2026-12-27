"""USDA's main crop reports as point-in-time events: the times they came out (#1402).

Each report is one series of the family :data:`FAMILY` in ``macro-calendar``
(:data:`REPORTS`). A bar has ``released`` 1 at the report's time in ET.

The days come from USDA's Economics, Statistics and Market Information System (ESMIS), which
took over Cornell's archive of the reports. Its API lists each release with its day. The time
that it gives is always 12:00 UTC, which is not the report's. So the times are the usual ones
(:func:`release_time`). NASS's own calendar has times, but its site refuses automated reads.

ESMIS also lists notices, corrections and extra files as releases. :data:`NOT_REPORTS` leaves
out those that come before their report or have a month of their own. A correction comes after
its report. So only the first release of each week or month counts (:func:`days`).

A release is known from 00:00 ET of the day before it, as ``release.<id>`` is
(:func:`releases.known`). ESMIS gives no history of the schedule, and that is the least
notice that a scheduled report has. One in :data:`NO_NOTICE` is known only at its own time.

The reports are US government works, in the public domain.
"""

from __future__ import annotations

import json
import time as clock
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from typing import Any

from open_familyoffice.data.macro import releases
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

FAMILY = "usda"  # the family of symbols in macro-calendar
API = "https://esmis.nal.usda.gov/api/v1/release/findByIdentifier/{}?page={}"
GAP = 10.0  # the seconds between requests that ESMIS's robots.txt asks for
# The first day kept. ESMIS gives two days for most WASDE reports of 1995.
START = date(1996, 1, 1)
NOON_FROM = date(2013, 1, 11)  # the first reports at 12:00 ET, not 08:30


@dataclass(frozen=True)
class Report:
    """One of USDA's reports.

    Attributes:
        source: ESMIS's identifier of the report.
        weekly: Whether it comes out once a week, not at most once a month.
    """

    source: str
    weekly: bool = False


CROP_PROGRESS = "crop_progress"
REPORTS = {
    "wasde": Report("wasde"),
    CROP_PROGRESS: Report("CropProg", weekly=True),
    "grain_stocks": Report("GraiStoc"),
    "prospective_plantings": Report("ProsPlan"),
}

# Days on which ESMIS lists something other than the report. Each document was read.
NOT_REPORTS: Mapping[str, frozenset[date]] = {
    "wasde": frozenset({
        date(1996, 2, 8), date(1996, 3, 11), date(1996, 4, 10),  # the cotton text alone
        date(2001, 5, 9),  # tables of revised history, a day before the report
        date(2001, 9, 11),  # the notice that moved the report to 14 September
        date(2008, 5, 5), date(2008, 5, 7), date(2008, 7, 2),  # announcements
    }),
    CROP_PROGRESS: frozenset({
        date(2012, 10, 28), date(2012, 10, 29),  # the notice of the delay for Hurricane Sandy
        date(2013, 10, 17),  # the notice of the reports that the shutdown cancelled
        date(2018, 9, 10),  # the notice of a delay to the next day
    }),
    "grain_stocks": frozenset({
        date(2003, 2, 27),  # a special report on marketing contracts
        date(2013, 11, 19),  # a notice of suspended surveys
        date(2019, 1, 11),  # the notice that moved the report to 8 February, after the shutdown
    }),
}  # fmt: skip
# Days that ESMIS gives wrong, each with the day that the document states.
WRONG: Mapping[str, Mapping[date, date]] = {
    "wasde": {
        date(1996, 3, 14): date(1996, 3, 12),  # a correction; the first issue is not listed
        date(2000, 4, 1): date(2000, 4, 11),
        date(2006, 3, 13): date(2006, 3, 10),
    },
    CROP_PROGRESS: {
        date(1997, 6, 24): date(1997, 6, 23),  # a correction; the first issue is not listed
        date(1999, 4, 15): date(1999, 4, 12),
        date(2001, 4, 24): date(2001, 4, 30),
    },
}
# Crop Progress is due on a week's first federal business day. These came out later, and no
# document shows a day's notice of the new day. Hurricane Sandy delayed that of October 2012.
NO_NOTICE = frozenset({date(2009, 12, 22), date(2012, 10, 31), date(2014, 4, 8),
                       date(2017, 7, 5), date(2018, 9, 11), date(2022, 11, 29)})  # fmt: skip

Get = Callable[[str], Any]  # reads one URL as JSON


def fetch(url: str) -> Any:
    """One of the API's JSON documents, after a pause of :data:`GAP` seconds.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    clock.sleep(GAP)
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return json.loads(web.read(response, "usda"))


def listed(source: str, last: date | None, get: Get) -> list[date]:
    """The days that ESMIS lists for a report, from its newest page back.

    The list is not quite in order, so an old day on a page doesn't show that the rest is
    older. A pull stops only after the page that has the store's newest day.

    Args:
        source: ESMIS's identifier of the report.
        last: The store's newest day, or None to read every page.
        get: Reads one URL as JSON.

    Returns:
        The days, as ESMIS orders them, with repeats.

    Raises:
        ValueError: The list has more than ``web.MAX_PAGES`` pages.
    """
    found: list[date] = []
    for page in range(web.MAX_PAGES):
        reply = get(API.format(source, page))
        new = [date.fromisoformat(row["release_datetime"][:10]) for row in reply["results"]]
        found += new
        if last in new or page + 1 >= reply["pager"]["total_pages"]:
            return found
    raise ValueError(web.too_many_pages(f"USDA {source}"))


def days(series: str, found: Iterable[date]) -> list[date]:
    """The days on which a report came out, without ESMIS's errors and extra files.

    Args:
        series: One of :data:`REPORTS`.
        found: The days that ESMIS lists (:func:`listed`).

    Returns:
        The first day of each week, or of each month, from :data:`START`, oldest first.
    """
    wrong, extra = WRONG.get(series, {}), NOT_REPORTS.get(series, frozenset())
    first: dict[tuple[int, int], date] = {}
    for day in sorted({wrong.get(d, d) for d in found if d not in extra}):
        week = day.isocalendar()
        period = (week.year, week.week) if REPORTS[series].weekly else (day.year, day.month)
        first.setdefault(period, day)
    return [day for day in first.values() if day >= START]


def release_time(series: str, day: date) -> time:
    """A report's usual time in ET on a day.

    Crop Progress states 16:00 in its reports of 1995, 2004 and 2013. USDA moved the others
    from 08:30 to 12:00 in January 2013, by its notice of 19 September 2012.

    Args:
        series: One of :data:`REPORTS`.
        day: The day.

    Returns:
        The time.
    """
    if series == CROP_PROGRESS:
        return time(16)
    return time(12) if day >= NOON_FROM else time(8, 30)


def bars(series: str, found: Iterable[date], now: datetime) -> list[Bar]:
    """A report's releases as bars, each at its time and with when it was known.

    Args:
        series: One of :data:`REPORTS`.
        found: The days that ESMIS lists (:func:`listed`).
        now: The time of the pull. A later release is left out.

    Returns:
        The bars, in time order, each with ``released`` 1 and :data:`KNOWN`.
    """
    out = []
    for day in days(series, found):
        at = datetime.combine(day, release_time(series, day), tzinfo=ET)
        if at <= now:
            sudden = series == CROP_PROGRESS and day in NO_NOTICE
            known = at.timestamp() if sudden else releases.known(day)
            out.append(Bar(at.astimezone(UTC).isoformat(), {"released": 1.0, KNOWN: known}))
    return out


def pull(series: str, last: str | None, get: Get = fetch) -> list[Bar]:
    """One report's bars now.

    Args:
        series: One of :data:`REPORTS`.
        last: The time of the newest bar that the store has, or None.
        get: Reads one URL as JSON.

    Returns:
        The bars.

    Raises:
        ValueError: The family has no such series.
    """
    if series not in REPORTS:
        names = ", ".join(f"{FAMILY}.{name}" for name in REPORTS)
        raise ValueError(f"{FAMILY + '.' + series!r} is not one of {names}")
    newest = None if last is None else datetime.fromisoformat(last).astimezone(ET).date()
    return bars(series, listed(REPORTS[series].source, newest, get), datetime.now(UTC))
