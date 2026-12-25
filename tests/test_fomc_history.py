"""The FOMC's history from the Fed's yearly pages, 1936 to 2020, as point-in-time events (#576)."""

# Reads data: tests/fixtures

from datetime import UTC, date, datetime, time
from pathlib import Path

import pytest

from open_familyoffice.data.macro import fomc
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

# Each year's page, saved on 2026-11-28 and cut to its events.
PAGES = Path(__file__).parent / "fixtures" / "fomchistorical"
ET = fomc.ET


def year(y):
    return fomc.history((PAGES / f"{y}.htm").read_text(encoding="utf-8"))


def on(found, first):
    return next(m for m in found if m.first == first)


def at(y, month, day, hour=0, minute=0):
    return datetime(y, month, day, hour, minute, tzinfo=ET)


# The pages, one era each


def test_1990_has_meetings_and_unscheduled_calls_with_no_statement_time_or_minutes():
    found = year(1990)
    assert len(found) == 12
    assert [m.first for m in found if not m.scheduled] == [
        date(1990, 4, 11), date(1990, 9, 7), date(1990, 9, 17), date(1990, 12, 7)
    ]  # fmt: skip
    assert on(found, date(1990, 2, 6)) == fomc.Meeting(
        date(1990, 2, 6), date(1990, 2, 7), True, False, None, None
    )
    assert all(m.minutes is None and m.announced is None for m in found)


def test_2008_has_calls_projections_and_statements_at_a_quarter_past_two():
    found = year(2008)
    assert len(found) == 14 and sum(not m.scheduled for m in found) == 6
    call = on(found, date(2008, 1, 21))  # a call, as the Fed cut its rate between meetings
    assert not call.scheduled and call.announced is None and call.minutes is None
    january = on(found, date(2008, 1, 29))
    assert january == fomc.Meeting(
        date(2008, 1, 29), date(2008, 1, 30), True, True, date(2008, 2, 20), time(14, 15)
    )
    assert [m.first.month for m in found if m.projections] == [1, 4, 6, 10]


def test_2015_s_statements_are_at_two():
    found = year(2015)
    assert len(found) == 8 and all(m.scheduled and m.announced == time(14) for m in found)
    assert on(found, date(2015, 12, 15)).minutes == date(2016, 1, 6)  # in the next year


def test_2020_leaves_out_the_cancelled_meeting_and_marks_the_crisis_meetings_unscheduled():
    found = year(2020)
    assert len(found) == 13 and date(2020, 3, 17) not in {m.first for m in found}
    march = on(found, date(2020, 3, 15))
    assert not march.scheduled and march.announced is None
    assert march.minutes == date(2020, 4, 8)
    votes = [m.first for m in found if not m.scheduled]
    assert votes == [date(2020, 3, d) for d in (2, 15, 19, 23, 31)] + [date(2020, 8, 27)]


def test_a_statement_s_own_release_date_is_not_read_as_the_minutes():
    found = year(2020)
    # "Statement (Released March 3, 2020)", and its minutes are in 15 March's.
    assert on(found, date(2020, 3, 2)).minutes is None
    assert on(found, date(2020, 3, 23)).minutes is None


# The forms of a heading


def test_a_meeting_across_two_months_in_each_form():
    assert on(year(2012), date(2012, 7, 31)).last == date(2012, 8, 1)  # "July 31-August 1"
    assert on(year(2013), date(2013, 4, 30)).last == date(2013, 5, 1)  # "April/May 30-1"
    assert on(year(1937), date(1937, 11, 29)).last == date(1937, 12, 1)  # "29 - December 1"


def test_one_heading_of_several_calls_gives_one_call_a_day():
    found = year(1987)
    october = [m.first.day for m in found if m.first.month == 10]
    assert october == [19, 20, 21, 22, 23, 26, 27, 28, 29, 30]
    assert all(not m.scheduled and m.first == m.last for m in found if m.first.month == 10)


def test_a_bare_unscheduled_heading_is_unscheduled():
    october = on(year(2013), date(2013, 10, 16))  # "October 16 (unscheduled) - 2013"
    assert not october.scheduled and october.announced is None


def test_an_unreadable_heading_or_month_is_refused():
    with pytest.raises(ValueError, match="can't read the heading 'Sometime Meeting - 1950'"):
        fomc.history("<h5>Sometime Meeting - 1950</h5>")
    with pytest.raises(ValueError, match="no month is called 'Smarch'"):
        fomc.history("<h5>Smarch 3 Meeting - 1950</h5>")
    assert fomc.history("<html>no events</html>") == []


@pytest.mark.parametrize(("name", "number"), [("Feb", 2), ("Sept", 9), ("December", 12)])
def test_a_month_is_read_from_its_name_or_its_first_letters(name, number):
    assert fomc._month(name) == number


def test_two_letters_are_not_enough_for_a_month():
    with pytest.raises(ValueError, match="no month is called 'Ma'"):
        fomc._month("Ma")


# The statement's time


@pytest.mark.parametrize(
    ("last", "expected"),
    [
        (date(1994, 2, 3), None),  # before the first decision announced on the day
        (date(1994, 2, 4), time(14, 15)),
        (date(2012, 12, 12), time(14, 15)),
        (date(2013, 1, 30), time(14)),
    ],
)
def test_the_statement_s_time_is_set_by_its_era(last, expected):
    assert fomc.statement_time(last) == expected


def test_a_statement_before_1994_is_marked_as_none_at_midnight():
    bars = fomc.bars(year(1990), "statement")
    first = bars[0]
    assert first.time == at(1990, 2, 7).astimezone(UTC).isoformat()
    assert first.values == {
        "scheduled": 1.0, "projections": 0.0, "statement": 0.0, KNOWN: at(1990, 1, 1).timestamp()
    }  # fmt: skip


def test_a_statement_from_1994_has_its_time():
    bars = {b.time: b.values for b in fomc.bars(year(2008), "statement")}
    january = bars[at(2008, 1, 30, 14, 15).astimezone(UTC).isoformat()]
    assert january["statement"] == 1.0 and january["projections"] == 1.0
    call = bars[at(2008, 1, 21).astimezone(UTC).isoformat()]
    assert call == {"scheduled": 0.0, "projections": 0.0, "statement": 1.0,
                    KNOWN: at(2008, 1, 22).timestamp()}  # fmt: skip


# The minutes


def test_one_release_of_several_meetings_minutes_is_one_bar_known_after_the_last():
    bars = fomc.bars(year(2007), "minutes")
    october = [b for b in bars if b.time.startswith("2007-10-09")]
    # The calls of 10 and 16 August, and the meeting of 18 September.
    assert len(october) == 1
    assert october[0].values == {"released": 1.0, KNOWN: at(2007, 9, 19).timestamp()}
    assert len(bars) == 8 and [b.time for b in bars] == sorted(b.time for b in bars)


# Point-in-time


def test_the_history_is_read_point_in_time(tmp_path):
    store, source = Store(tmp_path), Source("macro-calendar", "fomc.statement")
    store.record(source, fomc.bars(year(2008), "statement"), datetime(2026, 11, 28, tzinfo=UTC))
    known = store.as_of(source, at(2008, 1, 21, 12))
    assert len(known) == 9  # the eight meetings from 1 January, and the call of 9 January
    assert sum(not b.values["scheduled"] for b in known) == 1
    assert len(store.as_of(source, at(2008, 1, 22))) == 10  # the call of 21 January
    assert store.as_of(source, at(2007, 12, 31)) == []
