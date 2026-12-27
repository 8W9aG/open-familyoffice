"""The Federal Reserve's lists of its events other than FOMC meetings, read from its site (#1400).

Each function here reads one kind of page or feed. :mod:`events` builds the series from them.
The Fed keeps a page for each year of Beige Books, and one for each year of speeches and of
testimony to 2005. Feeds in JSON hold the speeches, testimony and press releases from 2006, and
the calendar with the events to come.
"""

from __future__ import annotations

import html
import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any

from open_familyoffice.data.macro import markup
from open_familyoffice.data.macro.fomc import ET, MONTHS

CHAIR = "chair"
ROLES = (CHAIR, "vice_chair", "governor")
BEIGE_BOOK, TESTIMONY, JACKSON_HOLE = "beige_book", "testimony", "jackson_hole"
SAME_REPORT = timedelta(days=45)  # one report's two hearings are at most this far apart

_BEIGE = re.compile(r'id="year">\s*(\d{4})|<td>\s*([A-Z][a-z]+) (\d{1,2})\b')
_LONG = r"([A-Z][a-z]+ \d{1,2}, \d{4})"  # a day, such as "July 21, 2005"
_DAY = re.compile(_LONG)
_ITEM = re.compile(rf"\s*{_LONG}")
# The start of a speaker's title. "Vice Chair for Supervision" is a vice chair.
_ROLE = re.compile(r"\s*(Vice Chair|Chair|Governor)")
_HOLE = re.compile(r"Jackson Hole")
# The semiannual report's titles. A follow-up hearing, as in April 2003, is not one.
_REPORT = re.compile(r"^(?!Follow-up).*(?:semiannual|midyear|report on monetary policy)", re.I)
_ANNOUNCED = re.compile(r"stress tests?.* will be released (?:on )?[A-Z][a-z]+day, "
                        r"([A-Z][a-z]+) (\d{1,2})")  # fmt: skip
_TESTED = re.compile(r"stress test", re.I)
_CCAR = "Comprehensive Capital Analysis and Review"


@dataclass(frozen=True)
class Remarks:
    """One speech, or one testimony.

    Attributes:
        day: Its day.
        at: Its time in ET, or None when the list gives none, as before late 2008.
        role: The speaker's role, one of :data:`ROLES`, or None for anyone else.
        title: Its title.
        place: Where it was given, with the list's note on it.
    """

    day: date
    at: time | None
    role: str | None
    title: str
    place: str


@dataclass(frozen=True)
class StressTest:
    """One release of the bank stress tests' results.

    Attributes:
        at: When the results came out, or None when they are still to come.
        day: The day of the results.
        announced: When the Fed announced that day, or None when it gave no notice.
        ccar: Whether they hold the Comprehensive Capital Analysis and Review's results.
    """

    at: datetime | None
    day: date
    announced: datetime | None
    ccar: bool


def _et(*when: int) -> datetime:
    """A moment in New York.

    Args:
        when: The year, the month, the day, the hour and the minute.

    Returns:
        The aware datetime.
    """
    return datetime(*when, tzinfo=ET)  # type: ignore[arg-type, misc]  # five numbers


# The results to 2019. Their announcements' titles name no day, so each was read once by hand.
PAST_TESTS = tuple(StressTest(at, at.date(), told, ccar) for at, told, ccar in (
    (_et(2009, 5, 7, 17, 0), _et(2009, 5, 6, 17, 15), False),
    (_et(2012, 3, 13, 16, 30), None, True),
    (_et(2013, 3, 7, 16, 30), _et(2013, 1, 28, 14, 0), False),
    (_et(2013, 3, 14, 16, 30), _et(2013, 1, 28, 14, 0), True),
    (_et(2014, 3, 20, 16, 0), _et(2014, 2, 25, 14, 0), False),
    (_et(2014, 3, 26, 16, 0), _et(2014, 2, 25, 14, 0), True),
    (_et(2015, 3, 5, 16, 30), _et(2015, 2, 12, 14, 0), False),
    (_et(2015, 3, 11, 16, 30), _et(2015, 2, 12, 14, 0), True),
    (_et(2016, 6, 23, 16, 30), _et(2016, 6, 2, 16, 30), False),
    (_et(2016, 6, 29, 16, 30), _et(2016, 6, 2, 16, 30), True),
    (_et(2017, 6, 22, 16, 30), _et(2017, 6, 1, 13, 30), False),
    (_et(2017, 6, 28, 16, 30), _et(2017, 6, 1, 13, 30), True),
    (_et(2018, 6, 21, 16, 30), _et(2018, 6, 7, 16, 30), False),
    (_et(2018, 6, 28, 16, 30), _et(2018, 6, 7, 16, 30), True),
    (_et(2019, 6, 21, 16, 30), _et(2019, 5, 31, 14, 30), False),
    (_et(2019, 6, 27, 16, 30), _et(2019, 5, 31, 14, 30), True),
))  # fmt: skip


def _text(fragment: str) -> str:
    """A fragment of HTML as plain text on one line.

    Args:
        fragment: The HTML.

    Returns:
        The text.
    """
    return " ".join(html.unescape(markup.untagged(fragment)).split())


def _long(day: str) -> date:
    """A day written in full.

    Args:
        day: Such as "July 21, 2005".

    Returns:
        The day.
    """
    return datetime.strptime(day, "%B %d, %Y").date()  # noqa: DTZ007 (a day has no zone)


def beige_books(page: str) -> dict[int, list[date]]:
    """The Beige Books on a year's page, or on the page of the newest ones.

    Args:
        page: The page's HTML.

    Returns:
        Each year on the page, with its days.

    Raises:
        ValueError: The page gives no year, so its markup changed.
    """
    out: dict[int, list[date]] = {}
    year = 0  # pragma: no mutate, equivalent: any false value
    for heading, month, day in _BEIGE.findall(page):
        if heading:
            year = int(heading)
            out[year] = []
        elif year and month in MONTHS:
            out[year].append(date(year, MONTHS[month], int(day)))
    if not out:
        raise ValueError("a Beige Book page gives no year")
    return out


def _role(speaker: str) -> str | None:
    """A speaker's role.

    Args:
        speaker: The role and the name, such as "Vice Chair Lael Brainard".

    Returns:
        One of :data:`ROLES`, or None for staff and others.
    """
    found = _ROLE.match(speaker)
    return found and found[1].lower().replace(" ", "_")


def listed(page: str) -> list[Remarks]:
    """The speeches, or the testimony, on the page of one year to 2005.

    Args:
        page: The page's HTML.

    Returns:
        Its entries, with no times.

    Raises:
        ValueError: The page has no entry, or one that can't be read.
    """
    out = []
    for item in page.partition("<!-- for old years -->")[2].split("<li>")[1:]:
        day = _ITEM.match(item)
        parts = [re.search(rf'<div class="{name}">(.*?)</div>', item, re.S)
                 for name in ("speaker", "title", "location")]  # fmt: skip
        if day is None or None in parts:
            raise ValueError(f"can't read an entry of the Fed's list: {_text(item)[:80]!r}")
        speaker, title, place = (_text(part[1]) for part in parts if part)
        out.append(Remarks(_long(day[1]), None, _role(speaker), title, place))
    if not out:
        raise ValueError("a list of the Fed's speeches or testimony has no entry")
    return out


def _rows(feed: str) -> list[dict[str, Any]]:
    """A JSON feed's entries. Its last entry holds only the feed's own date.

    Args:
        feed: The JSON.

    Returns:
        The entries that have a day.
    """
    return [row for row in json.loads(feed) if "d" in row]


def _when(stamp: str) -> tuple[date, time | None]:
    """A feed's day and time.

    Args:
        stamp: Such as "12/18/2026 11:00:00 AM", or a day alone.

    Returns:
        The day, and its time in ET or None.
    """
    day, _, at = stamp.partition(" ")
    clock = datetime.strptime(at, "%I:%M:%S %p").time() if at else None  # noqa: DTZ007 (ET)
    return datetime.strptime(day, "%m/%d/%Y").date(), clock  # noqa: DTZ007 (a day has no zone)


def remarks(feed: str) -> list[Remarks]:
    """The speeches, or the testimony, in a feed from 2006.

    Args:
        feed: The feed's JSON.

    Returns:
        Its entries. An entry's place ends with the feed's note on it.
    """
    return [Remarks(*_when(row["d"]), _role(row["s"]), _text(row["t"]),
                    f"{_text(row['lo'])} {_text(row['a'])}")
            for row in _rows(feed)]  # fmt: skip


def hearings(found: list[Remarks]) -> dict[date, tuple[time | None, bool]]:
    """The days on which the chair testified on the semiannual Monetary Policy Report.

    Args:
        found: The testimony (:func:`listed`, :func:`remarks`).

    Returns:
        Each day with its time, or None, and whether it is the report's first hearing. The
        entry of the first hearing names the day of the second, whose time is not given.
    """
    days: dict[date, time | None] = {}
    for r in found:
        if r.role == CHAIR and _REPORT.search(r.title):
            for named in _DAY.findall(r.place):
                days.setdefault(_long(named))
            days[r.day] = r.at
    out: dict[date, tuple[time | None, bool]] = {}
    before = date.min
    for day in sorted(days):
        out[day] = (days[day], day - before > SAME_REPORT)
        before = day
    return out


def jackson_hole(found: list[Remarks]) -> dict[date, time | None]:
    """The chair's first speech at each Jackson Hole symposium.

    Args:
        found: The speeches (:func:`listed`, :func:`remarks`).

    Returns:
        Each speech's day, with its time or None. A year when the chair didn't speak has none.
    """
    out: dict[int, Remarks] = {}
    for r in sorted(found, key=lambda r: r.day):
        if r.role == CHAIR and _HOLE.search(r.place):
            out.setdefault(r.day.year, r)
    return {r.day: r.at for r in out.values()}


def stress_tests(feed: str) -> list[StressTest]:
    """The releases of the stress tests' results since 2020, from the press releases.

    Args:
        feed: The JSON feed of the press releases.

    Returns:
        The results whose day a release announced, oldest first. One still to come has no
        time.

    Raises:
        ValueError: Later releases came out, but none on the announced day is on stress tests.
    """
    rows = []
    for row in _rows(feed):
        day, at = _when(row["d"])
        rows.append((datetime.combine(day, at or time(0), tzinfo=ET), _text(row["t"])))
    rows.sort()
    out = []
    for told, title in rows:
        if (named := _ANNOUNCED.search(title)) is None:
            continue
        day = date(told.year, MONTHS[named[1]], int(named[2]))
        came = [at for at, text in rows if at.date() == day and _TESTED.search(text)]
        if not came and rows[-1][0].date() > day:
            raise ValueError(f"no stress test results came out on {day}, the announced day")
        out.append(StressTest(came[0] if came else None, day, told, _CCAR in title))
    return out


def balance_sheets(feed: str) -> list[date]:
    """The days on which the H.4.1 came out.

    Args:
        feed: The release's JSON list of its dates.

    Returns:
        The days, oldest first.
    """
    return sorted({datetime.strptime(day, "%Y%m%d").date()  # noqa: DTZ007 (a day has no zone)
                   for year in json.loads(feed) for month in year["Months"]
                   for day in month["Dates"]})  # fmt: skip


def _kinds(event: dict[str, str]) -> Iterator[str]:
    """The kinds of event that an entry of the calendar is, of those in the countdown.

    Args:
        event: The entry.

    Yields:
        :data:`BEIGE_BOOK`, :data:`TESTIMONY` or :data:`JACKSON_HOLE`.
    """
    kind = event["type"]
    about = event.get("description", "")  # pragma: no mutate, equivalent: matches nothing
    place = event.get("location", "")  # pragma: no mutate, equivalent: matches nothing
    # A title is such as "Testimony - Chair Jerome H. Powell", or has "--" with no spaces.
    chair = _role(re.split(r" - |--", event["title"])[-1]) == CHAIR
    if kind == "Beige":
        yield BEIGE_BOOK
    elif kind == "Testimony" and chair and _REPORT.search(about):
        yield TESTIMONY
    elif kind == "Speeches" and chair and _HOLE.search(place):
        yield JACKSON_HOLE


def upcoming(feed: str, today: date) -> dict[str, set[date]]:
    """The events of the countdown that the Fed's calendar lists from today on.

    Args:
        feed: The calendar's JSON.
        today: The day of the pull, in New York.

    Returns:
        The days of each kind, for :data:`BEIGE_BOOK`, :data:`TESTIMONY` and
        :data:`JACKSON_HOLE`.
    """
    out: dict[str, set[date]] = {kind: set() for kind in (BEIGE_BOOK, TESTIMONY, JACKSON_HOLE)}
    for event in json.loads(feed)["events"]:
        for kind in _kinds(event) if event.get("month") else ():
            year, month = map(int, event["month"].split("-"))
            days = {date(year, month, int(day)) for day in event["days"].split(",")}
            out[kind] |= {day for day in days if day >= today}
    return out
