"""The editions of EIA's weekly numbers: each first value, and each later one (#1502).

EIA's history tables hold the latest values. A rule that reads one at its release time would see
a value that was not public yet. So a week whose value changed has editions. The first is the
value that its own report printed. Each later one has the report that it came out with.

- **Gas from** :data:`REGIONS`. EIA's workbook of revisions (:data:`WORKBOOK`) gives each week as
  first published. A note says what changed, and for which weeks (:func:`gas_revisions`).
- **Gas before it.** The report printed the total of three regions. EIA worked out the total of
  the five regions later. It came out at :data:`REGIONS_OUT`, one working day after the last
  report of three regions, and took its place (#4478).
- **Crude to** :data:`LEASE_LAST`. The report counted the crude on producers' leases as
  commercial stocks. The report of the week after took it out, and EIA restated the history. The
  difference is one number a month (:data:`LEASE`).

A revision that comes out between two reports counts from the later one. So it is never early.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta

import xlrd

from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.store.store import KNOWN, Bar

WORKBOOK = "https://ir.eia.gov/ngs/revisions.xls"
SHEET = "original_data"  # the workbook's sheet of first values
WEEK = timedelta(days=7)
LAST_THREE = date(2015, 11, 6)  # the week of the last gas report with three regions
# The report of LAST_THREE came out again with five regions on 16 November 2015 at 15:00 ET. The
# time is from EIA's page on the change (ir.eia.gov/ngs/faqregions.html). An edition from then
# has the day after LAST_THREE in place of a week. So it sorts between that week and the next.
REGIONS = LAST_THREE + timedelta(days=1)
REGIONS_OUT = datetime(2015, 11, 16, 15, tzinfo=ET)

LEASE_LAST = date(2016, 9, 30)  # the last week whose report counted the lease stocks
# The crude on leases in each month, in thousand barrels, from July 1998 to September 2016. It
# comes from EIA's history table of 14 September 2016, on archive.org, less today's table. Each
# week of a month has the same number. All 271 reports of EIA's archive to LEASE_LAST agree.
LEASE_FIRST = 1998, 7  # the year and the month of LEASE's first number
LEASE = (
    16324, 16342, 16025, 16275, 16257, 16344,  # 1998, from July
    16100, 16269, 16097, 16122, 16330, 16150, 16113, 16145, 16043, 16140, 16182, 15706,
    15867, 16043, 15989, 16026, 15980, 16121, 15989, 15788, 15780, 15978, 15916, 15895,  # 2000
    16243, 16323, 16366, 16475, 16418, 16523, 16641, 16803, 16647, 16725, 16383, 16311,
    16649, 16813, 16793, 16486, 16608, 16410, 16600, 16535, 16300, 16224, 16137, 16161,
    16181, 16062, 16545, 16483, 16101, 16125, 16405, 16136, 16380, 16946, 17110, 16210,
    16343, 16690, 16780, 16108, 16279, 15990, 16075, 15833, 15904, 16121, 16279, 16395,
    15747, 16131, 16353, 15911, 16142, 16043, 15999, 16042, 16014, 16105, 16120, 16053,  # 2005
    16109, 16203, 16325, 16403, 16349, 16212, 16157, 16229, 16121, 16398, 16316, 16457,
    17216, 17285, 17334, 17180, 17219, 17118, 17244, 17069, 17071, 17206, 17345, 17712,
    17480, 17664, 17441, 17500, 17501, 17518, 17384, 17500, 17552, 17483, 17555, 17595,
    18183, 18281, 18515, 18744, 18395, 18409, 18214, 18037, 17937, 18093, 18067, 18039,
    20711, 20841, 20803, 20633, 20663, 20509, 20592, 20602, 20517, 20762, 21033, 21348,  # 2010
    21586, 21653, 21792, 22128, 22277, 22064, 22048, 21944, 21942, 22053, 22271, 22458,
    25591, 25604, 25588, 25813, 24176, 25828, 25987, 26033, 26618, 26778, 26997, 27700,
    28122, 28411, 28508, 28876, 28735, 28629, 28492, 28603, 29002, 29065, 29453, 29872,
    31155, 31369, 31669, 31781, 31572, 31706, 31743, 31451, 31170, 31270, 32320, 32476,
    33587, 34128, 33461, 32731, 32951, 32156, 32049, 31771, 31936, 31969, 32212, 32303,  # 2015
    31368, 31282, 31018, 31299, 31497, 30632, 30632, 30632, 30632,
)  # fmt: skip

# The weeks that a note covers, such as "from June 30, 2017 to August 4, 2017".
_SPAN = re.compile(r"([A-Z][a-z]+ \d{1,2}, \d{4}),? (?:to|through) ([A-Z][a-z]+ \d{1,2}, \d{4})")
_TO = re.compile(r"change from [\d,]+ Bcf to ([\d,]+) Bcf")  # a week's own new value, in its note

# One value of a week, after the week whose report first gave it, or :data:`REGIONS`.
Edition = tuple[date, float]
Editions = Mapping[date, Sequence[Edition]]  # each week's, in the order they came out


def first_values(workbook: bytes) -> dict[date, tuple[float, str]]:
    """Each week's gas total as first published, with EIA's note on it.

    Args:
        workbook: The file at :data:`WORKBOOK`.

    Returns:
        Each week's Lower 48 total and its note, by the day the week ended. A week with no note
        has an empty one.

    Raises:
        ValueError: The sheet has no week, so its layout changed.
    """
    book = xlrd.open_workbook(file_contents=workbook)
    sheet = book.sheet_by_name(SHEET)
    out: dict[date, tuple[float, str]] = {}
    total = note = None
    for n in range(sheet.nrows):
        row = sheet.row_values(n)
        if "Total Lower 48" in row:
            total, note = row.index("Total Lower 48"), row.index("Explanation")
        elif total is not None and isinstance(row[0], float):
            day = xlrd.xldate.xldate_as_datetime(row[0], book.datemode).date()
            out[day] = float(row[total]), str(row[note])
    if not out:
        raise ValueError(f"{WORKBOOK} gives no week")
    return out


def _day(text: str) -> date:
    """A date from its text, such as "June 30, 2017".

    Args:
        text: The text.

    Returns:
        The date.
    """
    return datetime.strptime(text, "%B %d, %Y").date()  # noqa: DTZ007 (a date, no time)


def gas_revisions(
    first: Mapping[date, tuple[float, str]], latest: Mapping[date, float]
) -> dict[date, list[Edition]]:
    """The editions of each week of gas that EIA revised.

    A note that tells of a revision covers the weeks that it names, or only its own. The new
    values came out after the last of them, with the next week's report at the latest. A week
    can be in two notes. Then the earlier one gives the value in between.

    Args:
        first: Each week's first value and note (:func:`first_values`).
        latest: EIA's latest values.

    Returns:
        The editions of each week whose first and latest values differ. A week that no note
        covers has only its first value, because nothing says when it changed.
    """
    spans = []
    for week, (_, note) in first.items():
        if "revis" in note.lower():
            named = _SPAN.search(note)
            start, end = (_day(named[1]), _day(named[2])) if named else (week, week)
            spans.append((start, end))
    out = {}
    for week, (value, note) in first.items():
        if week not in latest or latest[week] == value:
            continue
        ends = sorted({end for start, end in spans if start <= week <= end})
        editions = [(week, value)]
        if len(ends) > 1 and (between := _TO.search(note)):
            editions.append((ends[0] + WEEK, float(between[1].replace(",", ""))))
        if ends:
            editions.append((ends[-1] + WEEK, latest[week]))
        out[week] = editions
    return out


def gas(
    three: Mapping[date, float],
    five: Mapping[date, float],
    first: Mapping[date, tuple[float, str]],
) -> dict[date, list[Edition]]:
    """The editions of every week of gas in storage in the Lower 48.

    Args:
        three: The total of the three regions, which the report gave before :data:`REGIONS`.
        five: EIA's latest total of the five regions, from January 2010.
        first: Each week's first value and note (:func:`first_values`).

    Returns:
        Each week's editions.
    """
    revised = gas_revisions(first, five)
    out = {week: [(week, value)] for week, value in three.items() if week < REGIONS}
    for week, value in five.items():
        later = revised.get(week, [(week, value)])
        # Before REGIONS, the total of five regions follows that of three.
        out[week] = out.get(week, []) + [(max(since, REGIONS), new) for since, new in later]
    return out


def crude(latest: Mapping[date, float]) -> dict[date, list[Edition]]:
    """The editions of every week of commercial crude stocks.

    Args:
        latest: EIA's latest values, which leave out the crude on leases.

    Returns:
        Each week's editions. A week before :data:`LEASE_FIRST` has only its latest value.
    """
    out = {}
    for week, value in latest.items():
        n = (week.year - LEASE_FIRST[0]) * 12 + week.month - LEASE_FIRST[1]
        if week > LEASE_LAST or n < 0:
            out[week] = [(week, value)]
        else:
            out[week] = [(week, value + LEASE[n]), (LEASE_LAST + WEEK, value)]
    return out


def shown(editions: Sequence[Edition], report: date) -> float | None:
    """A week's value as one report left it.

    Args:
        editions: The week's editions, in the order they came out.
        report: The week of the report.

    Returns:
        The last value that came out with that report or before it, or None.
    """
    return next((value for since, value in reversed(editions) if since <= report), None)


def bars(week: date, editions: Editions, released: Mapping[date, datetime]) -> list[Bar]:
    """The bars of one week's report: what it printed, then what later reports made of it.

    Each has the report's time. :data:`KNOWN` says when its values came out. ``change`` is
    from the week before, as it stood at that moment. So a revision of the week before gives a new
    bar too.

    Args:
        week: The day the week ended.
        editions: Each week's editions.
        released: Each report's release time, for the reports that are out.

    Returns:
        The bars, in the order they became known.
    """
    own, before = editions[week], editions.get(week - WEEK, ())
    out_at = {REGIONS: REGIONS_OUT, **released}
    reports = {week} | {since for since, _ in (*own, *before) if since in out_at}
    out: list[Bar] = []
    last = None  # pragma: no mutate, equivalent: no pair of values is equal to it
    for report in sorted(reports):
        value, prior = shown(own, report), shown(before, report)
        if value is None or (value, prior) == last:  # a report before its own, or no change
            continue
        last = value, prior
        fields = {"stocks": value} | ({} if prior is None else {"change": value - prior})
        out.append(Bar(released[week].isoformat(), fields | {KNOWN: out_at[report].timestamp()}))
    return out
