"""When each Commitments of Traders report came out (#1398).

Up to the report of 8 December 2026, the CFTC published one report a week. It came out on the
Friday after its Tuesday, at 15:30 ET, or later in a holiday week. From :data:`TWICE_WEEKLY` the
CFTC publishes two (#3979). The Wednesday release has the positions of Monday, and the Friday
release has those of Wednesday. The schedule page says so and lists both days through 2027. No
source gives every report's release, so each era has its own record (:func:`release_time`):

- **The schedule, from December 2009.** The CFTC's schedule page lists each year's release
  days. The live page (:data:`SCHEDULE`) shows the current year only. The days of the years
  before were read once from archive.org's 133 copies of it, from April 2010 to October
  2026. Each month counts as its latest copy lists it. Every day was a Friday except the
  days in :data:`MOVED` and the Wednesdays in :data:`WEDNESDAYS` (:func:`past_days`).
  A report comes out on the first listed day after its date, at 15:30 ET (:func:`scheduled`).
- **Irregular releases** (:data:`IRREGULAR`) come from the CFTC's special announcements
  and press releases. The schedule never showed them. They are the shutdowns of 2013,
  2018-19 and 2025, the ION incident in 2023, and three days at short notice.
  Where a source gives no day or no time, the latest one that it allows is taken, at
  17:00 ET.
- **2001 to November 2009.** No schedule survives. A report comes out on the Friday of its
  week at 15:30 ET. A federal holiday or a closure can fall after the report's day, up to
  that Friday. Then it comes out on the next business day after the Friday
  (:func:`rule_release`). There are 852 reports from December 2009 to November 2026 that
  are not irregular. For 847 of them, the rule gives the schedule's day. It is later for
  4, which used Monday's data because of a Tuesday holiday. It is earlier for one, 23
  December 2014, because of a closure on 26 December 2014. :data:`CLOSURES` doesn't list
  that closure, because it covers 2001 to 2009 only.
- **1991 to 2000.** The CFTC published every two weeks from 1992, and weekly from 2000,
  three business days after the report's date. It doesn't give the days. So a report is
  known 14 days after its date, at 17:00 ET, which is the latest that a two-week cycle
  allows. Reports in the 1995-96 shutdowns are known from 1 March 1996, an assumption.
- **Before 1991, not kept.** Until 1990 the CFTC published only month-end reports, on the
  11th or 12th of the month after. The mid-month rows in the API have no known release.
"""

from __future__ import annotations

import html
import re
from collections.abc import Iterable, Mapping
from datetime import date, datetime, time, timedelta

from open_familyoffice.data.macro.nyse_calendar import ET

DATASET = "cftc-cot"  # the dataset of the reports
RELEASE = "release"  # the symbol of the release days
SCHEDULE = "https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm"
USUAL = time(15, 30)  # the release time of every report, in ET
UNKNOWN = time(17, 0)  # the time taken when a source gives none: after any release
WEDNESDAY, THURSDAY, FRIDAY = 2, 3, 4  # date.weekday()'s numbers
FIRST = date(1991, 1, 1)  # the first report kept
WEEKLY = date(2001, 1, 1)  # the first report that the weekly rule covers
SCHEDULED = date(2009, 12, 1)  # the first report that the schedule covers
PAST = (date(2009, 12, 4), date(2026, 12, 25))  # the first and last Friday of the past days
TWICE_WEEKLY = date(2026, 12, 14)  # the first report of the two a week (#3979)
CHECKED = date(2026, 12, 16)  # the last report whose release was checked against a source


def in_et(day: date, at: time = USUAL) -> datetime:
    """A day and a time in ET, as an aware datetime.

    Args:
        day: The day.
        at: The time in ET.

    Returns:
        The moment.
    """
    return datetime.combine(day, at, tzinfo=ET)


# The past days that were not a Friday, by the Friday whose release they took (#1398).
# They come from archive.org's copies of the schedule page. Each is a holiday's delay.
MOVED: Mapping[date, date] = {
    date(2009, 12, 25): date(2009, 12, 28), date(2010, 1, 1): date(2010, 1, 4),
    date(2010, 11, 12): date(2010, 11, 15), date(2010, 11, 26): date(2010, 11, 29),
    date(2010, 12, 24): date(2010, 12, 27), date(2010, 12, 31): date(2011, 1, 3),
    date(2011, 11, 11): date(2011, 11, 14), date(2011, 11, 25): date(2011, 11, 28),
    date(2012, 7, 6): date(2012, 7, 9), date(2012, 11, 23): date(2012, 11, 26),
    date(2013, 7, 5): date(2013, 7, 8), date(2013, 11, 29): date(2013, 12, 2),
    date(2013, 12, 27): date(2013, 12, 30), date(2014, 1, 3): date(2014, 1, 6),
    date(2014, 7, 4): date(2014, 7, 7), date(2014, 11, 28): date(2014, 12, 1),
    date(2014, 12, 26): date(2014, 12, 30), date(2015, 1, 2): date(2015, 1, 5),
    date(2015, 7, 3): date(2015, 7, 6), date(2015, 11, 13): date(2015, 11, 16),
    date(2015, 11, 27): date(2015, 11, 30), date(2015, 12, 25): date(2015, 12, 28),
    date(2016, 1, 1): date(2016, 1, 4), date(2016, 11, 11): date(2016, 11, 14),
    date(2016, 11, 25): date(2016, 11, 28), date(2017, 11, 10): date(2017, 11, 13),
    date(2017, 11, 24): date(2017, 11, 27), date(2018, 7, 6): date(2018, 7, 9),
    date(2018, 11, 23): date(2018, 11, 26), date(2019, 7, 5): date(2019, 7, 8),
    date(2019, 11, 29): date(2019, 12, 2), date(2019, 12, 27): date(2019, 12, 30),
    date(2020, 1, 3): date(2020, 1, 6), date(2020, 7, 3): date(2020, 7, 6),
    date(2020, 11, 13): date(2020, 11, 16), date(2020, 11, 27): date(2020, 11, 30),
    date(2020, 12, 25): date(2020, 12, 28), date(2021, 1, 1): date(2021, 1, 4),
    date(2021, 11, 12): date(2021, 11, 15), date(2021, 11, 26): date(2021, 11, 29),
    date(2021, 12, 24): date(2021, 12, 27), date(2021, 12, 31): date(2022, 1, 3),
    date(2022, 11, 11): date(2022, 11, 14), date(2022, 11, 25): date(2022, 11, 28),
    date(2023, 11, 10): date(2023, 11, 13), date(2023, 11, 24): date(2023, 11, 27),
    date(2024, 6, 21): date(2024, 6, 24), date(2024, 7, 5): date(2024, 7, 8),
    date(2024, 11, 29): date(2024, 12, 2), date(2024, 12, 27): date(2024, 12, 30),
    date(2025, 1, 3): date(2025, 1, 6), date(2025, 6, 20): date(2025, 6, 23),
    date(2025, 7, 4): date(2025, 7, 7), date(2025, 11, 28): date(2025, 12, 1),
    date(2025, 12, 26): date(2025, 12, 29), date(2026, 1, 2): date(2026, 1, 5),
    date(2026, 6, 19): date(2026, 6, 22), date(2026, 7, 3): date(2026, 7, 6),
    date(2026, 11, 13): date(2026, 11, 16), date(2026, 11, 27): date(2026, 11, 30),
    date(2026, 12, 25): date(2026, 12, 28),
}  # fmt: skip


# The Wednesday releases of 2026, from the live page on 2026-12-23 (#3979). That page drops a year
# after it ends. Without these days, a Monday's report would then move to the Friday's release.
WEDNESDAYS = (date(2026, 12, 16), date(2026, 12, 23), date(2026, 12, 30))


def past_days() -> list[date]:
    """The release days of the schedule from December 2009 to December 2026.

    Returns:
        Every Friday in :data:`PAST`, or the day in :data:`MOVED` that took its place, and
        :data:`WEDNESDAYS`.
    """
    first, last = PAST
    fridays = (first + timedelta(days=7 * n) for n in range((last - first).days // 7 + 1))
    return sorted([*(MOVED.get(friday, friday) for friday in fridays), *WEDNESDAYS])


def midweek(at: datetime) -> bool:
    """Whether a release is the first of its week's two, with the positions of Monday (#3979).

    A federal holiday can delay a release by one or two days, as the schedule page says. The
    first release is on a Wednesday, or on the Thursday after a closed Wednesday. The second is
    on a Friday, or on the Monday or the Tuesday after. After a shutdown, the CFTC can release
    reports on other days. This function doesn't cover that case.

    Args:
        at: The release, with a time zone.

    Returns:
        True for a Wednesday or a Thursday from :data:`TWICE_WEEKLY` on. False for every release
        before, when each week had one report.
    """
    day = at.astimezone(ET).date()
    if day < TWICE_WEEKLY:  # pragma: no mutate, equivalent: TWICE_WEEKLY itself is a Monday
        return False
    return day.weekday() in (WEDNESDAY, THURSDAY)


# Releases that the schedule didn't show, by report date, in ET (#1398).
IRREGULAR: Mapping[date, datetime] = {
    # The 2013 shutdown (Release 6745-13). The first came out on 25 October. Two more came
    # in the week of 28 October, and two in the week of 4 November. 8 November was usual.
    date(2013, 10, 1): in_et(date(2013, 10, 25), UNKNOWN),
    date(2013, 10, 8): in_et(date(2013, 11, 1), UNKNOWN),
    date(2013, 10, 15): in_et(date(2013, 11, 1), UNKNOWN),
    date(2013, 10, 22): in_et(date(2013, 11, 8), UNKNOWN),
    date(2013, 10, 29): in_et(date(2013, 11, 8), UNKNOWN),
    # The day of mourning for President Bush, Wednesday 5 December 2018. The announcement
    # gives no new day, so the next business day after the Friday is taken.
    date(2018, 12, 4): in_et(date(2018, 12, 10), UNKNOWN),
    # The 2018-19 shutdown (Release 7864-19): the first on Friday 1 February, then one each
    # Tuesday and Friday until the reports were current.
    date(2018, 12, 24): in_et(date(2019, 2, 1), UNKNOWN),
    date(2018, 12, 31): in_et(date(2019, 2, 5), UNKNOWN),
    date(2019, 1, 8): in_et(date(2019, 2, 8), UNKNOWN),
    date(2019, 1, 15): in_et(date(2019, 2, 12), UNKNOWN),
    date(2019, 1, 22): in_et(date(2019, 2, 15), UNKNOWN),
    date(2019, 1, 29): in_et(date(2019, 2, 19), UNKNOWN),
    date(2019, 2, 5): in_et(date(2019, 2, 22), UNKNOWN),
    date(2019, 2, 12): in_et(date(2019, 2, 26), UNKNOWN),
    date(2019, 2, 19): in_et(date(2019, 3, 1), UNKNOWN),
    date(2019, 2, 26): in_et(date(2019, 3, 5), UNKNOWN),
    # The new Juneteenth holiday, declared two days before (announcement of 17 June 2021).
    date(2021, 6, 15): in_et(date(2021, 6, 21), UNKNOWN),
    # The ION incident (special announcements, February-March 2023).
    date(2023, 1, 31): in_et(date(2023, 2, 24), UNKNOWN),
    date(2023, 2, 7): in_et(date(2023, 3, 3), UNKNOWN),
    date(2023, 2, 14): in_et(date(2023, 3, 8), UNKNOWN),
    date(2023, 2, 21): in_et(date(2023, 3, 10), UNKNOWN),
    date(2023, 2, 28): in_et(date(2023, 3, 14), UNKNOWN),
    date(2023, 3, 7): in_et(date(2023, 3, 16), UNKNOWN),
    date(2023, 3, 14): in_et(date(2023, 3, 21), UNKNOWN),
    # The day of mourning for President Carter, Thursday 9 January 2025 (announcement of
    # 7 January 2025): the report came out on Monday 13 January.
    date(2025, 1, 7): in_et(date(2025, 1, 13), UNKNOWN),
    # The 2025 shutdown (special announcement of 9 December 2025).
    date(2025, 9, 30): in_et(date(2025, 11, 19), UNKNOWN),
    date(2025, 10, 7): in_et(date(2025, 11, 21), UNKNOWN),
    date(2025, 10, 14): in_et(date(2025, 11, 25), UNKNOWN),
    date(2025, 10, 21): in_et(date(2025, 12, 2), UNKNOWN),
    date(2025, 10, 28): in_et(date(2025, 12, 5), UNKNOWN),
    date(2025, 11, 4): in_et(date(2025, 12, 9), UNKNOWN),
    date(2025, 11, 10): in_et(date(2025, 12, 10), UNKNOWN),
    date(2025, 11, 18): in_et(date(2025, 12, 12), UNKNOWN),
    date(2025, 11, 25): in_et(date(2025, 12, 15), UNKNOWN),
    date(2025, 12, 2): in_et(date(2025, 12, 17), UNKNOWN),
    date(2025, 12, 9): in_et(date(2025, 12, 19), UNKNOWN),
    date(2025, 12, 16): in_et(date(2025, 12, 23), UNKNOWN),
}  # fmt: skip

# The 1995-96 shutdowns: reports in them are known from 1 March 1996, an assumption.
SHUTDOWN_1995 = (date(1995, 11, 7), date(1996, 1, 16), in_et(date(1996, 3, 1), UNKNOWN))

# Days on which the federal government closed beyond its holidays, 2001 to 2009. They are
# the attacks of 11 September, days of mourning and executive orders around Christmas.
CLOSURES = frozenset({
    date(2001, 9, 11), date(2001, 9, 12), date(2001, 9, 13), date(2001, 9, 14),
    date(2001, 12, 24), date(2003, 12, 26), date(2004, 6, 11), date(2007, 1, 2),
    date(2007, 12, 24), date(2008, 12, 26),
})  # fmt: skip


def _nth(year: int, month: int, weekday: int, n: int) -> date:
    """The ``n``-th ``weekday`` of a month, or the last one when ``n`` is -1.

    Args:
        year: The year.
        month: The month.
        weekday: The day of the week, 0 for Monday.
        n: Which one, from 1, or -1 for the last.

    Returns:
        The day.
    """
    if n == -1:
        last = date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)
        return last - timedelta(days=(last.weekday() - weekday) % 7)
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _observed(day: date) -> date:
    """The day on which a fixed holiday is observed: Friday for a Saturday, Monday for a Sunday.

    Args:
        day: The holiday.

    Returns:
        The day observed.
    """
    return day + timedelta(days={5: -1, 6: 1}.get(day.weekday(), 0))


def federal_holidays(year: int) -> set[date]:
    """The US federal holidays of a year, on the days observed.

    Args:
        year: The year.

    Returns:
        The days.
    """
    fixed = [date(year, 1, 1), date(year, 7, 4), date(year, 11, 11), date(year, 12, 25)]
    if year >= 2021:
        fixed.append(date(year, 6, 19))  # Juneteenth, from 2021
    moving = [_nth(year, 1, 0, 3), _nth(year, 2, 0, 3), _nth(year, 5, 0, -1),
              _nth(year, 9, 0, 1), _nth(year, 10, 0, 2), _nth(year, 11, 3, 4)]  # fmt: skip
    return {_observed(d) for d in fixed} | set(moving)


def closed(day: date) -> bool:
    """Whether the federal government was closed on a day, for its data and its releases.

    Args:
        day: The day.

    Returns:
        True on a weekend, a federal holiday or a closure. New Year's Day on a Saturday is
        observed on the year before's last day, so the next year's holidays count too.
    """
    holidays = federal_holidays(day.year) | federal_holidays(day.year + 1)
    return day.weekday() > FRIDAY or day in CLOSURES or day in holidays


def rule_release(report: date) -> datetime:
    """A report's release by the weekly rule, for the years that no schedule covers.

    It comes out on the Friday of its week at 15:30 ET. The government can close on a day
    after the report's day, up to that Friday. Then it comes out on the next business day
    after the Friday instead.

    Args:
        report: The report's date.

    Returns:
        The release, in ET.
    """
    # A report is on a weekday, so the difference is never below -2 and % 8 gives the same.
    friday = report + timedelta(days=(FRIDAY - report.weekday()) % 7)  # pragma: no mutate
    if friday == report:  # a report on a Friday comes out a week later
        friday += timedelta(days=7)
    span = (friday - timedelta(days=n) for n in range((friday - report).days))  # to the day after
    day = friday
    if any(closed(d) and d.weekday() <= FRIDAY for d in span):  # a weekend doesn't count
        day = friday + timedelta(days=1)
        while closed(day):
            day += timedelta(days=1)
    return in_et(day)


# A year's header on the schedule page, then its months and days, up to the next header.
_YEAR = re.compile(r"\b(\d{4})(?: Release Schedule)?(?: Month)? Dates\b")
_MONTH = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|"
                    r"November|December)\b((?:\s+\d{1,2}\*{0,2})+)")  # fmt: skip
_MONTHS = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June",
                                        "July", "August", "September", "October", "November",
                                        "December"), 1)}  # fmt: skip


def schedule_days(text: str) -> dict[int, list[date]]:
    """The release days that a copy of the schedule page lists, by year.

    Args:
        text: The page (:data:`SCHEDULE`), or an earlier copy of it.

    Returns:
        Each year's days, sorted.
    """
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S | re.I)
    flat = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))).replace("\xa0", " ")
    # Only the part before the first footnote, so a later split changes nothing.
    flat = flat.split("Delayed release date", 1)[0]  # pragma: no mutate, equivalent
    heads = list(_YEAR.finditer(flat))
    out: dict[int, list[date]] = {}
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(flat)
        year = int(head.group(1))
        for month, days in _MONTH.findall(flat[head.end() : end]):
            for day in re.findall(r"\d{1,2}", days):
                out.setdefault(year, []).append(date(year, _MONTHS[month], int(day)))
    return {year: sorted(set(days)) for year, days in out.items()}


def scheduled(report: date, days: Iterable[date]) -> datetime | None:
    """A report's release on the schedule: the first listed day after its date.

    Args:
        report: The report's date.
        days: The schedule's release days.

    Returns:
        The release at 15:30 ET, or None when no listed day comes after it.
    """
    after = [d for d in days if d > report]
    return in_et(min(after)) if after else None


def release_time(report: date, days: Iterable[date]) -> datetime | None:
    """When a report came out, from the record of its era (the module's docstring).

    Args:
        report: The report's date.
        days: The schedule's release days, past and current.

    Returns:
        The release in ET, or None for a report before :data:`FIRST`, or one that the
        schedule doesn't reach yet.
    """
    if report < FIRST:
        return None
    if report in IRREGULAR:
        return IRREGULAR[report]
    if report >= SCHEDULED:
        return scheduled(report, days)
    if report >= WEEKLY:
        return rule_release(report)
    start, end, known = SHUTDOWN_1995
    if start <= report <= end:
        return known
    return in_et(report + timedelta(days=14), UNKNOWN)
