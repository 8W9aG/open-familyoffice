"""EIA's two weekly inventory reports as point-in-time events, with their numbers (#1397).

The Weekly Petroleum Status Report (WPSR) usually comes out on Wednesday at 10:30 ET. The
Weekly Natural Gas Storage Report usually comes out on Thursday at 10:30 ET. In a holiday
week each moves by a day or more. Each report is a family of series in ``macro-calendar``,
built like the Treasury auctions (#1395):

- ``<report>.release`` is each release, with ``released`` 1 at its time in ET. It is known
  from 00:00 ET of the day before, as ``release.<id>`` is (:func:`releases.known`). So a
  rule can act on the eve.
- ``<report>.<series>`` holds the numbers of each release, at the same time, and is known
  only then. ``stocks`` is the level at the end of the week. ``change`` is the change from
  the week before. The WPSR gives thousand barrels and the gas report gives Bcf.

The two reports' days come from different records:

- **WPSR.** EIA's archive (:data:`ARCHIVE`) lists each report from 3 August 2011. Each
  entry gives the day the report came out and its week (:func:`wpsr_releases`). It includes
  the holiday moves and the outages, such as two weeks released together on 15 November
  2023. The days before it, from July 1998, come from the report's old historical pages
  (:func:`past_wpsr_releases`, #1501). archive.org keeps them. They list 664 reports to 6
  April 2011, and the holiday schedule of May 2011 gives the days from then to the archive.
- **Gas storage.** No such archive exists. A week's report is on the Thursday after the
  week ends, unless EIA's holiday schedule gives an alternate day (:func:`ngs_releases`).
  The schedule page (:data:`SCHEDULE`) shows the current and the next year only. So the
  alternates of earlier years (:data:`PAST_ALTERNATES`) come from archive.org's copies of
  that page, from May 2002. A move that the schedule never showed, such as a closure for
  snow, comes from the archived copies of the report itself (#4478). EIA's first report
  covered :data:`NGS_FIRST`, so earlier weeks are not kept: their values were not public then.

The numbers come from EIA's history table of each series (:data:`SERIES`), which holds the latest
values. Commercial crude and gas changed after they came out. So each of their weeks has the
value that its report printed first. Each later value counts from the report that it came out
with (:mod:`energy.revisions`, #1502). The other three WPSR numbers never changed in the 647
reports checked, from August 2011 to December 2023. The gas report's table starts in January
2010, when its five regions start. Until November 2015 the report gave the total of three
regions, which has a table of its own (:data:`NGS_BEFORE`). The analysts' consensus before each
report is not free, so no surprise is given. Every page is a US government work, in the public
domain.
"""

from __future__ import annotations

import html
import re
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from open_familyoffice.data import markup
from open_familyoffice.data.macro import releases
from open_familyoffice.data.macro.energy import revisions
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

WPSR, NGS = "wpsr", "ngs"  # the two families of symbols in macro-calendar
RELEASE = "release"  # the series of each family that holds its release days
ARCHIVE = "https://www.eia.gov/petroleum/supply/weekly/archive/"
SCHEDULE = "https://ir.eia.gov/ngs/schedule.html"
_PET = "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s={}&f=W"
_NG = "https://www.eia.gov/dnav/ng/hist/{}w.htm"


@dataclass(frozen=True)
class Series:
    """One number that a report gives each week.

    Attributes:
        report: :data:`WPSR` or :data:`NGS`.
        source: EIA's id of the series.
        url: The page of its history table.
    """

    report: str
    source: str
    url: str


# The numbers kept, by their symbol in macro-calendar.
SERIES = {
    f"{WPSR}.crude": Series(WPSR, "WCESTUS1", _PET.format("WCESTUS1")),  # excluding the SPR
    f"{WPSR}.gasoline": Series(WPSR, "WGTSTUS1", _PET.format("WGTSTUS1")),
    f"{WPSR}.distillate": Series(WPSR, "WDISTUS1", _PET.format("WDISTUS1")),
    f"{WPSR}.cushing": Series(WPSR, "W_EPC0_SAX_YCUOK_MBBL", _PET.format("W_EPC0_SAX_YCUOK_MBBL")),
    f"{NGS}.storage": Series(NGS, "NW2_EPG0_SWO_R48_BCF", _NG.format("nw2_epg0_swo_r48_bcf")),
}  # fmt: skip

NGS_FIRST = date(2002, 5, 3)  # the week of EIA's first gas report, out on 9 May 2002
NGS_JOIN = date(2010, 1, 1)  # the first week whose gas report came out at 10:30, not 10:40
NGS_BEFORE = _NG.format("nw_epg0_sao_r48_bcf")  # the total of the three regions, to 2015

WEDNESDAY, THURSDAY = 2, 3  # date.weekday()'s numbers
USUAL = time(10, 30)  # each report's usual time, in ET
HOLIDAY = time(12, 0)  # the WPSR's time on a holiday Thursday, from its schedule page
WINDOW = time(10, 40)  # the gas report's time before NGS_JOIN: from 10:30 to 10:40
LATE_2008 = time(10, 35)  # the WPSR's usual time from some day in 2008 to 7 January 2009
UNKNOWN = time(17, 0)  # the time assumed when no record gives one: after any release

# The gas report's alternate days before the live schedule page, with their times in ET.
# Read once from archive.org's copies of SCHEDULE, from May 2002 to November 2026 (#1397, #1501).
# Before 25 November 2009, each has 10 minutes more than its time, as WINDOW does. The schedule
# gave no time for the last three of 2003, so they have UNKNOWN. The schedule never showed the
# move to 12 February 2010, after a snowstorm. It comes from that report's own page (#4478).
PAST_ALTERNATES: Mapping[date, time] = {
    date(2002, 7, 3): time(16, 30), date(2002, 11, 27): time(16, 30),
    date(2002, 12, 27): WINDOW, date(2003, 1, 3): WINDOW,
    date(2003, 9, 11): time(11, 25), date(2003, 11, 26): UNKNOWN,
    date(2003, 12, 24): UNKNOWN, date(2003, 12, 31): UNKNOWN,
    date(2004, 11, 10): time(12, 10), date(2004, 11, 24): time(12, 10),
    date(2005, 1, 21): WINDOW, date(2005, 11, 23): time(12, 10),
    date(2006, 7, 7): WINDOW, date(2006, 11, 22): time(12, 10),
    date(2006, 12, 29): WINDOW, date(2007, 1, 5): WINDOW,
    date(2007, 7, 6): WINDOW, date(2007, 11, 21): time(12, 10),
    date(2007, 12, 28): WINDOW, date(2008, 1, 4): WINDOW,
    date(2008, 11, 14): WINDOW, date(2008, 11, 26): time(12, 10),
    date(2008, 12, 24): time(12, 10), date(2008, 12, 31): time(12, 10),
    date(2009, 1, 23): WINDOW, date(2009, 11, 13): WINDOW,
    date(2009, 11, 25): HOLIDAY, date(2010, 2, 12): USUAL,
    date(2010, 11, 10): HOLIDAY, date(2010, 11, 24): HOLIDAY,
    date(2011, 11, 23): HOLIDAY, date(2012, 7, 6): USUAL, date(2012, 11, 21): HOLIDAY,
    date(2012, 12, 28): USUAL, date(2013, 1, 4): USUAL, date(2013, 7, 3): HOLIDAY,
    date(2013, 11, 27): HOLIDAY, date(2013, 12, 27): USUAL, date(2014, 1, 3): USUAL,
    date(2014, 11, 14): USUAL, date(2014, 11, 26): HOLIDAY, date(2014, 12, 24): HOLIDAY,
    date(2014, 12, 31): HOLIDAY, date(2015, 11, 13): USUAL, date(2015, 11, 25): HOLIDAY,
    date(2016, 11, 23): HOLIDAY, date(2017, 7, 7): USUAL, date(2017, 11, 22): HOLIDAY,
    date(2018, 7, 6): USUAL, date(2018, 11, 21): HOLIDAY, date(2018, 12, 7): USUAL,
    date(2018, 12, 28): USUAL, date(2019, 1, 4): USUAL, date(2019, 7, 3): HOLIDAY,
    date(2019, 7, 5): USUAL, date(2019, 11, 27): HOLIDAY, date(2019, 12, 27): USUAL,
    date(2020, 1, 3): USUAL, date(2020, 11, 13): USUAL, date(2020, 11, 25): HOLIDAY,
    date(2020, 12, 23): HOLIDAY, date(2021, 1, 22): USUAL, date(2021, 11, 10): HOLIDAY,
    date(2021, 11, 24): HOLIDAY, date(2022, 11, 23): HOLIDAY, date(2023, 7, 7): USUAL,
    date(2023, 11, 22): HOLIDAY, date(2024, 6, 21): USUAL, date(2024, 7, 3): HOLIDAY,
    date(2024, 11, 27): HOLIDAY, date(2024, 12, 27): USUAL, date(2025, 1, 3): USUAL,
    date(2025, 1, 8): HOLIDAY, date(2025, 6, 18): HOLIDAY, date(2025, 11, 14): USUAL,
    date(2025, 11, 26): HOLIDAY, date(2025, 12, 24): HOLIDAY, date(2025, 12, 29): HOLIDAY,
    date(2025, 12, 31): HOLIDAY, date(2026, 11, 13): USUAL, date(2026, 11, 25): HOLIDAY,
}  # fmt: skip

# The WPSR's days before ARCHIVE, from its old pages (#1501). Each is a Wednesday, except those in
# PAST_MOVED, as (month, day) of each year: holiday Thursdays, and Friday 12 February 2010.
PAST_FIRST, PAST_LAST = date(1998, 7, 10), date(2011, 7, 22)  # the first and the last week
PAST_MISSING = date(1998, 12, 25)  # the one week in between whose report is on no page
PAST_MOVED = {
    1998: ((9, 10), (10, 15), (11, 12)),
    1999: ((1, 21), (2, 18), (6, 3), (7, 8), (9, 9), (10, 14)),
    2000: ((1, 20), (2, 24), (6, 1), (7, 6), (9, 7), (10, 12), (12, 28)),
    2001: ((1, 4), (1, 18), (2, 22), (5, 31), (7, 5), (9, 6), (10, 11), (11, 15), (12, 27)),
    2002: ((1, 3), (1, 24), (2, 21), (5, 30), (9, 5), (10, 17), (11, 14), (12, 26)),
    2003: ((1, 2), (1, 23), (2, 20), (5, 29), (9, 4), (10, 16), (11, 13)),
    2004: ((1, 22), (2, 19), (6, 3), (7, 8), (9, 9), (10, 14)),
    2005: ((2, 24), (6, 2), (7, 7), (9, 8), (10, 13), (12, 29)),
    2006: ((1, 5), (1, 19), (2, 23), (6, 1), (7, 6), (9, 7), (10, 12), (12, 28)),
    2007: ((1, 4), (1, 18), (2, 22), (5, 31), (7, 5), (9, 6), (10, 11), (11, 15), (12, 27)),
    2008: ((1, 3), (1, 24), (2, 21), (5, 29), (9, 4), (10, 16), (11, 13)),
    2009: ((1, 22), (2, 19), (5, 28), (9, 10), (10, 15), (11, 12)),
    2010: ((1, 21), (2, 12), (2, 18), (6, 3), (7, 8), (9, 9), (10, 14), (12, 30)),
    2011: ((1, 20), (2, 24), (6, 2), (7, 7)),
}

# An archive entry: a link to a report, whose text is the day it came out. The next cell is
# the day (or month/day) on which its week ends. The link's folder is a day on or before both.
_ENTRY = re.compile(
    r'href="[^"]*/archive/\d{4}/(\d{4})_(\d{2})_(\d{2})[^/"]*/[^"]*">\s*(\d{1,2})\s*</a>'
    r"\s*</td>\s*<td>\s*(?:\d{1,2}/)?(\d{1,2})\s*</td>"
)
# A row of a history table: its month, then pairs of a week's end (MM/DD) and its value.
_ROW = re.compile(r"<td class='B6'>(?:&nbsp;|\s)*(\d{4})-([A-Z][a-z]{2})</td>")
_ROW_END = re.compile(r"</tr>")
_CELL = re.compile(r"<td class='B5'>(\d{2})/(\d{2})(?:&nbsp;)*</td>\s*<td class='B3'>([^<]*)</td>")
_MONTHS = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
                                        "Sep", "Oct", "Nov", "Dec"), 1)}  # fmt: skip
# An alternate day on the schedule page, in either of the two formats that it has used.
_ALTERNATE = re.compile(
    r"(\d{1,2}/\d{1,2}/\d{4}|[A-Z][a-z]+ \d{1,2}, \d{4})(?: - \(Updated\))? "
    r"(?:Monday|Tuesday|Wednesday|Thursday|Friday) (\d{1,2}):(\d{2}) ([ap])\.m\."
)

Get = Callable[[str], bytes]  # reads one URL


def fetch(url: str) -> bytes:
    """One page or file, from EIA.

    Args:
        url: The URL.

    Returns:
        Its bytes.
    """
    # urllib sets a header's name in its own case, so another case of it is the same request.
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed hosts)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (fixed hosts)
        return web.read(response, "eia")


def _on_or_before(day: date, number: int) -> date:
    """The last date on or before ``day`` whose day of the month is ``number``.

    Args:
        day: The latest date allowed.
        number: The day of the month, 1 to 31.

    Returns:
        The date.
    """
    while day.day != number:
        day -= timedelta(days=1)
    return day


def wpsr_releases(text: str) -> list[tuple[date, date]]:
    """Each WPSR in the archive: the day its week ended, and the day it came out.

    Args:
        text: The archive page (:data:`ARCHIVE`).

    Returns:
        The pairs ``(week's end, release day)``, sorted, with no repeats.
    """
    found = set()
    for year, month, day, out, week_day in _ENTRY.findall(text):
        folder = date(int(year), int(month), int(day))
        released = folder
        while released.day != int(out):  # the first day on or after the folder's
            released += timedelta(days=1)
        # No report came out more than 12 days after its week, so the day of the month is
        # enough. The month that some entries give is ignored, because it has typos. One is
        # "9/2" for the week that ended on 2 October 2026.
        found.add((_on_or_before(released, int(week_day)), released))
    return sorted(found)


def past_wpsr_releases() -> list[tuple[date, date]]:
    """Each report before EIA's archive: the day its week ended, and the day it came out.

    Returns:
        The pairs ``(week's end, release day)``, sorted.
    """
    moved = {date(year, *day) for year, days in PAST_MOVED.items() for day in days}
    out = []
    week = PAST_FIRST
    while week <= PAST_LAST:
        wednesday = week + timedelta(days=5)
        late = (wednesday + timedelta(days=n) for n in (1, 2))
        if week != PAST_MISSING:
            out.append((week, next((day for day in late if day in moved), wednesday)))
        week += timedelta(days=7)
    return out


def wpsr_time(day: date) -> time:
    """The time in ET at which a WPSR came out on ``day``.

    Args:
        day: The release day.

    Returns:
        10:30 on a Wednesday (:data:`LATE_2008` in 2008), 12:00 on a Thursday (its holiday
        time), and :data:`UNKNOWN` on any other day, for which no record gives a time.
        These are never early. Some are late: a Wednesday's report came out at 9:00 until
        the end of 2002, and a Thursday's between 9:00 and 11:00 until 2011.
    """
    if day.weekday() == WEDNESDAY:
        return LATE_2008 if day.year == 2008 else USUAL
    return HOLIDAY if day.weekday() == THURSDAY else UNKNOWN


def schedule_alternates(text: str) -> dict[date, time]:
    """The alternate release days on the gas report's schedule page, with their times in ET.

    Args:
        text: The page (:data:`SCHEDULE`), or an earlier copy of it.

    Returns:
        Each alternate day's time.
    """
    flat = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))).replace("\xa0", " ")
    out = {}
    for when, hour, minute, half in _ALTERNATE.findall(flat):
        shape = "%m/%d/%Y" if "/" in when else "%B %d, %Y"
        day = datetime.strptime(when, shape).date()  # noqa: DTZ007 (a date, no time)
        out[day] = time(int(hour) % 12 + (12 if half == "p" else 0), int(minute))
    return out


def usual_day(alternate: date) -> date:
    """The Thursday whose gas report an alternate day takes the place of.

    A Wednesday comes before its holiday Thursday. Any other day comes after it, such as
    the Friday after a Thursday holiday, or the Monday after Christmas in 2025.

    Args:
        alternate: The alternate day.

    Returns:
        The usual Thursday.
    """
    if alternate.weekday() == WEDNESDAY:
        return alternate + timedelta(days=1)
    return alternate - timedelta(days=(alternate.weekday() - THURSDAY) % 7)


def ngs_releases(
    weeks: Iterable[date], alternates: Mapping[date, time]
) -> list[tuple[date, datetime]]:
    """Each gas report's release time, from its week's end and the schedule's alternates.

    A week's report is on the Thursday after the week ends, unless an alternate takes its
    place (:func:`usual_day`). It is at 10:30 ET, or :data:`WINDOW` for a week before
    :data:`NGS_JOIN`. When two alternates take one Thursday's place, as when the schedule
    changed in December 2025, the later one counts. So a number is never known before it
    came out.

    Args:
        weeks: The days on which the weeks end (Fridays).
        alternates: The alternate days, with their times in ET.

    Returns:
        The pairs ``(week's end, release time)``, sorted, in UTC.
    """
    moved: dict[date, datetime] = {}
    for day, at in alternates.items():
        moment = datetime.combine(day, at, tzinfo=ET)
        usual = usual_day(day)
        moved[usual] = max(moved.get(usual, moment), moment)
    out = []
    for week in sorted(set(weeks)):
        thursday = week + timedelta(days=(THURSDAY - week.weekday()) % 7 or 7)
        usual_time = WINDOW if week < NGS_JOIN else USUAL
        moment = moved.get(thursday, datetime.combine(thursday, usual_time, tzinfo=ET))
        out.append((week, moment.astimezone(UTC)))
    return out


def history(text: str) -> list[tuple[date, float]]:
    """A series' weekly values from its history table.

    Args:
        text: The page (:data:`SERIES`' url).

    Returns:
        The pairs ``(week's end, value)``, sorted. A week that EIA marks as missing, such as
        "NA" or "W", is left out.
    """
    out = []
    for head, cells in markup.blocks(text, _ROW, _ROW_END):
        year, month = head.groups()
        for mm, dd, raw in _CELL.findall(cells):
            value = raw.replace("&nbsp;", "").replace(",", "").strip()
            if not re.fullmatch(r"-?\d+(\.\d+)?", value):
                continue
            # A week that ends in January can sit in December's row.
            shift = int(int(mm) < _MONTHS[month])
            out.append((date(int(year) + shift, int(mm), int(dd)), float(value)))
    return sorted(out)


@dataclass(frozen=True)
class Pages:
    """What one pull reads: the release days of each report, and each series' values.

    Attributes:
        released: Each report's pairs ``(week's end, release time in UTC)``.
        editions: Each symbol's values by the week's end (:data:`revisions.Editions`).
    """

    released: Mapping[str, list[tuple[date, datetime]]]
    editions: Mapping[str, revisions.Editions]


def _text(get: Get, url: str) -> str:
    """One page's text.

    Args:
        get: Reads one URL.
        url: The URL.

    Returns:
        The text. A byte that is not UTF-8 is replaced.
    """
    return get(url).decode(errors="replace")


def read(get: Get) -> Pages:
    """Read every page that the series need.

    Args:
        get: Reads one URL.

    Returns:
        The release days and the values.
    """
    latest = {symbol: dict(history(_text(get, s.url))) for symbol, s in SERIES.items()}
    editions: dict[str, revisions.Editions] = {
        symbol: {week: [(week, value)] for week, value in values.items()}
        for symbol, values in latest.items()
    }
    crude, storage = f"{WPSR}.crude", f"{NGS}.storage"
    editions[crude] = revisions.crude(latest[crude])
    first = revisions.first_values(get(revisions.WORKBOOK))
    editions[storage] = revisions.gas(dict(history(_text(get, NGS_BEFORE))), latest[storage], first)
    wpsr = [(week, datetime.combine(day, wpsr_time(day), tzinfo=ET).astimezone(UTC))
            for week, day in past_wpsr_releases() + wpsr_releases(_text(get, ARCHIVE))]  # fmt: skip
    alternates = dict(PAST_ALTERNATES) | schedule_alternates(_text(get, SCHEDULE))
    weeks = [week for week in editions[storage] if week >= NGS_FIRST]
    return Pages({WPSR: wpsr, NGS: ngs_releases(weeks, alternates)}, editions)


def bars(pages: Pages, report: str, series: str, now: datetime) -> list[Bar]:
    """One series' bars: a report's release days, or one of its numbers.

    Only releases that have passed are kept, because a day still to come could move. Two
    weeks came out at one time on 15 November 2023. Then the bar holds the later week, with
    its change from the week before it. A week that EIA revised has a bar for each of its values
    (:func:`revisions.bars`).

    Args:
        pages: What the pull read (:func:`read`).
        report: :data:`WPSR` or :data:`NGS`.
        series: :data:`RELEASE`, or a number of that report, such as "crude".
        now: The time of the pull.

    Returns:
        The bars, in the order of their time and then of :data:`KNOWN`.

    Raises:
        ValueError: The report has no such series.
    """
    symbol = f"{report}.{series}"
    if series != RELEASE and symbol not in SERIES:
        names = ", ".join([f"{WPSR}.{RELEASE}", f"{NGS}.{RELEASE}", *SERIES])
        raise ValueError(f"{symbol!r} is not one of {names}")
    released = {week: at for week, at in pages.released[report] if at <= now}
    if series == RELEASE:
        days = sorted(set(released.values()))
        return [Bar(at.isoformat(), {"released": 1.0,
                                     KNOWN: releases.known(at.astimezone(ET).date())})
                for at in days]  # fmt: skip
    editions = pages.editions[symbol]
    latest: dict[datetime, list[Bar]] = {}
    for week in sorted(editions.keys() & released.keys()):
        # A later week at one time takes the earlier one's place.
        latest[released[week]] = revisions.bars(week, editions, released)
    return [bar for at in sorted(latest) for bar in latest[at]]


_CACHE: dict[str, Pages] = {}  # the pages, by the hour they were read in


def load(get: Get, now: datetime) -> Pages:
    """Every page, read once an hour however many symbols a pull asks for.

    Args:
        get: Reads one URL.
        now: The time of the pull.

    Returns:
        The pages (:func:`read`).
    """
    hour = now.strftime("%Y-%m-%dT%H")
    if hour not in _CACHE:
        _CACHE.clear()
        _CACHE[hour] = read(get)
    return _CACHE[hour]


def pull(family: str, series: str) -> list[Bar]:
    """One series' bars now, from the pages read this hour (:func:`load`, :func:`bars`).

    Args:
        family: The report's family of symbols, such as "wpsr".
        series: The series in it, such as "crude".

    Returns:
        The bars.
    """
    now = datetime.now(UTC)
    return bars(load(fetch, now), family, series, now)
