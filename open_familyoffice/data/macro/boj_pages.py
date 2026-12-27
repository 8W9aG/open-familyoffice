"""Read the Bank of Japan's pages for its policy meetings (#1399).

The list of each year's minutes (:data:`BOJ_MINUTES`), from 1998, holds every meeting that
was held. The schedule pages (:data:`BOJ_SCHEDULE`, :data:`BOJ_PAST`) add the latest
meetings and those to come. A meeting's decision came on its last day. Its time comes from
the list of statements (:data:`BOJ_STATEMENTS`) where it gives one, from 2008 to about 2015.
Other times are assumed: :data:`BOJ_ASSUMED`, later than any time that the list gives for a
scheduled meeting. The notices page (:data:`BOJ_NOTICES`) records each unscheduled meeting
that the Bank called from October 2008, and each change of the schedule.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from datetime import date, time, timedelta

from open_familyoffice.data.macro.bank_pages import (
    Get,
    captioned,
    cells,
    last_day,
    month,
    page_text,
)
from open_familyoffice.data.macro.central_banks import Decision

BOJ_MINUTES = "https://www.boj.or.jp/en/mopo/mpmsche_minu/minu_{year}/index.htm"
BOJ_STATEMENTS = "https://www.boj.or.jp/en/mopo/mpmdeci/state_{year}/index.htm"
BOJ_SCHEDULE = "https://www.boj.or.jp/en/mopo/mpmsche_minu/index.htm"
BOJ_PAST = "https://www.boj.or.jp/en/mopo/mpmsche_minu/past.htm"  # the schedules from 2010
BOJ_NOTICES = "https://www.boj.or.jp/en/mopo/mpmsche_minu/m_ref/index.htm"
BOJ_FIRST = 1998  # the first year of the BoJ's lists
BOJ_ASSUMED = time(16, 0)  # the time assumed when no page gives one, in JST
BOJ_CALLED = timedelta(days=7)  # the most days from a called meeting's notice to its end
DAY = re.compile(r"([A-Z][a-z]+)\.? (\d{1,2}), (\d{4})")  # such as "Sept. 18, 2008"
_ANNOUNCED = re.compile(r"Announced at (\d{1,2}):(\d{2}) ?([ap])\.? ?m", re.I)


def boj_minutes(page: str, year: int) -> list[date]:
    """The last days of the meetings on one year's list of the BoJ's minutes.

    Args:
        page: The list (:data:`BOJ_MINUTES`).
        year: Its year.

    Returns:
        The days. Each row gives the minutes' release and then the meeting's dates.
    """
    rows = cells(page[page.find("<table") : page.find("</table>")])
    return sorted({last_day(row[1].split("[")[0], year) for row in rows
                   if len(row) > 1 and row[1].startswith("Meeting")})  # fmt: skip


def boj_schedule(page: str) -> list[date]:
    """The last days of the meetings on the BoJ's schedule page, held and to come.

    Args:
        page: The page (:data:`BOJ_SCHEDULE`), with one table for each year.

    Returns:
        The days. A table's first cell of each row gives the meeting's dates.
    """
    out = set()
    for year, table in captioned(page):
        for row in cells(table):
            if re.match(r"[A-Z][a-z]+\.? \d", row[0]):
                out.add(last_day(row[0].split("[")[0], year))
    return sorted(out)


def boj_times(page: str) -> dict[date, time]:
    """The times in JST that one year's list of statements gives, by their day.

    Args:
        page: The list (:data:`BOJ_STATEMENTS`).

    Returns:
        Each day's latest "Announced at" time, so that no decision is put early.
    """
    out: dict[date, time] = {}
    for row in cells(page[page.find("<table") : page.find("</table>")]):
        day, at = DAY.match(row[0]), _ANNOUNCED.search(" ".join(row[1:]))
        if day is None or at is None:
            continue
        when = date(int(day.group(3)), month(day.group(1)), int(day.group(2)))
        hour = int(at.group(1)) % 12 + (12 if at.group(3).lower() == "p" else 0)
        found = time(hour, int(at.group(2)))
        out[when] = max(out.get(when, found), found)
    return out


def boj_notices(page: str) -> tuple[list[date], list[date]]:
    """The days of the BoJ's notices that call a meeting or change the schedule.

    Args:
        page: The notices page (:data:`BOJ_NOTICES`).

    Returns:
        The days of each "Calling of an Unscheduled Monetary Policy Meeting", and of each
        "Change in the Scheduled Dates of Monetary Policy Meetings".
    """
    called, changed = [], []
    for row in cells(page):
        day = DAY.match(row[0])
        if day is None or len(row) < 2:
            continue
        when = date(int(day.group(3)), month(day.group(1)), int(day.group(2)))
        if row[1].startswith("Calling of an Unscheduled Monetary Policy Meeting"):
            called.append(when)
        elif row[1].startswith("Change in the Scheduled Dates of Monetary Policy Meetings"):
            changed.append(when)
    return sorted(called), sorted(changed)


def boj_decisions(meetings: Iterable[date], times: dict[date, time], called: list[date],
                  changed: list[date]) -> list[Decision]:  # fmt: skip
    """The BoJ's decisions, from its meetings' last days and its notices.

    A meeting that ends on a call's day, or within :data:`BOJ_CALLED` days after it, is
    unscheduled. A
    scheduled meeting is known only from the day after the last change of the schedule
    before its last day. A meeting with no time takes :data:`BOJ_ASSUMED`, or 00:00 when it
    was unscheduled.

    Args:
        meetings: The last days of the meetings.
        times: The times that the statements give (:func:`boj_times`).
        called: The days of the calls (:func:`boj_notices`), and of the unscheduled
            meetings that no call records (:data:`UNSCHEDULED`).
        changed: The days of the changes of the schedule.

    Returns:
        The decisions, sorted.
    """
    out = []
    for day in sorted(set(meetings)):
        scheduled = not any(c <= day <= c + BOJ_CALLED for c in called)
        before = [c for c in changed if c < day]
        default = BOJ_ASSUMED if scheduled else None
        out.append(Decision(day, times.get(day, default), scheduled, max(before, default=None)))
    return out


def read(get: Get, year: int, listed: Iterable[date]) -> list[Decision]:
    """The BoJ's decisions, from every page, to ``year``.

    Args:
        get: Reads one URL's bytes.
        year: The last year whose lists are read.
        listed: The days of the unscheduled meetings that no call records.

    Returns:
        The decisions (:func:`boj_decisions`).
    """
    years = range(BOJ_FIRST, year + 1)
    lists = {y: page_text(get, BOJ_MINUTES.format(year=y)) for y in years}
    meetings = {d for y, text in lists.items() for d in boj_minutes(text, y)}
    for url in (BOJ_PAST, BOJ_SCHEDULE):
        meetings |= set(boj_schedule(page_text(get, url)))
    times: dict[date, time] = {}
    for y in years:
        times |= boj_times(page_text(get, BOJ_STATEMENTS.format(year=y)))
    called, changed = boj_notices(page_text(get, BOJ_NOTICES))
    return boj_decisions(meetings, times, [*called, *listed], changed)
