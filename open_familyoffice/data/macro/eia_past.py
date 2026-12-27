"""The release days of EIA's two weekly reports before :mod:`eia`'s own records (#1501).

**The Weekly Petroleum Status Report.**

EIA's archive of the report starts on 3 August 2011 (:data:`eia.ARCHIVE`). Its old site had
a historical page for each two years, which gave each report's release date and the week it
covered. archive.org keeps those pages. They list 664 reports, from 15 July 1998 to 6 April
2011. The report's holiday schedule of May 2011, also on archive.org, gives the days from
then to the archive's start.

Every day in those records is a Wednesday, except the days in :data:`MOVED`. So the days are
kept as that rule and its exceptions. The report of one week, :data:`NO_RECORD`, is not on
the historical pages, so it is left out. No record of the days before July 1998 was found.

**The Weekly Natural Gas Storage Report.** Its holiday schedule page has copies on
archive.org from May 2002, when EIA's report started (:data:`NGS_ALTERNATES`).
"""

from __future__ import annotations

from datetime import date, time, timedelta

FIRST_WEEK = date(1998, 7, 10)  # the week of the first report on the historical pages
LAST_WEEK = date(2011, 7, 22)  # the week before the first one in EIA's archive
NO_RECORD = date(1998, 12, 25)  # the one week in between whose report has no record

# The reports that did not come out on a Wednesday, as (month, day) of each year. Each is a
# Thursday in a week with a holiday, except Friday 12 February 2010.
MOVED = {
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

# The gas report's alternate days before those of eia.PAST_ALTERNATES, with their times in ET.
# A report that was due from 10:30 to 10:40 is at 10:40, so that no value is known early.
NGS_ALTERNATES = {
    date(2002, 7, 3): time(16, 30), date(2002, 11, 27): time(16, 30),
    date(2002, 12, 27): time(10, 40), date(2003, 1, 3): time(10, 40),
    date(2003, 9, 11): time(11, 25), date(2003, 11, 26): time(17, 0),
    date(2003, 12, 24): time(17, 0), date(2003, 12, 31): time(17, 0),
    date(2004, 11, 10): time(12, 10), date(2004, 11, 24): time(12, 10),
    date(2005, 1, 21): time(10, 40), date(2005, 11, 23): time(12, 10),
    date(2006, 7, 7): time(10, 40), date(2006, 11, 22): time(12, 10),
    date(2006, 12, 29): time(10, 40), date(2007, 1, 5): time(10, 40),
    date(2007, 7, 6): time(10, 40), date(2007, 11, 21): time(12, 10),
    date(2007, 12, 28): time(10, 40), date(2008, 1, 4): time(10, 40),
}  # fmt: skip


def wpsr_releases() -> list[tuple[date, date]]:
    """Each report before EIA's archive: the day its week ended, and the day it came out.

    Returns:
        The pairs ``(week's end, release day)``, sorted.
    """
    moved = {date(year, *day) for year, days in MOVED.items() for day in days}
    out = []
    week = FIRST_WEEK
    while week <= LAST_WEEK:
        wednesday = week + timedelta(days=5)
        late = (wednesday + timedelta(days=n) for n in (1, 2))
        if week != NO_RECORD:
            out.append((week, next((day for day in late if day in moved), wednesday)))
        week += timedelta(days=7)
    return out
