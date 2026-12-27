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

FRED's list doesn't fit every release (#1401). Some of its days hold two reports, such as
durable goods and factory orders, and others hold only a revision. So each release of
:data:`HEADLINES` takes its days from one series that the report leads with: the days on
which the series first had a new month (:func:`first_days`).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta

from open_familyoffice.data.macro import fred
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

URL = "https://api.stlouisfed.org/fred/release/dates"
SATURDAY = 5  # ``date.weekday`` of the first weekend day
PAGE = 10_000  # the most release dates FRED lists in one request
FAMILY = "release"  # the start of these series' symbols, as in ``release.50``
FIRST_ONLY = "4"  # FRED's ``output_type`` that gives each observation's first release only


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


@dataclass(frozen=True)
class Headline:
    """One release that is read from the series it leads with, not from FRED's list of days.

    Attributes:
        release: The release's name, publisher and usual time.
        series: FRED's ids of the series, one after another when a new one took over.
        before: The day from which ``release.at`` holds, and the time until then, if it moved.
        wrong: Days that FRED gives wrong, each with the publisher's day.
        missed: Days that FRED left out, from the publisher's calendar.
    """

    release: Release
    series: tuple[str, ...]
    before: tuple[date, time] | None = None
    wrong: Mapping[str, str] = field(default_factory=dict)
    missed: tuple[str, ...] = ()


CENSUS = "Census Bureau"
TEN = time(10, 0)
# The releases beyond FRED's own lists, by the name in their symbol (#1401). Each moved the
# 10-year Treasury in Gilbert, Scotti, Strasser and Vega (2015) or Kurov, Sancetta, Strasser
# and Wolfe (2016), except the Empire State survey, which neither study has.
HEADLINES = {
    "housing_starts": Headline(Release("New Residential Construction", CENSUS, EARLY), ("HOUST",)),
    "new_home_sales": Headline(Release("New Residential Sales", CENSUS, TEN), ("HSN1F",)),
    "durable_goods": Headline(
        Release("Advance Report on Durable Goods", CENSUS, EARLY), ("DGORDER",)
    ),
    "factory_orders": Headline(
        Release("Manufacturers' Shipments, Inventories and Orders", CENSUS, TEN),
        ("AMTMNO",),
        missed=("2024-12-04",),  # Census's calendar for 2024
    ),
    "trade_balance": Headline(
        Release("U.S. International Trade in Goods and Services", BEA, EARLY),
        ("BOPGSTB",),
        missed=("2020-05-05",),  # Census's calendar for 2020
    ),
    "michigan_final": Headline(
        Release("Surveys of Consumers, final", "University of Michigan", TEN), ("UMCSENT",)
    ),
    "philadelphia_fed": Headline(
        Release("Manufacturing Business Outlook Survey", "Philadelphia Fed", EARLY),
        ("GACDFSA066MSFRBPHI",),
        before=(date(2015, 11, 1), TEN),  # each report gives its day and its time
        wrong={"2022-11-27": "2022-11-17"},
    ),
    "empire_state": Headline(
        Release("Empire State Manufacturing Survey", "New York Fed", EARLY),
        ("GACDISA066MSFRBNY",),
    ),
    "adp_employment": Headline(
        Release("ADP National Employment Report", "ADP", time(8, 15)), ("NPPTTL", "ADPMNUSNERSA")
    ),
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


def first_days(series: str, key: str) -> list[str]:
    """The days on which a FRED series first had each of its observations.

    A day that only revised the series isn't one of them.

    Args:
        series: FRED's id of the series.
        key: The FRED API key.

    Returns:
        The days, as "YYYY-MM-DD", in the observations' order. A day that gave two months is
        there twice.
    """
    query = {"series_id": series, "api_key": key, "file_type": "json",
             "output_type": FIRST_ONLY, **fred.ALL}  # fmt: skip
    return [row["realtime_start"] for row in fred._get(fred.URL, query)["observations"]]


def headline_days(headline: Headline, key: str) -> list[str]:
    """A headline release's days, with FRED's errors corrected.

    No publisher here releases on a weekend. So a weekend day that ``headline.wrong`` doesn't
    correct is left out, because the true day isn't known.

    Args:
        headline: The release.
        key: The FRED API key.

    Returns:
        The days, as "YYYY-MM-DD", oldest first, each once.
    """
    found = {day for series in headline.series for day in first_days(series, key)}
    days = {headline.wrong.get(day, day) for day in found} | set(headline.missed)
    return sorted(day for day in days if date.fromisoformat(day).weekday() < SATURDAY)


def _key() -> str:
    """The FRED API key in the environment.

    Returns:
        The key.

    Raises:
        FetchSkipped: FRED_API_KEY isn't set.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped  # fetchers imports this module

    if not (key := os.environ.get("FRED_API_KEY")):
        raise FetchSkipped("no key: set FRED_API_KEY")
    return key


def listed(release: int) -> list[str]:
    """A release's days (:func:`dates`), read with the key in the environment.

    Args:
        release: FRED's id of the release.

    Returns:
        The days, as "YYYY-MM-DD", oldest first.
    """
    return dates(release, _key())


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
    return [_bar(day, at) for day in sorted({date.fromisoformat(d) for d in days})]


def _bar(day: date, at: time) -> Bar:
    """One day of a release as a bar.

    Args:
        day: The day.
        at: The release's time in ET.

    Returns:
        The bar, with ``released`` 1 and :data:`KNOWN`.
    """
    moment = datetime.combine(day, at, tzinfo=ET).astimezone(UTC)
    return Bar(moment.isoformat(), {"released": 1.0, KNOWN: known(day)})


def headline_bars(days: list[str], headline: Headline) -> list[Bar]:
    """A headline release's days as bars, each at the usual time that held on the day.

    Args:
        days: The days (:func:`headline_days`).
        headline: The release.

    Returns:
        The bars, in the days' order.
    """
    moved, old = headline.before or (date.min, headline.release.at)
    return [
        _bar(day, old if day < moved else headline.release.at)
        for day in map(date.fromisoformat, days)
    ]


def covers(series: str) -> bool:
    """Whether the calendar has a release.

    Args:
        series: What follows ``release.`` in the symbol.

    Returns:
        True for a name of :data:`HEADLINES` or an id of :data:`RELEASES`.
    """
    return series in HEADLINES or (series.isdigit() and int(series) in RELEASES)


def pull(series: str) -> list[Bar]:
    """One release's bars, read from FRED with the key in the environment.

    Args:
        series: A name of :data:`HEADLINES`, or an id of :data:`RELEASES` (:func:`covers`).

    Returns:
        The bars, in time order.
    """
    if headline := HEADLINES.get(series):
        return headline_bars(headline_days(headline, _key()), headline)
    return bars(listed(int(series)), int(series))
