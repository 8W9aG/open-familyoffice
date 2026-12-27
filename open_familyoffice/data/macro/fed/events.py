"""The Fed's scheduled events other than FOMC meetings, as point-in-time events (#1400).

:mod:`pages` reads the Fed's lists. This module turns them into the family :data:`FAMILY` of
``macro-calendar``. Every time is in ET:

- ``fed.beige_book`` is each Beige Book, at 14:00, from October 1996. The usual day is the
  Wednesday two weeks before the FOMC's week (:func:`usual`). Such a day follows from the
  FOMC's schedule, so it is known from 1 January of its year, as a meeting is
  (:mod:`fomc`). Any other day is known from 00:00 of the day before.
- ``fed.testimony`` is each day on which the chair testifies on the semiannual Monetary Policy
  Report, from 1996. ``first`` is 1 for the first of the report's hearings. Its time is when the
  text came out, which can be before the hearing.
- ``fed.jackson_hole`` is the chair's first speech at the Jackson Hole symposium each year.
- ``fed.speech`` is each speech by a member of the Board, from 1996. ``chair``, ``vice_chair`` and
  ``governor`` are the number of speeches at that time by each role.
- ``fed.stress_test`` is each release of the bank stress tests' results, from 2009. ``ccar`` is 1
  when it holds the results of the Comprehensive Capital Analysis and Review.
- ``fed.h41`` is each release of the balance sheet, H.4.1, at 16:30, from June 1996.
- ``fed.ahead`` is one bar for each weekday at 00:00. It has the weekdays to the next event of
  each kind in :data:`COUNTED` known then, or :data:`fomc.NONE_KNOWN`, as ``fomc.ahead`` has.

The lists don't say when a speech or a hearing was announced. The committees give a week's
notice of a hearing, and the Fed's calendar shows events days ahead. So testimony, the Jackson
Hole speech and an H.4.1 are known from 00:00 of the day before (:func:`releases.known`). Any
other speech is known only at its own time, and a speech with no time from the day after. A
stress test's day is known from the press release that announced it.

The lists give no times before late 2008. Testimony and the Jackson Hole speech are then at
:data:`USUAL_START`, an assumed time. So is the second hearing on each report.
"""

from __future__ import annotations

import urllib.request
from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime, time, timedelta

from labinacan.progress import Progress

from open_familyoffice.data.macro import fomc, refunding, releases
from open_familyoffice.data.macro.fed import pages
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

FAMILY = "fed"  # the family of symbols in macro-calendar
STRESS_TEST, SPEECH, H41, AHEAD = "stress_test", "speech", "h41", "ahead"
COUNTED = (pages.BEIGE_BOOK, pages.TESTIMONY, pages.JACKSON_HOLE, STRESS_TEST)
SERIES = (*COUNTED, SPEECH, H41, AHEAD)
HOST = "https://www.federalreserve.gov"
BEIGE_NEWEST = f"{HOST}/monetarypolicy/publications/beige-book-default.htm"
BEIGE_YEAR = f"{HOST}/monetarypolicy/beigebook{{year}}.htm"
LIST = f"{HOST}/newsevents/{{kind}}/{{year}}{{kind}}.htm"  # the speeches or testimony of a year
SPEECHES = f"{HOST}/json/ne-speeches.json"
HEARINGS = f"{HOST}/json/ne-testimony.json"
PRESS = f"{HOST}/json/ne-press.json"
CALENDAR = f"{HOST}/json/calendar.json"
H41_DATES = f"{HOST}/releases/h41/releaseDates.json"
START = 1996  # the first year of the lists
FEED = 2006  # the first year of the JSON feeds
COUNTED_FROM = date(1996, 10, 30)  # the first Beige Book listed, so the countdown's first day
BEIGE_AT = time(14, 0)
H41_AT = time(16, 30)
USUAL_START = time(10, 0)  # the usual time of a hearing and of the Jackson Hole speech
# The page of 2003 leaves out this Beige Book, whose own page the Fed still has.
UNLISTED = date(2003, 9, 3)
# The lists give each first day for a testimony (1998) and three H.4.1s. The documents themselves
# give the second.
MISDATED = {
    date(1998, 7, 24): date(1998, 7, 21),
    date(2005, 3, 5): date(2005, 3, 3),
    date(2016, 11, 18): date(2016, 11, 17),
    date(2019, 11, 28): date(2019, 11, 29),
}
# The FOMC's meeting of March 2020 was cancelled three days before, so its page leaves it out.
CANCELLED = date(2020, 3, 18)

Get = Callable[[str], str]  # reads one URL's text
Known = dict[date, float]  # the days of one kind of event, with when each was known


def fetch(url: str) -> str:
    """One page or feed of the Fed's site.

    Args:
        url: The page.

    Returns:
        Its text. Pages before 2006 can hold bytes that are not UTF-8, which are replaced.
    """
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed https host)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (fixed https host)
        page = web.read(response, url, fomc.PAGE_MAX)
    return page.decode(errors="replace").removeprefix("\ufeff")  # the feeds' byte order mark


def usual(meeting: date) -> date:
    """The usual day of the Beige Book for a meeting.

    Args:
        meeting: The last day of a scheduled FOMC meeting.

    Returns:
        The Wednesday two weeks before the Wednesday of the meeting's week.
    """
    return meeting + timedelta(days=2 - meeting.weekday() - 14)


def _moment(day: date, at: time) -> datetime:
    """A day and a time in New York.

    Args:
        day: The day.
        at: The time.

    Returns:
        The aware datetime.
    """
    return datetime.combine(day, at, tzinfo=ET)


def usual_days(get: Get, first: int) -> set[date]:
    """The usual days of the Beige Books (:func:`usual`), past and to come.

    Args:
        get: Reads one URL's text.
        first: The first year to read.

    Returns:
        The days, to the end of the FOMC's calendar.
    """
    years = [year for year in fomc.YEARS if year >= first]
    progress = Progress("FOMC years read", len(years))
    found = fomc.meetings(get(fomc.URL))
    for year in years:
        found += fomc.history(get(fomc.HISTORY.format(year=year)))
        progress.step()
    return {usual(m.last) for m in found if m.scheduled} | {usual(CANCELLED)}


def beige_known(days: Iterable[date], ruled: set[date]) -> Known:
    """When each Beige Book's day was known.

    Args:
        days: The days.
        ruled: The usual days (:func:`usual_days`).

    Returns:
        00:00 on 1 January of its year for a usual day, else 00:00 of the day before.
    """
    return {day: _moment(date(day.year, 1, 1), time(0)).timestamp() if day in ruled
            else releases.known(day) for day in days}  # fmt: skip


def beige_books(get: Get, first: int) -> list[date]:
    """Every Beige Book's day.

    Args:
        get: Reads one URL's text.
        first: The first year to read.

    Returns:
        The days, oldest first.
    """
    found = pages.beige_books(get(BEIGE_NEWEST))
    years = range(first, min(found))
    progress = Progress("Beige Book years read", len(years))
    for year in years:
        found |= pages.beige_books(get(BEIGE_YEAR.format(year=year)))
        progress.step()
    days = {day for year in found.values() for day in year}
    return sorted(days | {UNLISTED} if first <= UNLISTED.year else days)


def _remarks(get: Get, kind: str, first: int) -> list[pages.Remarks]:
    """Every speech, or all testimony.

    Args:
        get: Reads one URL's text.
        kind: "speech" or "testimony".
        first: The first year to read. The feed is read whole.

    Returns:
        The entries of each year's list and then of the feed.
    """
    years = range(first, FEED)
    progress = Progress(f"years of the Fed's {kind} read", len(years))
    found = []
    for year in years:
        found += pages.listed(get(LIST.format(kind=kind, year=year)))
        progress.step()
    return found + pages.remarks(get(SPEECHES if kind == SPEECH else HEARINGS))


def _hearings(get: Get, first: int) -> dict[date, tuple[time | None, bool]]:
    """The chair's hearings on the Monetary Policy Report (:func:`pages.hearings`).

    Args:
        get: Reads one URL's text.
        first: The first year to read.

    Returns:
        Each day, with its time or None, and whether it is the report's first.
    """
    found = [pages.Remarks(MISDATED.get(r.day, r.day), r.at, r.role, r.title, r.place)
             for r in _remarks(get, pages.TESTIMONY, first)]  # fmt: skip
    return pages.hearings(found)


def _tests(get: Get) -> list[pages.StressTest]:
    """Every release of the stress tests' results.

    Args:
        get: Reads one URL's text.

    Returns:
        The results, oldest first, with those announced and still to come.
    """
    return [*pages.PAST_TESTS, *pages.stress_tests(get(PRESS))]


def countdown(events: dict[str, Known], start: date, until: date) -> list[Bar]:
    """For each weekday, the weekdays to the next event of each kind known on that day.

    Args:
        events: Each kind's days, with when each was known.
        start: The first day.
        until: The last day.

    Returns:
        The bars, at 00:00 ET, with a field for each kind. It is 1 on the eve and 0 on the
        day. It is :data:`fomc.NONE_KNOWN` when no event is known.
    """
    out, day = [], start
    ordered = {kind: sorted(known.items()) for kind, known in events.items()}
    while day <= until:
        if day.weekday() < 5:
            midnight = _moment(day, time(0))
            now, fields = midnight.timestamp(), {}
            for kind, days in ordered.items():
                target = next((d for d, seen in days if d >= day and seen <= now), None)
                fields[kind] = float(fomc.NONE_KNOWN if target is None
                                     else fomc.weekdays(day, target))  # fmt: skip
            out.append(Bar(midnight.astimezone(UTC).isoformat(), fields))
        day += timedelta(days=1)
    return out


def ahead(get: Get, first: int, today: date) -> list[Bar]:
    """The countdown to the events that the lists hold and the calendar shows.

    Args:
        get: Reads one URL's text.
        first: The first year.
        today: The day of the pull, in New York.

    Returns:
        The bars (:func:`countdown`), from 1 January of the first year, or from
        :data:`COUNTED_FROM`. A stress test that came with no notice is left out.
    """
    coming = pages.upcoming(get(CALENDAR), today)
    ruled = usual_days(get, first)
    beige = {*beige_books(get, first), *coming[pages.BEIGE_BOOK]}
    # The calendar can still lack a Beige Book that the FOMC's schedule implies.
    week = timedelta(days=7)
    beige |= {day for day in ruled
              if day >= today and not any(abs(day - other) < week for other in beige)}  # fmt: skip
    hearings = {*_hearings(get, first), *coming[pages.TESTIMONY]}
    speeches = {*pages.jackson_hole(_remarks(get, SPEECH, first)), *coming[pages.JACKSON_HOLE]}
    events = {
        pages.BEIGE_BOOK: beige_known(beige, ruled),
        pages.TESTIMONY: {day: releases.known(day) for day in hearings},
        pages.JACKSON_HOLE: {day: releases.known(day) for day in speeches},
        STRESS_TEST: {t.day: t.announced.timestamp() for t in _tests(get) if t.announced},
    }
    return countdown(events, max(COUNTED_FROM, date(first, 1, 1)), today)


def speeches(found: list[pages.Remarks]) -> list[Bar]:
    """The Board's speeches as bars.

    Args:
        found: The speeches.

    Returns:
        One bar for each time, with the number of speeches by each role. A speech with no time
        is at 00:00 of its day, and is known from the day after.
    """
    out: dict[datetime, dict[str, float]] = {}
    for r in found:
        if r.role is None:
            continue
        at = _moment(r.day, r.at or time(0))
        known = at if r.at else _moment(r.day + timedelta(days=1), time(0))
        fields = out.setdefault(at, dict.fromkeys(pages.ROLES, 0.0) | {KNOWN: known.timestamp()})
        fields[r.role] += 1
    return [Bar(at.astimezone(UTC).isoformat(), out[at]) for at in sorted(out)]


def _bar(at: datetime, known: float, **fields: float) -> Bar:
    """One event that was released at a time.

    Args:
        at: Its time.
        known: When it was known, in seconds since 1970.
        fields: Its fields other than ``released``.

    Returns:
        The bar.
    """
    return Bar(at.astimezone(UTC).isoformat(), {"released": 1.0, **fields, KNOWN: known})


def _events(get: Get, series: str, first: int) -> list[Bar]:
    """One series' events, with any that are still to come.

    Args:
        get: Reads one URL's text.
        series: One of :data:`SERIES` other than ``ahead``.
        first: The first year to read.

    Returns:
        The bars, in time order.
    """
    if series == SPEECH:
        return speeches(_remarks(get, SPEECH, first))
    if series == pages.BEIGE_BOOK:
        known = beige_known(beige_books(get, first), usual_days(get, first))
        return [_bar(_moment(day, BEIGE_AT), seen) for day, seen in known.items()]
    if series == pages.TESTIMONY:
        return [_bar(_moment(day, at or USUAL_START), releases.known(day), first=float(start))
                for day, (at, start) in _hearings(get, first).items()]  # fmt: skip
    if series == pages.JACKSON_HOLE:
        found = pages.jackson_hole(_remarks(get, SPEECH, first))
        return [_bar(_moment(day, at or USUAL_START), releases.known(day))
                for day, at in found.items()]  # fmt: skip
    if series == H41:
        days = [MISDATED.get(day, day) for day in pages.balance_sheets(get(H41_DATES))]
        return [_bar(_moment(day, H41_AT), releases.known(day)) for day in days]
    return [_bar(t.at, (t.announced or t.at).timestamp(), ccar=float(t.ccar))
            for t in _tests(get) if t.at]  # fmt: skip


def bars(get: Get, series: str, last: str | None, now: datetime) -> list[Bar]:
    """One series' bars.

    Args:
        get: Reads one URL's text.
        series: One of :data:`SERIES`.
        last: The time of the newest bar that the store has, or None for the whole history.
        now: The time of the pull. An event still to come isn't kept, because it could move.

    Returns:
        The bars, in time order, from the year before the newest bar's. Each has
        :data:`KNOWN`, except in ``ahead``, whose bars are known at their own time.

    Raises:
        ValueError: There is no such series.
    """
    if series not in SERIES:
        raise ValueError(f"{series!r} is not one of {FAMILY}'s series: {', '.join(SERIES)}")
    first = START if last is None else max(START, datetime.fromisoformat(last).year - 1)
    if series == AHEAD:
        return ahead(get, first, now.astimezone(ET).date())
    since = _moment(date(first, 1, 1), time(0))
    return [bar for bar in _events(get, series, first)
            if since <= datetime.fromisoformat(bar.time) <= now]  # fmt: skip


def pull(series: str, last: str | None) -> list[Bar]:
    """One series' bars now. Each page is read once an hour (:func:`refunding.cached`).

    Args:
        series: One of :data:`SERIES`.
        last: The time of the newest bar that the store has, or None.

    Returns:
        The bars (:func:`bars`).
    """
    now = datetime.now(UTC)
    return bars(refunding.cached(fetch, now), series, last, now)
