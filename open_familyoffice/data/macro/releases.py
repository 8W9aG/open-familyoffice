"""FRED's release calendar: the days each economic release came out, as point-in-time events (#577).

FRED's ``release/dates`` endpoint lists the days on which a release gained new data. One
release is the Consumer Price Index. Here :func:`dates` reads the days. Then :func:`bars`
gives one bar per day, at the release's usual time in New York.

The endpoint has no vintages of the schedule. Its ``realtime_start`` and ``realtime_end``
only filter the dates, and it lists a rescheduled release only on the day it came out. In
the shutdown of October 2013, for example, it lists 22 October for the Employment
Situation, and never the 4 October that was scheduled before. So a date is known from
00:00 ET of the day before it (:func:`known`). That is the least notice that any
announcement of a date gives.

Only the days that have passed are read. FRED can also list the days still to come, but
the store keeps every line it records. So a scheduled day that later moved would stay in
it.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from open_familyoffice.data.macro import fred
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

URL = "https://api.stlouisfed.org/fred/release/dates"
PAGE = 10_000  # the most release dates FRED lists in one request


@dataclass(frozen=True)
class Release:
    """One economic release, and when it usually comes out.

    Attributes:
        name: Its name in FRED.
        publisher: The agency that publishes it.
        at: Its usual time in ET. It is an assumption: FRED gives the day only.
    """

    name: str
    publisher: str
    at: time


BLS = "Bureau of Labor Statistics"
BEA = "Bureau of Economic Analysis"
EARLY = time(8, 30)  # the usual time of BLS, BEA, Census and Labor releases, in ET
# The releases that the calendar covers, by FRED's id.
RELEASES = {
    10: Release("Consumer Price Index", BLS, EARLY),
    50: Release("Employment Situation", BLS, EARLY),
    46: Release("Producer Price Index", BLS, EARLY),
    11: Release("Employment Cost Index", BLS, EARLY),
    47: Release("Productivity and Costs", BLS, EARLY),
    188: Release("U.S. Import and Export Price Indexes", BLS, EARLY),
    192: Release("Job Openings and Labor Turnover Survey", BLS, time(10, 0)),
    53: Release("Gross Domestic Product", BEA, EARLY),
    54: Release("Personal Income and Outlays", BEA, EARLY),
    9: Release("Advance Monthly Sales for Retail and Food Services", "Census Bureau", EARLY),
    13: Release(
        "G.17 Industrial Production and Capacity Utilization", "Federal Reserve", time(9, 15)
    ),  # fmt: skip
    180: Release("Unemployment Insurance Weekly Claims Report", "Department of Labor", EARLY),
}


def dates(release: int, key: str) -> list[str]:
    """Every day on which a release gained data, oldest first, in pages that FRED allows.

    Args:
        release: FRED's id of the release.
        key: The FRED API key.

    Returns:
        The days, as "YYYY-MM-DD". FRED leaves out the days still to come.

    Raises:
        ValueError: FRED sends no short page in ``web.MAX_PAGES`` pages.
    """
    found: list[str] = []
    for _ in range(web.MAX_PAGES):
        query = {"release_id": str(release), "api_key": key, "file_type": "json",
                 "sort_order": "asc", "limit": str(PAGE), "offset": str(len(found))}  # fmt: skip
        page = [d["date"] for d in fred._get(URL, query)["release_dates"]]
        found += page
        if len(page) < PAGE:
            return found
    raise ValueError(web.too_many_pages(f"release {release} dates"))


def listed(release: int) -> list[str]:
    """A release's days (:func:`dates`), read with the key in the environment.

    Args:
        release: FRED's id of the release.

    Returns:
        The days, as "YYYY-MM-DD", oldest first.

    Raises:
        FetchSkipped: FRED_API_KEY isn't set.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped  # fetchers imports this module

    if not (key := os.environ.get("FRED_API_KEY")):
        raise FetchSkipped("no key: set FRED_API_KEY")
    return dates(release, key)


def known(day: date) -> float:
    """When a release's day became known: 00:00 ET of the day before it.

    Args:
        day: The day of the release.

    Returns:
        The time, in seconds since 1970.
    """
    return datetime.combine(day - timedelta(days=1), time(0), tzinfo=ET).timestamp()


def bars(days: list[str], release: int) -> list[Bar]:
    """One release's days as bars, each at its usual time and with when it was known.

    Args:
        days: The days (:func:`dates`).
        release: FRED's id of the release, one of :data:`RELEASES`.

    Returns:
        The bars, in time order, each with ``released`` 1 and :data:`KNOWN`.
    """
    at = RELEASES[release].at
    out = []
    for day in sorted({date.fromisoformat(d) for d in days}):
        moment = datetime.combine(day, at, tzinfo=ET).astimezone(UTC)
        out.append(Bar(moment.isoformat(), {"released": 1.0, KNOWN: known(day)}))
    return out
