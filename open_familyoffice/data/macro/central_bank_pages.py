"""Read each central bank's pages for its policy decisions, past and to come (#1399).

:mod:`central_banks` turns the decisions into bars. Each bank's record:

- **ECB.** Each year's list of decisions (:data:`ECB_YEAR`) from March 1999. The
  Governing Council's calendar (:data:`ECB_CALENDAR`) gives the meetings to come. A
  decision came at 13:45 CET. From 21 July 2022 it came at 14:15 CET (:data:`ECB_LATER`),
  as the ECB said on 27 June 2022. The press conference followed at 14:30, then at 14:45.
  A new year's list has no page before the year's first decision (:func:`ecb_listed`).
- **Bank of England.** The MPC's voting history (:data:`BOE_VOTES`) from 6 June 1997, and
  its page of dates (:data:`BOE_DATES`). Each decision came at 12:00 London time. The
  spreadsheet gives the day of the vote. From 2013 to July 2015, six votes came before
  their announcements, by a day or by more around an election. :data:`BOE_ANNOUNCED` gives
  the days of those announcements, read once from the Bank's news pages.
- **Bank of Japan.** :mod:`boj_pages` reads its pages.
- **Bank of Canada.** The RSS feed of its press releases (:data:`BOC_RELEASES`) from its
  first fixed announcement day, in December 2000. The RSS feed of its upcoming events
  (:data:`BOC_SCHEDULE`) gives the schedule. The Bank's HTML pages refuse the pull with
  HTTP 403 since December 2026, and its feeds don't (#2898). A decision came at 09:00 ET.
  It came at 10:00 from 23 January 2013, and at 09:45 from 24 January 2024, as the Bank's
  releases said.
- **Reserve Bank of Australia.** Each year's list of decisions (:data:`RBA_YEAR`) from
  2008, and the board's schedule (:data:`RBA_SCHEDULE`). Before December 2007, the Bank
  released a statement only when the rate changed. So the meetings of earlier years are
  not known here. Each decision came at 14:30 Sydney time. A new year's list has no page
  before the year's first decision (:func:`rba_listed`).

The unscheduled decisions are listed here (:data:`UNSCHEDULED`) for the banks whose pages
don't mark them. Every page is the bank's own public record.
"""

from __future__ import annotations

import html
import re
import urllib.error
from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime, time, timedelta

from open_familyoffice.data import markup
from open_familyoffice.data.macro import boj_pages
from open_familyoffice.data.macro.bank_pages import (
    Get,
    captioned,
    cells,
    fetch,
    last_day,
    month,
    page_text,
    plain,
)
from open_familyoffice.data.macro.central_banks import BOC, BOE, BOJ, ECB, RBA, Decision
from open_familyoffice.data.markets import aqr

ECB_YEAR = "https://www.ecb.europa.eu/press/govcdec/mopo/{year}/html/index_include.en.html"
ECB_CALENDAR = "https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html"
ECB_FIRST = 1999  # the first year of the ECB's list
ECB_OPENS = 2  # the last month that a year's first meeting can be in; the second is in March
ECB_EARLY, ECB_LATE = time(13, 45), time(14, 15)  # the decision's time in CET
ECB_LATER = date(2022, 7, 21)  # the first decision at ECB_LATE
BOE_VOTES = "https://www.bankofengland.co.uk/-/media/boe/files/monetary-policy-summary-and-minutes/mpcvoting.xlsx"
BOE_SHEET = "Bank Rate Decisions"
BOE_DATES = "https://www.bankofengland.co.uk/monetary-policy/upcoming-mpc-dates"
BOE_TIME = time(12, 0)
# The day of each vote in BOE_VOTES that came before its announcement, and the day of the
# announcement. The Bank's news page of each gives the day: news/<year>/<month>/mpc-<...>.
BOE_ANNOUNCED = {
    date(2013, 10, 9): date(2013, 10, 10), date(2014, 4, 9): date(2014, 4, 10),
    date(2014, 10, 8): date(2014, 10, 9), date(2015, 5, 8): date(2015, 5, 11),
    date(2015, 6, 3): date(2015, 6, 4), date(2015, 7, 8): date(2015, 7, 9),
}  # fmt: skip
BOC_RELEASES = "https://www.bankofcanada.ca/content_type/press-releases/feed/?paged={page}"
BOC_SCHEDULE = "https://www.bankofcanada.ca/content_type/upcoming-events/feed/?paged={page}"
BOC_FIRST = date(2000, 12, 1)  # the fixed announcement days began in December 2000
BOC_PAGES = 200  # the most pages of a feed read, far more than each feed has
BOC_TIMES = ((date(2024, 1, 24), time(9, 45)), (date(2013, 1, 23), time(10, 0)))
BOC_EARLY = time(9, 0)
RBA_YEAR = "https://www.rba.gov.au/monetary-policy/int-rate-decisions/{year}/"
RBA_SCHEDULE = "https://www.rba.gov.au/schedules-events/board-meeting-schedules.html"
RBA_FIRST = 2008  # the first full year of a release after every meeting
RBA_TIME = time(14, 30)
# The unscheduled decisions of the banks whose pages don't mark them. Each was a cut
# between meetings: after 11 September 2001, on 8 October 2008 with other banks, and in
# March 2020. The BoJ's list has two kinds. The first is its meetings outside the schedule
# that no notice records. These are the dollar swap lines of September 2008 and 30
# November 2011. The second is its meetings that a change on the day moved or cut to one
# day. These are 14 March and 4 August 2011, and 16 March and 27 April 2020.
UNSCHEDULED = {
    ECB: (date(2001, 9, 17), date(2008, 10, 8)),
    BOE: (date(2001, 9, 18), date(2008, 10, 8), date(2020, 3, 11), date(2020, 3, 19)),
    BOJ: (date(2008, 9, 18), date(2008, 9, 29), date(2011, 3, 14), date(2011, 8, 4),
          date(2011, 11, 30), date(2020, 3, 16), date(2020, 4, 27)),
    BOC: (date(2001, 9, 17), date(2008, 10, 8), date(2020, 3, 13), date(2020, 3, 27)),
    RBA: (date(2020, 3, 19),),
}  # fmt: skip
_ECB_ITEM = re.compile(r"<dt\b", re.I)
_ECB_DAY = re.compile(r'isoDate="(\d{4}-\d{2}-\d{2})"', re.I)
_ECB_TEXT = re.compile(r"</dt>\s*<dd>", re.I)
_ECB_LINK = re.compile(r'href="(/press/pr/date/[^"]+)"', re.I)
# 2016's December item says "Monetary Policy Decisions".
_ECB_DECISION = re.compile(r"\s*Monetary policy decisions\s*<", re.I)
_ECB_MEETING = re.compile(r"(\d{2})/(\d{2})/(\d{4}) Governing Council of the ECB: monetary "
                          r"policy meeting[^/]*?followed by press conference")  # fmt: skip
_BOE_YEAR = re.compile(r"(\d{4}) (?:confirmed|provisional) dates")
_BOE_DAY = re.compile(r"(?:Monday|Tuesday|Wednesday|Thursday|Friday) (\d{1,2}) ([A-Z][a-z]+)")
# An RSS item's title, link and day. The time of dc:date is the ET time, not UTC.
_BOC_ITEM = re.compile(r"<item\b")
_BOC_TITLE = re.compile(r"<title>([^<]*)</title>\s*<link>([^<]*)</link>")
_BOC_DAY = re.compile(r"<dc:date>(\d{4}-\d{2}-\d{2})")
_BOC_DECISION = re.compile(r"^Bank of Canada (keeps|maintains|lowers|raises|reduces|increases|"
                           r"cuts|holds|will maintain)\b.*\b(rate|target)\b|Coordinated "
                           r"Interest Rate Reductions", re.I)  # fmt: skip
_BOC_ANNOUNCEMENT = re.compile(r"^Interest Rate Announcement\b")
_RBA_ITEM = re.compile(r'href="/media-releases/\d{4}/mr-[\d-]+\.html">\s*(\d{1,2}) ([A-Z][a-z]+) '
                       r"(\d{4})\s*<")  # fmt: skip


def ecb_items(page: str) -> list[tuple[date, str]]:
    """The items on one year's list of the ECB.

    Args:
        page: The year's list (:data:`ECB_YEAR`).

    Returns:
        Each item's day and its HTML, in the list's order. A decision's item can hold a list of
        its own, with the press conference's statement. Its HTML then ends where that list starts.
    """
    out = []
    for part in markup.items(page, _ECB_ITEM):
        head, _, rest = part.partition(">")
        day, start = _ECB_DAY.search(head), _ECB_TEXT.search(rest)
        if day and start:
            item = rest[start.end() :].partition("</dd>")[0]
            out.append((date.fromisoformat(day[1]), item))
    return out


def ecb_link(item: str) -> str | None:
    """The link to a decision's press release in an item of the ECB's list.

    Args:
        item: The item's HTML (:func:`ecb_items`).

    Returns:
        The path of the release called "Monetary policy decisions", in any case, or None. The time
        grows linearly with the item (:mod:`markup`).
    """
    for tag in markup.tags(item):
        if (link := _ECB_LINK.search(tag[0])) and _ECB_DECISION.match(item, tag.end()):
            return link[1]
    return None


def ecb_decisions(page: str) -> list[date]:
    """The days of the decisions on one year's list of the ECB.

    Args:
        page: The year's list (:data:`ECB_YEAR`).

    Returns:
        The days of the items with a press release called "Monetary policy decisions", in
        any case.
    """
    return sorted({day for day, item in ecb_items(page) if ecb_link(item)})


def ecb_meetings(page: str) -> list[date]:
    """The days of the monetary policy meetings on the ECB's calendar that end in a decision.

    Args:
        page: The calendar (:data:`ECB_CALENDAR`).

    Returns:
        The days of each meeting's last day, which a press conference follows.
    """
    return sorted({date(int(y), int(m), int(d)) for d, m, y in _ECB_MEETING.findall(plain(page))})


def ecb_listed(get: Get, today: date, meetings: Iterable[date]) -> list[date]:
    """The days of the decisions on every year's list of the ECB, from 1999.

    On 2 January 2027 the new year's list answered HTTP 404. That is not an error while the
    year's first meeting is still to come. The calendar can drop a meeting that is past. So
    the test is that a meeting of January or February is ahead, not that none is past.

    Args:
        get: Reads one URL's bytes.
        today: The day of the pull, which sets the last year read.
        meetings: The days on the calendar (:func:`ecb_meetings`).

    Returns:
        The days. Once the year's first meeting is past, an absent list of this year is an
        error. That error, and any other from ``get``, goes up to the caller.
    """
    early = any(today <= day <= date(today.year, ECB_OPENS, 28) for day in meetings)
    out: list[date] = []
    for year in range(ECB_FIRST, today.year + 1):
        reader = feed_page if early and year == today.year else page_text
        out += ecb_decisions(reader(get, ECB_YEAR.format(year=year)))
    return out


def ecb_time(day: date) -> time:
    """The time in CET of an ECB decision on ``day``.

    Args:
        day: The day.

    Returns:
        :data:`ECB_EARLY` before :data:`ECB_LATER`, else :data:`ECB_LATE`.
    """
    return ECB_EARLY if day < ECB_LATER else ECB_LATE


def boe_rates(data: bytes) -> dict[date, float]:
    """Bank Rate after each of the MPC's announcements, from its voting history.

    Args:
        data: The workbook (:data:`BOE_VOTES`).

    Returns:
        The rate in percent by the day it was announced. A row's date is an Excel serial
        number in column B, with the rate decided in column C as a fraction. A vote that came
        before its announcement takes the announcement's day (:data:`BOE_ANNOUNCED`).
    """
    out = {}
    for row in aqr.cells(data, BOE_SHEET):
        serial, rate = row.get("B", ""), row.get("C", "")
        if not serial.isdigit() or not re.fullmatch(r"[\d.Ee-]+", rate):
            continue
        day = date(1899, 12, 30) + timedelta(days=int(serial))
        out[BOE_ANNOUNCED.get(day, day)] = round(float(rate) * 100, 4)
    return out


def boe_dates(page: str) -> list[date]:
    """The days of the MPC's announcements to come, from its page of dates.

    Args:
        page: The page (:data:`BOE_DATES`).

    Returns:
        The days under each year's heading of confirmed or provisional dates.
    """
    text = plain(page)
    parts = _BOE_YEAR.split(text)  # the text before the first heading, then year and dates
    out = set()
    for year, part in zip(parts[1::2], parts[2::2], strict=True):  # pragma: no mutate
        for day, name in _BOE_DAY.findall(part):
            out.add(date(int(year), month(name), int(day)))
    return sorted(out)


def boc_entries(page: str) -> list[tuple[str, str, date, str]]:
    """The items on one page of a Bank of Canada RSS feed, each with its XML.

    Args:
        page: The page of the feed, such as :data:`BOC_RELEASES`.

    Returns:
        Each item's title, unescaped, its link, its day and its XML, in the feed's order. An
        item without a title, a link or a day is left out.
    """
    out = []
    for part in markup.items(page, _BOC_ITEM):
        item = part.partition("</item>")[0]
        named = _BOC_TITLE.search(item)
        if named and (day := _BOC_DAY.search(item, named.end())):
            title, url = html.unescape(named[1]).strip(), named[2].strip()
            out.append((title, url, date.fromisoformat(day[1]), item))
    return out


def boc_items(page: str) -> list[tuple[str, str, date]]:
    """The items on one page of a Bank of Canada RSS feed.

    Args:
        page: The page of the feed, such as :data:`BOC_RELEASES`.

    Returns:
        Each item's title, unescaped, its link and its day, in the feed's order.
    """
    return [(title, url, day) for title, url, day, _ in boc_entries(page)]


def boc_decides(title: str, url: str) -> bool:
    """Whether a Bank of Canada release announces a decision on its rate.

    Args:
        title: The release's title.
        url: Its link.

    Returns:
        True for a fixed announcement day's release, or a title that gives a decision.
    """
    return "fad-press-release" in url or bool(_BOC_DECISION.search(title))


def boc_releases(page: str) -> tuple[list[date], bool]:
    """The days of the Bank of Canada's rate announcements on one page of its releases.

    Args:
        page: The page of the feed (:data:`BOC_RELEASES`).

    Returns:
        The days on or after :data:`BOC_FIRST`, and whether the reading ends here. It
        ends when the page has an older release, or no release.
    """
    items = boc_items(page)
    out, older = set(), not items
    for title, url, day in items:
        if day < BOC_FIRST:
            older = True
        elif boc_decides(title, url):
            out.add(day)
    return sorted(out), older


def boc_schedule(page: str) -> list[date]:
    """The days of the Bank of Canada's announcements on one page of its upcoming events.

    Args:
        page: The page of the feed (:data:`BOC_SCHEDULE`).

    Returns:
        The days of the items with a title that starts "Interest Rate Announcement".
    """
    return sorted({day for title, _, day in boc_items(page) if _BOC_ANNOUNCEMENT.search(title)})


def feed_page(get: Get, url: str) -> str:
    """One page of an RSS feed, or no text when the bank has no such page.

    Args:
        get: Reads one URL's bytes.
        url: The URL of the page.

    Returns:
        The text. A feed answers HTTP 404 for a page past its last. Another HTTP error
        goes up to the caller.
    """
    try:
        return page_text(get, url)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return ""


def boc_time(day: date) -> time:
    """The time in ET of a Bank of Canada announcement on ``day``.

    Args:
        day: The day.

    Returns:
        09:00 to 2012, 10:00 from 23 January 2013, and 09:45 from 24 January 2024.
    """
    return next((at for start, at in BOC_TIMES if day >= start), BOC_EARLY)


def rba_decisions(page: str, year: int) -> list[date]:
    """The days of the decisions on one year's list of the RBA.

    Args:
        page: The list (:data:`RBA_YEAR`).
        year: Its year. A link to a release of another year is left out.

    Returns:
        The days.
    """
    out = {date(int(y), month(m), int(d)) for d, m, y in _RBA_ITEM.findall(page)}
    return sorted(day for day in out if day.year == year)


def rba_listed(get: Get, today: date, scheduled: Iterable[date]) -> list[date]:
    """The days of the decisions on every year's list of the RBA, from 2008.

    The RBA adds a year's list with the year's first decision. From 1 January to that day,
    the newest list answers HTTP 404. That is not an error while no decision is due.

    Args:
        get: Reads one URL's bytes.
        today: The day of the pull, which sets the last year read.
        scheduled: The days on the board's schedule (:func:`rba_schedule`).

    Returns:
        The days. Once a scheduled decision of this year is past, an absent list of this year
        is an error. That error, and any other from ``get``, goes up to the caller.
    """
    due = any(day.year == today.year and day < today for day in scheduled)
    out: list[date] = []
    for year in range(RBA_FIRST, today.year + 1):
        reader = page_text if due or year < today.year else feed_page
        out += rba_decisions(reader(get, RBA_YEAR.format(year=year)), year)
    return out


def rba_schedule(page: str) -> list[date]:
    """The last days of the Monetary Policy Board's meetings on the RBA's schedule.

    Args:
        page: The page (:data:`RBA_SCHEDULE`), with one table for each year. The second
            cell of a row gives the board's meeting, such as "2–3 February" or
            "31 July–1 August".

    Returns:
        The days.
    """
    out = set()
    for year, table in captioned(page):
        for row in cells(table):
            if len(row) > 1 and re.search(r"\d", row[1]):
                out.add(last_day(row[1], year))
    return sorted(out)


def _fixed(bank: str, days: Iterable[date], at: Callable[[date], time]) -> list[Decision]:
    """A bank's decisions at its usual times, with its unscheduled ones at 00:00.

    Args:
        bank: The bank.
        days: The days of its decisions.
        at: The time of a scheduled decision on a day.

    Returns:
        The decisions.
    """
    listed = set(UNSCHEDULED[bank])
    return [Decision(day, None, False) if day in listed else Decision(day, at(day), True)
            for day in days]  # fmt: skip


def read(bank: str, get: Get = fetch, today: date | None = None) -> list[Decision]:
    """Every decision of one bank, past and to come, from its pages.

    Args:
        bank: The bank, one of :data:`central_banks.BANKS`.
        get: Reads one URL's bytes.
        today: The day of the pull, which sets the last year read. The default is today.

    Returns:
        The decisions.

    Raises:
        ValueError: The bank is unknown.
    """
    # The zone changes the year only around midnight on 31 December, so no test can tell.
    today = today or datetime.now(UTC).date()  # pragma: no mutate, equivalent
    if bank == ECB:
        meetings = ecb_meetings(page_text(get, ECB_CALENDAR))
        return _fixed(ECB, sorted({*ecb_listed(get, today, meetings), *meetings}), ecb_time)
    if bank == BOE:
        boe = set(boe_rates(get(BOE_VOTES))) | set(boe_dates(page_text(get, BOE_DATES)))
        return _fixed(BOE, sorted(boe), lambda _: BOE_TIME)
    if bank == BOJ:
        return boj_pages.read(get, today.year, UNSCHEDULED[BOJ])
    if bank == BOC:
        boc: set[date] = set()
        for number in range(1, BOC_PAGES + 1):
            found, older = boc_releases(feed_page(get, BOC_RELEASES.format(page=number)))
            boc |= set(found)
            if older:
                break
        for number in range(1, BOC_PAGES + 1):
            page = feed_page(get, BOC_SCHEDULE.format(page=number))
            if not boc_items(page):
                break
            boc |= set(boc_schedule(page))
        return _fixed(BOC, sorted(boc), boc_time)
    if bank == RBA:
        scheduled = rba_schedule(page_text(get, RBA_SCHEDULE))
        listed = rba_listed(get, today, scheduled)
        return _fixed(RBA, sorted({*listed, *scheduled}), lambda _: RBA_TIME)
    raise ValueError(f"no pages for the bank {bank!r}")
