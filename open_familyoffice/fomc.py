"""The FOMC's meetings, from the Federal Reserve's calendar page, as point-in-time events (#570).

The calendar page (:data:`URL`) lists each meeting from 2021 to the year ahead. A meeting has
its days, a mark for a Summary of Economic Projections, and the release of its minutes.
:func:`meetings` parses the page, and :func:`bars` gives the events of one series.

A scheduled meeting is known from the start of its year. The Fed publishes a year's
schedule months before, usually the summer before, but the page doesn't record the day. So
this rule is never early. An unscheduled meeting or a notation vote is known from the day
after it, and a meeting's minutes from the day after the meeting.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from open_familyoffice.store import KNOWN, Bar

URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
ET = ZoneInfo("America/New_York")
STATEMENT = time(14, 0)  # the statement's time, in ET, since 2013
SERIES = ("statement", "minutes")  # the symbols of the dataset's FOMC series
MONTHS = {m: n for n, m in enumerate(("January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"), 1)}  # fmt: skip
_YEAR = re.compile(r"(\d{4}) FOMC Meetings")
_MEETING = re.compile(r'fomc-meeting__month[^>]*>(.*?)</div>\s*'
                      r'<div class="fomc-meeting__date[^>]*>(.*?)</div>(.*?)'
                      r'(?=fomc-meeting__month|\d{4} FOMC Meetings|\Z)', re.S)  # fmt: skip
_RELEASED = re.compile(r"\(Released ([A-Z][a-z]+) (\d{1,2}), (\d{4})\)")


@dataclass(frozen=True)
class Meeting:
    """One FOMC meeting or notation vote.

    Attributes:
        first: Its first day.
        last: Its last day, when the statement comes out.
        scheduled: False for a notation vote or a meeting the page marks unscheduled.
        projections: Whether it has a Summary of Economic Projections.
        minutes: The day its minutes came out, or None before then.
    """

    first: date
    last: date
    scheduled: bool
    projections: bool
    minutes: date | None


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
    return Meeting(first, last, not unscheduled, "*" in days, minutes)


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


def bars(found: list[Meeting], series: str) -> list[Bar]:
    """One series' events as bars, each with its fields and when it was known.

    Args:
        found: The meetings (:func:`meetings`).
        series: ``statement`` for each meeting's statement, or ``minutes`` for each release.

    Returns:
        The bars, in time order. A statement has ``scheduled`` and ``projections``, 1 or 0,
        and a release of minutes has ``released``, 1.

    Raises:
        ValueError: The series isn't one of :data:`SERIES`.
    """
    if series not in SERIES:
        raise ValueError(f"unknown series {series!r}: one of {', '.join(SERIES)}")
    out = []
    for m in found:
        after = _et(m.last + timedelta(days=1), time(0)).timestamp()
        if series == "minutes":
            if m.minutes is not None:
                out.append(Bar(_utc(_et(m.minutes, STATEMENT)), {"released": 1.0, KNOWN: after}))
            continue
        at = _et(m.last, STATEMENT if m.scheduled else time(0))
        known = _et(date(m.last.year, 1, 1), time(0)).timestamp() if m.scheduled else after
        fields = {"scheduled": float(m.scheduled), "projections": float(m.projections)}
        out.append(Bar(_utc(at), fields | {KNOWN: known}))
    return sorted(out, key=lambda b: b.time)
