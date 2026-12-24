"""When each Commitments of Traders report came out (#1398)."""

import time as clock
from datetime import UTC, date, datetime, time

import pytest

from open_familyoffice.data.macro import cot_calendar as cal
from open_familyoffice.data.macro.fomc import ET


def _et(day: date, at: time = cal.USUAL) -> datetime:
    return datetime.combine(day, at, tzinfo=ET)


# The live page's shape since 2018, and the shape of its copies from 2010 to 2017.
LIVE = """<html><SCRIPT>
var x = "2027 Dates January 1";</SCRIPT><main>
<h2>2026 Release Schedule</h2><table><tr><th>Month</th><th>Dates</th></tr>
<tr><td>January</td><td>05*</td><td>09</td></tr><tr><td>November</td><td>06 16*&nbsp;</td>
<td>20 30*</td></tr></table><p>*Delayed release date due to a federal holiday.</p>
<p>December 1 is not a release.</p></main></html>"""
OLD = """<p>2009 Dates</p><p>December 4 11 18 28*</p><p>2010 Dates</p>
<p>January 4* 8</p><p>November 5 15* 19</p><p>*Delayed release date due to a Federal holiday.</p>"""


def test_the_schedule_page_gives_each_year_s_days_in_either_shape():
    assert cal.schedule_days(LIVE) == {
        2026: [date(2026, 1, 5), date(2026, 1, 9), date(2026, 11, 6), date(2026, 11, 16),
               date(2026, 11, 20), date(2026, 11, 30)],
    }  # fmt: skip
    assert cal.schedule_days(OLD) == {
        2009: [date(2009, 12, 4), date(2009, 12, 11), date(2009, 12, 18), date(2009, 12, 28)],
        2010: [date(2010, 1, 4), date(2010, 1, 8), date(2010, 11, 5), date(2010, 11, 15),
               date(2010, 11, 19)],
    }  # fmt: skip
    assert cal.schedule_days("<p>no schedule</p>") == {}
    script = "<p>2026 Dates<script>x</script>May 1</p>"  # a script between two words
    assert cal.schedule_days(script) == {2026: [date(2026, 5, 1)]}
    # Only what comes before the first footnote is a release day.
    twice = "<p>2026 Dates</p><p>May 1</p>*Delayed release date<p>2027 Dates</p><p>May 7</p>"
    assert cal.schedule_days(twice + "*Delayed release date") == {2026: [date(2026, 5, 1)]}


def test_a_report_comes_out_on_the_first_listed_day_after_it():
    days = [date(2026, 11, 20), date(2026, 11, 30), date(2026, 12, 4)]
    assert cal.scheduled(date(2026, 11, 17), days) == _et(date(2026, 11, 20))
    assert cal.scheduled(date(2026, 11, 24), days) == _et(date(2026, 11, 30))  # Thanksgiving
    assert cal.scheduled(date(2026, 11, 30), days) == _et(date(2026, 12, 4))  # not the same day
    assert cal.scheduled(date(2026, 12, 8), days) is None


def test_federal_holidays_are_on_their_observed_days():
    assert cal.federal_holidays(2009) == {
        date(2009, 1, 1), date(2009, 1, 19), date(2009, 2, 16), date(2009, 5, 25),
        date(2009, 7, 3), date(2009, 9, 7), date(2009, 10, 12), date(2009, 11, 11),
        date(2009, 11, 26), date(2009, 12, 25),
    }  # July 4 was a Saturday  # fmt: skip
    assert date(2021, 6, 18) in cal.federal_holidays(2021)  # Juneteenth on a Saturday
    assert date(2005, 12, 26) in cal.federal_holidays(2005)  # Christmas on a Sunday
    assert cal._nth(2024, 12, 0, -1) == date(2024, 12, 30)  # December's last Monday
    assert cal._nth(2026, 8, 4, -1) == date(2026, 8, 28)  # a month that ends on a Monday
    assert cal._nth(2024, 12, 1, -1) == date(2024, 12, 31)  # a month's last day itself
    assert cal._nth(2025, 9, 0, 1) == date(2025, 9, 1)  # a month's first day itself


@pytest.mark.parametrize(("report", "out"), [
    (date(2005, 11, 1), date(2005, 11, 4)),  # a usual week
    (date(2005, 9, 6), date(2005, 9, 9)),  # Labor Day, before the report, doesn't count
    (date(2005, 11, 22), date(2005, 11, 28)),  # Thanksgiving: the Monday after
    (date(2009, 11, 10), date(2009, 11, 16)),  # Veterans Day, the day after the report
    (date(2009, 6, 30), date(2009, 7, 6)),  # 4 July on a Saturday, observed on the Friday
    (date(2004, 6, 8), date(2004, 6, 14)),  # Reagan's funeral, a closure on the Friday
    (date(2008, 12, 22), date(2008, 12, 29)),  # Christmas, then the closure on the 26th
    (date(2001, 12, 14), date(2001, 12, 21)),  # a report on a Friday comes out a week later
    (date(2001, 12, 28), date(2002, 1, 7)),  # and after New Year's Day, on the Monday
    (date(2007, 1, 2), date(2007, 1, 5)),  # a closure on the report's own day doesn't count
    (date(2003, 1, 14), date(2003, 1, 17)),  # MLK Day the next Monday doesn't count
    (date(2004, 12, 28), date(2005, 1, 3)),  # New Year's Day 2005, observed on 31 December
])  # fmt: skip
def test_the_weekly_rule_moves_a_release_past_a_closure(report, out):
    assert cal.rule_release(report) == _et(out)


def test_the_weekly_rule_counts_only_the_days_after_the_report_up_to_the_friday():
    # 30 December 2005: New Year's Day on a Sunday is observed on Monday 2 January 2006.
    assert cal.rule_release(date(2005, 12, 27)) == _et(date(2005, 12, 30))
    # Christmas 2006 fell on a Monday, after the Friday of 19 December's week.
    assert cal.rule_release(date(2006, 12, 19)) == _et(date(2006, 12, 22))
    # The closures of 24 and 25 December come after the Friday of 18 December's week.
    assert cal.rule_release(date(2001, 12, 18)) == _et(date(2001, 12, 21))
    assert cal.rule_release(date(2001, 12, 19)) == _et(date(2001, 12, 21))
    # A Friday report's week holds them, so it comes out on the Monday after that week.
    assert cal.rule_release(date(2001, 12, 21)) == _et(date(2001, 12, 31))


def test_each_era_takes_its_own_record_of_the_release():
    days = [date(2010, 1, 4), date(2010, 1, 8), date(2026, 11, 30)]
    assert cal.release_time(date(1990, 12, 31), days) is None  # before the first kept
    assert cal.release_time(date(1991, 1, 15), days) == _et(date(1991, 1, 29), cal.UNKNOWN)
    assert cal.release_time(date(2000, 12, 26), days) == _et(date(2001, 1, 9), cal.UNKNOWN)
    assert cal.release_time(date(1995, 11, 7), days) == _et(date(1996, 3, 1), cal.UNKNOWN)
    assert cal.release_time(date(1996, 1, 16), days) == _et(date(1996, 3, 1), cal.UNKNOWN)
    assert cal.release_time(date(1996, 1, 23), days) == _et(date(1996, 2, 6), cal.UNKNOWN)
    assert cal.release_time(date(1995, 10, 31), days) == _et(date(1995, 11, 14), cal.UNKNOWN)
    assert cal.release_time(date(2001, 1, 1), days) == _et(date(2001, 1, 5))  # the rule
    assert cal.release_time(date(2001, 1, 2), days) == _et(date(2001, 1, 5))  # the rule
    assert cal.release_time(date(2009, 11, 24), days) == _et(date(2009, 11, 30))  # the rule
    assert cal.release_time(date(2009, 12, 29), days) == _et(date(2010, 1, 4))  # the schedule
    assert cal.release_time(date(2009, 12, 1), days) == _et(date(2010, 1, 4))
    assert cal.release_time(date(2026, 11, 24), days) == _et(date(2026, 11, 30))
    assert cal.release_time(date(2026, 12, 1), days) is None  # not on the schedule yet
    # The shutdowns and the ION incident, which the schedule never showed.
    assert cal.release_time(date(2025, 9, 30), days) == _et(date(2025, 11, 19), cal.UNKNOWN)
    assert cal.release_time(date(2023, 1, 31), days) == _et(date(2023, 2, 24), cal.UNKNOWN)
    assert cal.release_time(date(2013, 10, 1), days) == _et(date(2013, 10, 25), cal.UNKNOWN)
    assert cal.release_time(date(2018, 12, 24), days) == _et(date(2019, 2, 1), cal.UNKNOWN)
    # Days of mourning, and the Juneteenth holiday of 2021, declared at short notice.
    assert cal.release_time(date(2025, 1, 7), days) == _et(date(2025, 1, 13), cal.UNKNOWN)
    assert cal.release_time(date(2018, 12, 4), days) == _et(date(2018, 12, 10), cal.UNKNOWN)
    assert cal.release_time(date(2021, 6, 15), days) == _et(date(2021, 6, 21), cal.UNKNOWN)


def test_the_tables_hold_no_release_before_its_report():
    for report, at in cal.IRREGULAR.items():
        assert at.date() > report
        assert at.timetz() == cal.UNKNOWN.replace(tzinfo=ET)
    days = cal.past_days()
    assert (days[0], days[-1], len(days)) == (date(2009, 12, 4), date(2026, 12, 30), 894)
    assert days == sorted(set(days))
    assert all(
        day.weekday() == cal.FRIDAY
        for day in days
        if day not in cal.MOVED.values() and day not in cal.WEDNESDAYS
    )
    for friday, day in cal.MOVED.items():
        assert friday.weekday() == cal.FRIDAY and 0 < (day - friday).days < 7


@pytest.mark.parametrize(("report", "out"), [
    (date(2014, 12, 23), date(2014, 12, 30)),  # Christmas and the 26th: a Tuesday release
    (date(2019, 12, 17), date(2019, 12, 20)),
    (date(2019, 12, 24), date(2019, 12, 30)),
    (date(2024, 12, 31), date(2025, 1, 6)),
    (date(2025, 12, 23), date(2025, 12, 29)),  # back on schedule after the 2025 shutdown
    (date(2026, 12, 8), date(2026, 12, 11)),  # the last Tuesday's report (#3979)
    (date(2026, 12, 14), date(2026, 12, 16)),  # then two a week: Monday's on Wednesday
    (date(2026, 12, 16), date(2026, 12, 18)),  # and Wednesday's on Friday
    (date(2026, 12, 21), date(2026, 12, 23)),
    (date(2026, 12, 23), date(2026, 12, 28)),  # Christmas is on the Friday
    (date(2026, 12, 28), date(2026, 12, 30)),
])  # fmt: skip
def test_the_past_schedule_gives_the_releases_that_the_cftc_announced(report, out):
    assert cal.release_time(report, cal.past_days()) == _et(out)


@pytest.mark.parametrize(("out", "first"), [
    (date(2023, 3, 8), False),  # a Wednesday after the ION incident, when a week had one report
    (date(2025, 11, 19), False),  # and one after the 2025 shutdown
    (date(2026, 12, 11), False),
    (date(2026, 12, 14), False),
    (date(2026, 12, 16), True),  # the first Wednesday release of the two a week
    (date(2026, 12, 18), False),
    (date(2027, 1, 4), False),  # a Friday release that New Year's Day moved to the Monday
    (date(2026, 12, 29), False),  # a Friday release can move by up to two business days
    (date(2027, 1, 7), True),  # a Wednesday release that a closure moved by a day
])  # fmt: skip
def test_the_first_release_of_a_week_s_two_is_midweek(out, first):
    assert cal.midweek(_et(out)) is first
    assert cal.midweek(_et(out).astimezone(UTC)) is first


@pytest.fixture
def tokyo(monkeypatch):
    """The machine's own zone is Tokyo, so a day read in it is wrong on every machine."""
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    clock.tzset()
    yield
    monkeypatch.undo()
    clock.tzset()


@pytest.mark.usefixtures("tokyo")
def test_midweek_reads_the_day_in_new_york():
    # 19:30 ET on Tuesday is Wednesday in UTC, and 19:30 ET on Thursday is Friday in UTC.
    assert not cal.midweek(datetime(2026, 12, 23, 0, 30, tzinfo=UTC))
    assert cal.midweek(datetime(2026, 12, 18, 0, 30, tzinfo=UTC))
