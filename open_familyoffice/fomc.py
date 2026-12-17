"""The FOMC's meetings, from the Federal Reserve's pages, as point-in-time events (#570, #576).

The calendar page (:data:`URL`) lists each meeting from 2021 to the year ahead. A page for
each year from 1936 to 2020 (:data:`HISTORY`) lists that year's meetings and calls. A
meeting has its days, a mark for a Summary of Economic Projections, and the release of its
minutes. :func:`meetings` and :func:`history` parse the pages. :func:`fetch` reads them
all, and :func:`bars` gives the events of one series.

The FOMC has announced its decision on the day only since 4 February 1994
(:data:`FIRST_ANNOUNCED`). Its statement came at about 14:15 ET to 2012, and at 14:00 since
2013 (:func:`statement_time`). An earlier meeting's statement bar has ``statement`` 0.

A scheduled meeting is known from the start of its year. The Fed publishes a year's
schedule months before, usually the summer before, but the page doesn't record the day. So
this rule is never early. An unscheduled meeting or a notation vote is known from the day
after it, and a meeting's minutes from the day after the meeting.

A rule sees only bars whose time has passed, so on the eve of a meeting it can't see the
statement bar. :func:`ahead` gives a series that it can see (#820). For each weekday, it gives
the number of weekdays to the next scheduled statement known on that day.
"""

from __future__ import annotations

import html
import re
import urllib.request
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from open_familyoffice.data.markets import web
from open_familyoffice.store import KNOWN, Bar

URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
HISTORY = "https://www.federalreserve.gov/monetarypolicy/fomchistorical{year}.htm"
YEARS = range(1936, 2021)  # the years of the historical pages, before the calendar page's
ET = ZoneInfo("America/New_York")
STATEMENT = time(14, 0)  # the statement's time, in ET, since 2013
EARLY = time(14, 15)  # the statement's time, in ET, from 1994 to 2012
FIRST_ANNOUNCED = date(1994, 2, 4)  # the first decision that the FOMC announced on the day
SERIES = ("statement", "minutes", "ahead")  # the symbols of the dataset's FOMC series
SCHEDULED = "scheduled"  # the field that is 1 for a meeting on the calendar, 0 for one called
NONE_KNOWN = 999  # fomc.ahead's days when no scheduled statement is known yet
PAGE_MAX = 16 * 1024 * 1024  # the most bytes a calendar page may have: each is under 1 MB
MONTHS = {m: n for n, m in enumerate(("January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"), 1)}  # fmt: skip
_YEAR = re.compile(r"(\d{4}) FOMC Meetings")
_MEETING = re.compile(r'fomc-meeting__month[^>]*>(.*?)</div>\s*'
                      r'<div class="fomc-meeting__date[^>]*>(.*?)</div>(.*?)'
                      r'(?=fomc-meeting__month|\d{4} FOMC Meetings|\Z)', re.S)  # fmt: skip
_RELEASED = re.compile(r"\(Released ([A-Z][a-z]+) (\d{1,2}), (\d{4})\)")
# A historical panel's minutes. Its statement can have a "(Released <date>)" of its own.
_MINUTES = re.compile(r"Minutes \(Released ([A-Z][a-z]+) (\d{1,2}), (\d{4})\)")
_HEADING = re.compile(r"<h5[^>]*>(.*?)</h5>", re.S)  # a historical page's event headings
# A historical heading. It has a month, maybe a second month, and a first day. Then it can
# have a last day with its month, and more days. Then it has its kind and its year.
_TITLE = re.compile(r"^([A-Z][a-z]+)(?:/([A-Z][a-z]+))? (\d{1,2})"
                    r"(?:\s*-\s*(?:([A-Z][a-z]+) )?(\d{1,2}))?((?:,(?: and)? \d{1,2})*)"
                    r"(.*?) - (\d{4})$")  # fmt: skip


@dataclass(frozen=True)
class Meeting:
    """One FOMC meeting or notation vote.

    Attributes:
        first: Its first day.
        last: Its last day, when the statement comes out.
        scheduled: False for a notation vote or a meeting the page marks unscheduled.
        projections: Whether it has a Summary of Economic Projections.
        minutes: The day its minutes came out, or None before then.
        announced: The time of its statement in ET, or None: an unscheduled event, whose
            time the pages don't give, or a meeting before :data:`FIRST_ANNOUNCED`.
    """

    first: date
    last: date
    scheduled: bool
    projections: bool
    minutes: date | None
    announced: time | None = None


def _text(fragment: str) -> str:
    """A fragment of HTML as plain text, its whitespace collapsed.

    Args:
        fragment: The HTML.

    Returns:
        The text.
    """
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def meetings(page: str) -> list[Meeting]:
    """The meetings on the calendar page, in the page's order.

    Args:
        page: The page's HTML.

    Returns:
        Each meeting under a year's heading. :func:`_meeting` raises ValueError when a
        meeting's month or days can't be read.
    """
    found = []
    starts = [(m.start(), int(m.group(1))) for m in _YEAR.finditer(page)]
    for n, (start, year) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(page)
        for month, days, rest in _MEETING.findall(page[start:end]):
            found.append(_meeting(year, _text(month), _text(days), rest))
    return found


def _meeting(year: int, month: str, days: str, rest: str) -> Meeting:
    """One meeting from its row's cells.

    Args:
        year: The year of its heading.
        month: Its month, such as "March", or two for a meeting across them, such as "Apr/May".
        days: Its days, such as "17-18*", "30-1" or "22 (notation vote)".
        rest: The rest of its row, which may give the minutes' release.

    Returns:
        The meeting.

    Raises:
        ValueError: The month or the days can't be read.
    """
    names = month.split("/")
    numbers = re.match(r"(\d{1,2})(?:-(\d{1,2}))?", days)
    found = [next((n for name, n in MONTHS.items() if name.startswith(m)), None) for m in names]
    if numbers is None or None in found:
        raise ValueError(f"can't read the meeting {month!r} {days!r} of {year}")
    first_day, last_day = int(numbers.group(1)), int(numbers.group(2) or numbers.group(1))
    first = date(year, found[0], first_day)  # type: ignore[arg-type]  # checked above
    last = date(year, found[-1], last_day)  # type: ignore[arg-type]  # checked above
    released = _RELEASED.search(_text(rest))
    minutes = None
    if released:
        minutes = date(int(released.group(3)), MONTHS[released.group(1)], int(released.group(2)))
    unscheduled = "notation vote" in days or "unscheduled" in days.lower()
    announced = None if unscheduled else statement_time(last)
    return Meeting(first, last, not unscheduled, "*" in days, minutes, announced)


def _month(name: str) -> int:
    """A month's number from its name, or from its first three letters, such as "Feb".

    Args:
        name: The name.

    Returns:
        The month, from 1 to 12.

    Raises:
        ValueError: The name is no month's.
    """
    for full, number in MONTHS.items():
        if len(name) >= 3 and full.startswith(name):
            return number
    raise ValueError(f"no month is called {name!r}")


def statement_time(last: date) -> time | None:
    """When a scheduled meeting's statement came out, in ET, by the era of its last day.

    Args:
        last: The meeting's last day.

    Returns:
        None before :data:`FIRST_ANNOUNCED`, :data:`EARLY` to 2012, else :data:`STATEMENT`.
    """
    if last < FIRST_ANNOUNCED:
        return None
    return EARLY if last.year <= 2012 else STATEMENT


def history(page: str) -> list[Meeting]:
    """The meetings, calls and notation votes on one year's historical page, in its order.

    Only a plain "Meeting" is scheduled. A cancelled meeting is left out. A panel gives the
    minutes' release as "Minutes (Released <date>)", and projections as "SEP". A call's
    minutes that came out with a meeting's ("See end of minutes of ...") have no date here,
    and that meeting's release holds them.

    Args:
        page: The page's HTML (:data:`HISTORY`).

    Returns:
        The meetings. :func:`_events` raises ValueError when a heading can't be read.
    """
    found = []
    parts = _HEADING.split(page)  # the text before the first heading, then heading and panel
    pairs = zip(parts[1::2], parts[2::2], strict=True)  # pragma: no mutate, equivalent: one group
    for heading, panel in pairs:
        found += _events(_text(heading), _text(panel))
    return found


def _events(title: str, text: str) -> list[Meeting]:
    """The events of one heading on a historical page, with its panel.

    Args:
        title: The heading, such as "April/May 30-1 Meeting - 2013". It can name several
            days, such as "October 21, 22, and 23 Conference Calls - 1987".
        text: Its panel, as text.

    Returns:
        One event, or one for each day of a heading that lists several calls. None for a
        cancelled meeting.

    Raises:
        ValueError: The heading can't be read.
    """
    match = _TITLE.match(title)
    if match is None:
        raise ValueError(f"can't read the heading {title!r}")
    month, across, day, other, end, more, kind, year = match.groups()
    if "(cancelled)" in kind:
        return []
    released = _MINUTES.search(text)
    minutes = None
    if released:
        when = released.groups()
        minutes = date(int(when[2]), _month(when[0]), int(when[1]))
    scheduled = kind.strip() == "Meeting"
    projections = re.search(r"\bSEP\b", text) is not None
    first = date(int(year), _month(month), int(day))
    last = date(int(year), _month(other or across or month), int(end or day))
    days = [(first, last)] + [(d, d) for d in
            (first.replace(day=int(n)) for n in re.findall(r"\d+", more))]  # fmt: skip
    return [Meeting(a, b, scheduled, projections, minutes,
                    statement_time(b) if scheduled else None) for a, b in days]  # fmt: skip


def _read(url: str) -> str:
    """One of the Fed's pages, as text.

    Args:
        url: The page.

    Returns:
        Its HTML.

    Raises:
        ValueError: The page is larger than :data:`PAGE_MAX`.
    """
    # A generic client name, with no contact.
    headers = {
        "User-Agent": "open-familyoffice"  # pragma: no mutate, equivalent: urllib normalises case
    }  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        page = web.read(response, url, PAGE_MAX)
    return page.decode("utf-8")  # pragma: no mutate (a codec's case)


def fetch() -> list[Meeting]:
    """Every meeting, from each year's historical page and then the calendar page.

    Returns:
        The meetings from 1936 to the year ahead.
    """
    found = [m for year in YEARS for m in history(_read(HISTORY.format(year=year)))]
    return found + meetings(_read(URL))


def _et(day: date, at: time) -> datetime:
    """A day and a time in New York, as an aware datetime.

    Args:
        day: The day.
        at: The time, in ET.

    Returns:
        The moment.
    """
    return datetime.combine(day, at, tzinfo=ET)


def _utc(moment: datetime) -> str:
    """A moment in the store's form: ISO 8601 in UTC.

    Args:
        moment: An aware datetime.

    Returns:
        The time, with "+00:00".
    """
    return moment.astimezone(UTC).isoformat()


def _after(day: date) -> float:
    """The start of the day after a day, in New York, as a POSIX time.

    Args:
        day: The day.

    Returns:
        The time.
    """
    return _et(day + timedelta(days=1), time(0)).timestamp()


def bars(found: list[Meeting], series: str, until: date | None = None) -> list[Bar]:
    """One series' events as bars, each with its fields and when it was known.

    Args:
        found: The meetings (:func:`meetings`).
        series: ``statement`` for each meeting's statement, ``minutes`` for each release, or
            ``ahead`` for the countdown to the next statement (:func:`ahead`).
        until: The last day of ``ahead``. The default is today in New York.

    Returns:
        The bars, in time order. A statement has ``scheduled`` and ``projections``, 1 or 0,
        and a release of minutes has ``released``, 1. A statement also has ``statement``: 0
        before :data:`FIRST_ANNOUNCED`, when no decision was announced on the day. Each day
        of release is one bar, however many meetings' minutes it holds.

    Raises:
        ValueError: The series isn't one of :data:`SERIES`.
    """
    if series not in SERIES:
        raise ValueError(f"unknown series {series!r}: one of {', '.join(SERIES)}")
    if series == "ahead":
        return ahead(found, until or datetime.now(ET).date())
    if series == "minutes":
        # One release can hold several meetings' minutes, as on 9 October 2007. It is known
        # from the day after the last of them.
        last: dict[date, date] = {}
        for m in found:
            if m.minutes is not None:
                last[m.minutes] = max(last.get(m.minutes, m.last), m.last)
        return [Bar(_utc(_et(day, STATEMENT)), {"released": 1.0, KNOWN: _after(end)})
                for day, end in sorted(last.items())]  # fmt: skip
    out = []
    for m in found:
        after = _after(m.last)
        at = _et(m.last, m.announced or time(0))
        known = _et(date(m.last.year, 1, 1), time(0)).timestamp() if m.scheduled else after
        fields = {SCHEDULED: float(m.scheduled), "projections": float(m.projections),
                  "statement": float(m.last >= FIRST_ANNOUNCED)}  # fmt: skip
        out.append(Bar(_utc(at), fields | {KNOWN: known}))
    return sorted(out, key=lambda b: b.time)


def weekdays(start: date, end: date) -> int:
    """The weekdays after ``start``, up to and including ``end``.

    Args:
        start: The first day, not counted.
        end: The last day, counted if it is a weekday.

    Returns:
        The count, 0 when ``end`` isn't after ``start``.
    """
    return sum(1 for k in range(1, (end - start).days + 1)
               if (start + timedelta(days=k)).weekday() < 5)  # fmt: skip


def ahead(found: list[Meeting], until: date) -> list[Bar]:
    """For each weekday, the weekdays to the next scheduled statement known on that day.

    A bar is stamped 00:00 ET, as a Yahoo daily bar is, from :data:`FIRST_ANNOUNCED` to
    ``until``. Its ``days`` is 1 on the eve of a statement and 0 on its day. A scheduled
    meeting is known from 1 January of its year, so the next year's first meeting isn't
    known in late December. Then ``days`` is :data:`NONE_KNOWN`. An unscheduled meeting is
    never known ahead, so it is left out. The bars have no ``KNOWN`` field: each is known at
    its own time (``fetchers.BACKFILL``), and a revision when the tick sees it.

    Args:
        found: The meetings (:func:`meetings`).
        until: The last day.

    Returns:
        The bars, in time order, each with ``days``.
    """
    statements = sorted({m.last for m in found if m.scheduled})
    out, i, day = [], 0, FIRST_ANNOUNCED
    while day <= until:
        while i < len(statements) and statements[i] < day:
            i += 1
        if day.weekday() < 5:
            known = i < len(statements) and statements[i].year == day.year
            days = weekdays(day, statements[i]) if known else NONE_KNOWN
            out.append(Bar(_utc(_et(day, time(0))), {"days": float(days)}))
        day += timedelta(days=1)
    return out
