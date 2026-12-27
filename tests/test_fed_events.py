"""The Fed's events other than FOMC meetings as point-in-time events (#1400)."""

# Reads data: registry/tickers

import json
import time as time_module
from datetime import UTC, date, datetime, time
from pathlib import Path

import pytest
import yaml

from open_familyoffice.data.macro import fomc, refunding
from open_familyoffice.data.macro.fed import events as e
from open_familyoffice.data.macro.fed import pages as p
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 2, 20, tzinfo=UTC)
CHAIR = "Chair Jerome H. Powell"
REPORT = "Semiannual Monetary Policy Report to the Congress"


def _et(*when: int) -> datetime:
    return datetime(*when, tzinfo=ET)


def _beige(year: int, *days: str, colon: str = "") -> str:
    """A Beige Book page, as the Fed's site writes it."""
    cells = "".join(f'<tr>\n<td>{day}{colon} <a href="x">HTML</a></td></tr>' for day in days)
    return f'<td>May 1</td><th colspan="4" id="year">{year}</th>{cells}'


def _item(day: str, speaker: str, title: str, place: str, turned: bool = False) -> str:
    """One entry of a list to 2005. Some give the speaker before the title."""
    parts = [f'<div class="title">\n<a href="x">{title}</a></div>',
             f'<div class="speaker">{speaker}<br /></div>']  # fmt: skip
    return (f"<li>\n {day} \n{''.join(parts[::-1] if turned else parts)}"
            f'<div class="location">{place}</div></li>')  # fmt: skip


def _list(*items: str) -> str:
    """A list to 2005, with the site's menu before it."""
    return f"<li>menu</li><!-- for old years --><ul>{''.join(items)}</ul>"


def _row(stamp: str, title: str, speaker: str = CHAIR, place: str = "", note: str = "") -> dict:
    """One entry of a JSON feed."""
    return {"d": stamp, "t": title, "s": speaker, "lo": place, "a": note}


def _feed(*rows: dict) -> str:
    """A JSON feed, which ends with its own date."""
    return json.dumps([*rows, {"updateDate": "Last update: December 1, 2026"}])


def _event(kind: str, month: str, days: str, title: str = "x", **more: str) -> dict:
    """One entry of the calendar."""
    return {"type": kind, "month": month, "days": days, "title": title, **more}


def _fomc(year: int, *meetings: tuple[str, str]) -> str:
    """The FOMC's calendar page, with one year."""
    rows = "".join(f'<div class="fomc-meeting__month"><strong>{month}</strong></div>\n'
                   f'<div class="fomc-meeting__date">{days}</div>'
                   for month, days in meetings)  # fmt: skip
    return f"<h4>{year} FOMC Meetings</h4>{rows}"


TOLD = ("Federal Reserve Board announces that results from its annual bank stress test will be "
        "released on Wednesday, June 24, at 4 p.m. EDT.")  # fmt: skip
PRESS = _feed(
    _row("12/1/2026 9:00:00 AM", "Another release"),
    _row("6/24/2026 5:00:00 PM", "Agencies comment on the stress test"),
    _row("6/24/2026 4:00:00 PM", "Federal Reserve Board&#39;s annual bank stress test confirms"),
    _row("6/24/2026 9:00:00 AM", "Orders on banking applications"),
    _row("6/9/2026 4:00:00 PM", TOLD),
)
CALENDAR = json.dumps({"events": [
    {},
    _event("events", "", "4", "Beige Book"),
    _event("Beige", "2026-12", "1"),
    _event("Beige", "2027-01", "14"),
    _event("Beige", "2026-12", "2"),
    _event("Testimony", "2026-12", "2, 3", f"Testimony--{CHAIR}", description=REPORT),
    _event("Testimony", "2026-12", "4", "Testimony - Governor Lisa D. Cook", description=REPORT),
    _event("Testimony", "2026-12", "8", f"Testimony - {CHAIR}", description="Supervision"),
    _event("Testimony", "2026-12", "9", f"Testimony - {CHAIR}"),
    _event("Speeches", "2027-08", "27", f"Speech - {CHAIR}", location="At Jackson Hole, Wyo."),
    _event("Speeches", "2027-08", "28", "Speech - Vice Chair Philip N. Jefferson",
           location="At Jackson Hole, Wyo."),
    _event("Speeches", "2027-08", "29", f"Speech - {CHAIR}", location="At Yale"),
    _event("Speeches", "2027-08", "30", f"Speech - {CHAIR}"),
    _event("Stat", "2027-08", "26", f"H.4.1 - {CHAIR}", location="Jackson Hole",
           description=REPORT),
], "announcement": []})  # fmt: skip
PAGES = {
    e.BEIGE_NEWEST: _beige(2026, "October 14", "November 25", colon=":"),
    e.BEIGE_YEAR.format(year=2025): _beige(2025, "January 15", "November 27"),
    fomc.URL: (_fomc(2025, ("January", "28-29"), ("December", "9-10"))
               + _fomc(2026, ("October", "27-28"), ("December", "8-9"))
               + _fomc(2027, ("January", "26-27"), ("March", "16-17"))),
    e.SPEECHES: _feed(
        _row("12/1/2026 1:00:00 PM", "B", "Governor Lisa D. Cook"),
        _row("12/1/2026 1:00:00 PM", "A", "Vice Chair for Supervision Michelle W. Bowman"),
        _row("12/1/2026 1:00:00 PM", "C", "Governor Christopher J. Waller"),
        _row("8/28/2026 10:05:00 AM", "In Our Time", "Chairman Kevin Warsh",
             "A symposium, Jackson Hole, Wyoming"),
        _row("8/21/2009 12:45:00 PM", "Dictum", "Brian F. Madigan, Director", "Jackson Hole"),
        _row("8/22/2008", "Risk", "Chairman Ben S. Bernanke", "Jackson Hole, Wyoming")),
    e.HEARINGS: _feed(
        _row("7/14/2026 8:30:00 AM", REPORT, note="Identical remarks to the Senate on July 15, "
             "2026."),
        _row("7/20/2026 9:00:00 AM", REPORT, "Governor Lisa D. Cook"),
        _row("7/21/2026 9:00:00 AM", "Supervision")),
    e.PRESS: PRESS,
    e.CALENDAR: CALENDAR,
    e.H41_DATES: json.dumps([
        {"yearValue": "2026", "Months": [{"Dates": ["20261119", "20261127", "20261203"]}]},
        {"yearValue": "2005", "Months": [{"Dates": ["20050305"]}, {"Dates": ["20050310"]}]}]),
}  # fmt: skip
LAST = "2026-11-02T00:00:00+00:00"


def _bars(series: str, last: str | None = LAST, now: datetime = NOW) -> list:
    return e.bars(PAGES.__getitem__, series, last, now)


def _known(bars) -> list[tuple[datetime, datetime]]:
    """Each bar's time, and when it was known, in New York."""
    return [(datetime.fromisoformat(b.time).astimezone(ET),
             datetime.fromtimestamp(b.values[KNOWN], ET)) for b in bars]  # fmt: skip


def _fields(bars) -> list[dict[str, float]]:
    return [{k: v for k, v in b.values.items() if k != KNOWN} for b in bars]


# The pages.


def test_a_beige_book_page_gives_its_days_under_each_year():
    page = _beige(2026, "January 14", "March 4", colon=":") + _beige(2025, "May 7", "Note 1")
    page = page.replace("<td>May 1</td>", "")
    assert p.beige_books(page) == {
        2026: [date(2026, 1, 14), date(2026, 3, 4)], 2025: [date(2025, 5, 7)]}  # fmt: skip
    assert p.beige_books(_beige(2027)) == {2027: []}  # early in January
    with pytest.raises(ValueError, match="^a Beige Book page gives no year$"):
        p.beige_books("<td>May 1</td>")


@pytest.mark.parametrize(("speaker", "role"), [
    ("Chair Janet L. Yellen", "chair"), ("Chairman Alan Greenspan", "chair"),
    ("Chair Pro Tempore Jerome H. Powell ", "chair"), (" Vice Chair Lael Brainard", "vice_chair"),
    ("Vice Chairman for Supervision and Chair of the Financial Stability Board Randal K. Quarles",
     "vice_chair"),
    ("Governor Lisa D. Cook", "governor"), ("Brian F. Madigan, Director", None),
    ("Esther George, President", None),
])  # fmt: skip
def test_each_speaker_s_role(speaker, role):
    assert p._role(speaker) == role


def test_a_list_to_2005_gives_entries_in_either_order():
    page = _list(
        _item("July 20, 2005", "Chairman Alan Greenspan", "The &amp; report", "The House<br>note"),
        _item("May 3, 2005", "Governor Mark W. Olson", "Relief", "Senate", turned=True),
    )
    assert p.listed(page) == [
        p.Remarks(date(2005, 7, 20), None, "chair", "The & report", "The House note"),
        p.Remarks(date(2005, 5, 3), None, "governor", "Relief", "Senate")]  # fmt: skip


def test_a_list_that_does_not_read_in_full_is_refused():
    good = _item("May 3, 2005", CHAIR, "x", "y")
    for broken in ("<li>May 3, 2005 " + "z" * 90, good.replace("May 3, 2005", "Undated")):
        with pytest.raises(ValueError, match="^can't read an entry of the Fed's list: '") as error:
            p.listed(_list(good, broken))
        assert len(str(error.value)) <= len("can't read an entry of the Fed's list: ''") + 80
    with pytest.raises(ValueError, match="^a list of the Fed's speeches or testimony has no ent"):
        p.listed("<li>menu</li>")


def test_a_feed_gives_the_time_when_it_has_one():
    got = p.remarks(_feed(_row("7/4/2026 1:05:00 PM", "A&#39;s", CHAIR, "Yale", "A note"),
                          _row("6/12/2008", "B", "Staff")))  # fmt: skip
    assert got == [p.Remarks(date(2026, 7, 4), time(13, 5), "chair", "A's", "Yale A note"),
                   p.Remarks(date(2008, 6, 12), None, None, "B", " ")]  # fmt: skip


@pytest.mark.parametrize(("title", "is_report"), [
    (REPORT, True), ("The Federal Reserve's semiannual monetary report", True),
    ("The Federal Reserve's midyear report on monetary policy", True),
    ("The Federal Reserve's report on monetary policy", True), ("Monetary policy", False),
    ("Follow-up to the semiannual monetary policy report to the Congress", False),
])  # fmt: skip
def test_the_titles_of_the_monetary_policy_report(title, is_report):
    found = p.hearings([p.Remarks(date(2003, 4, 30), None, "chair", title, "")])
    assert bool(found) == is_report


def test_the_first_hearing_names_the_second():
    def said(day: date, place: str = "", at: time | None = None, role: str = "chair"):
        return p.Remarks(day, at, role, REPORT, place)

    ten = time(10)
    found = p.hearings([
        said(date(2026, 7, 14), "Identical remarks on July 15, 2026.", ten),
        said(date(2001, 2, 28), "This updates the testimony of February 13, 2001"),
        said(date(2001, 2, 13), at=ten),
        said(date(2001, 3, 30)), said(date(2001, 5, 14)), said(date(2001, 6, 29)),
        said(date(2009, 1, 1), role="governor"),
    ])  # fmt: skip
    assert found == {
        date(2001, 2, 13): (ten, True), date(2001, 2, 28): (None, False),
        date(2001, 3, 30): (None, False), date(2001, 5, 14): (None, False),  # 45 days
        date(2001, 6, 29): (None, True),  # 46 days
        date(2026, 7, 14): (ten, True), date(2026, 7, 15): (None, False)}  # fmt: skip
    # The second hearing's own entry gives its time, whichever is read first.
    both = [said(date(2026, 7, 15), at=ten), said(date(2026, 7, 14), "on July 15, 2026", ten)]
    assert p.hearings(both) == p.hearings(both[::-1]) == {
        date(2026, 7, 14): (ten, True), date(2026, 7, 15): (ten, False)}  # fmt: skip


def test_jackson_hole_is_the_chair_s_first_speech_there_each_year():
    def said(day: date, role: str = "chair", place: str = "Jackson Hole, Wyoming"):
        return p.Remarks(day, time(10), role, "x", place)

    assert p.jackson_hole([
        said(date(2005, 8, 27)), said(date(2005, 8, 26)), said(date(2005, 8, 1), place="Yale"),
        said(date(2006, 8, 25)), said(date(2015, 8, 29), "vice_chair"),
    ]) == {date(2005, 8, 26): time(10), date(2006, 8, 25): time(10)}  # fmt: skip


def test_a_stress_test_is_paired_with_its_announcement():
    (got,) = p.stress_tests(PRESS)
    assert got == p.StressTest(
        _et(2026, 6, 24, 16), date(2026, 6, 24), _et(2026, 6, 9, 16), False)  # fmt: skip


def test_a_stress_test_s_announcement_in_each_wording():
    second = ("Federal Reserve Board announces results from second round of bank stress tests will "
              "be released Friday, December 18, at 4:30 p.m. EST")  # fmt: skip
    both = ("Federal Reserve Board announces that results from both its Dodd-Frank Act stress "
            "tests and the related Comprehensive Capital Analysis and Review will be released on "
            "Thursday, June 25, at 4:30 p.m. EDT")  # fmt: skip
    got = p.stress_tests(_feed(_row("12/4/2020 2:00:00 PM", second),
                               _row("6/25/2020", "Results of stress tests"),
                               _row("6/9/2020 4:00:00 PM", both)))  # fmt: skip
    assert got == [
        p.StressTest(_et(2020, 6, 25), date(2020, 6, 25), _et(2020, 6, 9, 16), True),
        p.StressTest(None, date(2020, 12, 18), _et(2020, 12, 4, 14), False)]  # fmt: skip


def test_an_announced_stress_test_that_never_came_is_refused():
    told, other = _row("6/9/2026 4:00:00 PM", TOLD), "Another release"
    (coming,) = p.stress_tests(_feed(told, _row("6/24/2026 9:00:00 AM", other)))
    assert coming.at is None  # it can still come out later that day
    with pytest.raises(ValueError, match="^no stress test results came out on 2026-06-24, the an"):
        p.stress_tests(_feed(told, _row("6/25/2026 9:00:00 AM", other)))


def test_the_past_stress_tests():
    assert p._et(2009, 5, 7, 17, 0).isoformat() == "2009-05-07T17:00:00-04:00"
    assert len(p.PAST_TESTS) == 16
    assert [t.day for t in p.PAST_TESTS] == sorted(t.day for t in p.PAST_TESTS)
    assert all(t.at.date() == t.day and t.at.year < 2020 for t in p.PAST_TESTS)
    assert all(t.announced < t.at for t in p.PAST_TESTS if t.announced)
    # In 2012 the results came out two days early, with no notice.
    assert [t.day for t in p.PAST_TESTS if t.announced is None] == [date(2012, 3, 13)]
    assert sum(t.ccar for t in p.PAST_TESTS) == 8


def test_the_calendar_gives_the_events_to_come():
    assert p.upcoming(CALENDAR, date(2026, 12, 2)) == {
        "beige_book": {date(2026, 12, 2), date(2027, 1, 14)},
        "testimony": {date(2026, 12, 2), date(2026, 12, 3)},
        "jackson_hole": {date(2027, 8, 27)}}  # fmt: skip


# The series.


@pytest.mark.parametrize(("meeting", "day"), [
    (date(2026, 12, 9), date(2026, 11, 25)),  # a Wednesday
    (date(1998, 3, 31), date(1998, 3, 18)),  # a Tuesday
    (date(2024, 11, 7), date(2024, 10, 23)),  # a Thursday
])  # fmt: skip
def test_the_usual_day_of_a_beige_book(meeting, day):
    assert e.usual(meeting) == day


def test_a_beige_book_on_its_usual_day_is_known_from_january():
    got = _bars("beige_book")
    assert _known(got) == [
        (_et(2025, 1, 15, 14), _et(2025, 1, 1)),
        (_et(2025, 11, 27, 14), _et(2025, 11, 26)),  # a day late, so known the day before
        (_et(2026, 10, 14, 14), _et(2026, 1, 1)),
        (_et(2026, 11, 25, 14), _et(2026, 1, 1)),
    ]
    assert _fields(got) == [{"released": 1.0}] * 4


def test_the_usual_days_read_the_fomc_s_years_and_the_cancelled_meeting():
    title = "<h5>{} Meeting - {}</h5><p>x</p><h5>{} Conference Call - {}</h5><p>x</p>"
    pages = {fomc.URL: _fomc(2021, ("January", "26-27"), ("March", "3 (unscheduled)"))}
    for year in (2019, 2020):
        pages[fomc.HISTORY.format(year=year)] = title.format(
            "January 28-29", year, "February 5", year)  # fmt: skip
    asked = []
    got = e.usual_days(lambda url: asked.append(url) or pages[url], 2019)
    assert got == {date(2021, 1, 13), date(2020, 1, 15), date(2019, 1, 16), date(2020, 3, 4)}
    assert len(asked) == 3


def test_the_beige_book_that_the_page_of_2003_leaves_out():
    pages = {
        e.BEIGE_NEWEST: _beige(2005, "January 19"),
        **{e.BEIGE_YEAR.format(year=year): _beige(year, "October 15") for year in (2003, 2004)},
    }
    assert e.beige_books(pages.__getitem__, 2003) == [
        date(2003, 9, 3), date(2003, 10, 15), date(2004, 10, 15), date(2005, 1, 19)]  # fmt: skip
    assert e.beige_books(pages.__getitem__, 2004) == [date(2004, 10, 15), date(2005, 1, 19)]


def test_testimony_is_known_from_the_day_before():
    got = _bars("testimony")
    assert _known(got) == [
        (_et(2026, 7, 14, 8, 30), _et(2026, 7, 13)),
        (_et(2026, 7, 15, 10), _et(2026, 7, 14)),  # an assumed time
    ]
    assert _fields(got) == [{"released": 1.0, "first": 1.0}, {"released": 1.0, "first": 0.0}]


def _with_lists(**days: str) -> dict[str, str]:
    """The pages with a list for each year to 2005, whose entries are the chair's."""
    lists = {e.LIST.format(kind=kind, year=year): _list(
        _item(days.get(f"{kind}{year}", f"May 1, {year}"), CHAIR, REPORT, "Jackson Hole"))
        for kind in ("speech", "testimony") for year in range(1996, 2006)}  # fmt: skip
    return PAGES | lists


def test_the_lists_to_2005_come_before_the_feed():
    pages = _with_lists(testimony1998="July 24, 1998")
    days = [at.date() for at, _ in _known(e.bars(pages.__getitem__, "testimony", None, NOW))]
    assert date(1998, 7, 21) in days and date(1998, 7, 24) not in days  # the list's wrong day
    assert days[0] == date(1996, 5, 1) and days[-1] == date(2026, 7, 15) and len(days) == 12
    asked = []
    last = "2005-03-01T00:00:00+00:00"
    e.bars(lambda url: asked.append(url) or pages[url], "speech", last, NOW)
    assert asked == [e.LIST.format(kind="speech", year=y) for y in (2004, 2005)] + [e.SPEECHES]


def test_the_jackson_hole_speech_is_known_from_the_day_before():
    pages = _with_lists()
    got = e.bars(pages.__getitem__, "jackson_hole", None, NOW)[-2:]
    assert _known(got) == [
        (_et(2008, 8, 22, 10), _et(2008, 8, 21)),  # an assumed time
        (_et(2026, 8, 28, 10, 5), _et(2026, 8, 27)),
    ]
    assert _fields(got) == [{"released": 1.0}] * 2
    assert len(_bars("jackson_hole")) == 1  # an incremental pull starts at the year before


def test_a_speech_is_known_only_when_it_is_given():
    got = e.speeches(p.remarks(PAGES[e.SPEECHES]))
    assert _known(got) == [
        (_et(2008, 8, 22), _et(2008, 8, 23)),  # no time, so known from the day after
        (_et(2026, 8, 28, 10, 5), _et(2026, 8, 28, 10, 5)),
        (_et(2026, 12, 1, 13), _et(2026, 12, 1, 13)),
    ]
    assert _fields(got) == [
        {"chair": 1.0, "vice_chair": 0.0, "governor": 0.0},
        {"chair": 1.0, "vice_chair": 0.0, "governor": 0.0},
        {"chair": 0.0, "vice_chair": 1.0, "governor": 2.0},  # three at one time
    ]
    assert _bars("speech") == got[1:]


def test_a_stress_test_is_known_from_its_announcement():
    got = e.bars(PAGES.__getitem__, "stress_test", None, NOW)
    known = dict(_known(got))
    assert len(got) == 17
    assert known[_et(2026, 6, 24, 16)] == _et(2026, 6, 9, 16)
    assert known[_et(2012, 3, 13, 16, 30)] == _et(2012, 3, 13, 16, 30)  # no notice
    assert _fields(got)[:2] == [{"released": 1.0, "ccar": 0.0}, {"released": 1.0, "ccar": 1.0}]
    pages = {e.PRESS: _feed(_row("6/9/2026 4:00:00 PM", TOLD))}
    assert e.bars(pages.__getitem__, "stress_test", LAST, NOW) == []  # still to come


def test_the_h41_is_known_from_the_day_before():
    got = e.bars(PAGES.__getitem__, "h41", None, NOW)
    assert _known(got) == [
        (_et(2005, 3, 3, 16, 30), _et(2005, 3, 2)),  # the list says 5 March, a Saturday
        (_et(2005, 3, 10, 16, 30), _et(2005, 3, 9)),
        (_et(2026, 11, 19, 16, 30), _et(2026, 11, 18)),
        (_et(2026, 11, 27, 16, 30), _et(2026, 11, 26)),
    ]
    assert _fields(got) == [{"released": 1.0}] * 4


def test_only_events_that_have_passed_since_the_year_before_are_kept():
    at = _et(2026, 11, 27, 16, 30)
    assert len(_bars("h41", now=at)) == 2
    assert len(_bars("h41", now=at.replace(minute=29))) == 1
    pages = {e.H41_DATES: json.dumps([{"Months": [{"Dates": ["20241231", "20250101"]}]}])}
    got = e.bars(pages.__getitem__, "h41", LAST, NOW)
    assert [at.date() for at, _ in _known(got)] == [date(2025, 1, 1)]


def test_an_event_at_the_first_moment_of_the_first_year_is_kept():
    pages = {e.SPEECHES: _feed(_row("1/1/2025", "x"), _row("12/31/2024 11:59:00 PM", "x"))}
    got = e.bars(pages.__getitem__, "speech", LAST, NOW)
    assert [b.time for b in got] == ["2025-01-01T05:00:00+00:00"]


def test_the_countdown_sees_only_what_was_known():
    seen = _et(2026, 6, 9, 0).timestamp()
    events = {"one": {date(2026, 6, 15): seen, date(2026, 6, 10): seen + 1}, "none": {}}
    got = e.countdown(events, date(2026, 6, 8), date(2026, 6, 16))
    assert [(b.time, b.values["one"]) for b in got] == [
        ("2026-06-08T04:00:00+00:00", 999.0),
        ("2026-06-09T04:00:00+00:00", 4.0),  # known at that moment
        ("2026-06-10T04:00:00+00:00", 0.0),
        ("2026-06-11T04:00:00+00:00", 2.0), ("2026-06-12T04:00:00+00:00", 1.0),
        ("2026-06-15T04:00:00+00:00", 0.0), ("2026-06-16T04:00:00+00:00", 999.0),
    ]  # fmt: skip
    assert {b.values["none"] for b in got} == {999.0}


def test_ahead_counts_to_each_kind_of_event():
    days = {b.time[:10]: b.values for b in _bars("ahead")}
    assert min(days) == "2025-01-01" and max(days) == "2026-12-02"
    assert set(days["2025-01-01"]) == set(e.COUNTED)
    assert days["2025-01-14"]["beige_book"] == 1.0 and days["2025-01-15"]["beige_book"] == 0.0
    assert days["2025-11-25"]["beige_book"] == 999.0 and days["2025-11-26"]["beige_book"] == 1.0
    assert days["2026-07-10"]["testimony"] == 999.0 and days["2026-07-13"]["testimony"] == 1.0
    assert days["2026-07-14"]["testimony"] == 0.0 and days["2026-07-15"]["testimony"] == 0.0
    assert days["2026-08-26"]["jackson_hole"] == 999.0 and days["2026-08-27"]["jackson_hole"] == 1
    assert days["2026-06-09"]["stress_test"] == 999.0  # announced at 16:00 that day
    assert days["2026-06-10"]["stress_test"] == 10.0
    assert days["2026-12-02"] == {"beige_book": 0.0, "testimony": 0.0, "jackson_hole": 999.0,
                                  "stress_test": 999.0}  # fmt: skip


def test_ahead_takes_the_calendar_s_day_before_the_usual_one():
    # The calendar has 14 January, and the FOMC's schedule implies 13 January and 3 March.
    def beige(day: datetime, calendar: str = CALENDAR) -> float:
        pages = PAGES | {e.CALENDAR: calendar}
        return e.bars(pages.__getitem__, "ahead", LAST, day)[-1].values["beige_book"]

    assert beige(_et(2027, 1, 4)) == 42.0  # 3 March: 14 January is not known yet
    assert beige(_et(2027, 1, 13)) == 1.0
    assert beige(_et(2027, 1, 4), '{"events": []}') == 7.0  # 13 January, from the schedule
    assert beige(_et(2027, 1, 13), '{"events": []}') == 0.0
    later = json.dumps({"events": [_event("Beige", "2027-01", "20")]})  # a week after: another
    assert beige(_et(2027, 1, 4), later) == 7.0


def test_ahead_starts_with_the_first_beige_book_listed():
    pages = _with_lists() | {
        e.BEIGE_YEAR.format(year=y): _beige(y, "October 30") for y in range(1996, 2026)
    }
    pages |= {fomc.HISTORY.format(year=y): "" for y in fomc.YEARS}
    first = e.bars(pages.__getitem__, "ahead", None, NOW)[0]
    assert first.time == "1996-10-30T05:00:00+00:00" and first.values["beige_book"] == 0.0


@pytest.fixture
def _in_tokyo(monkeypatch):
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time_module.tzset()
    yield
    monkeypatch.undo()
    time_module.tzset()


@pytest.mark.usefixtures("_in_tokyo")
def test_the_store_s_times_are_utc_wherever_the_pull_runs():
    assert {s: _bars(s)[-1].time for s in e.SERIES} == {
        "beige_book": "2026-11-25T19:00:00+00:00",
        "testimony": "2026-07-15T14:00:00+00:00",
        "jackson_hole": "2026-08-28T14:05:00+00:00",
        "stress_test": "2026-06-24T20:00:00+00:00",
        "speech": "2026-12-01T18:00:00+00:00",
        "h41": "2026-11-27T21:30:00+00:00",
        "ahead": "2026-12-02T05:00:00+00:00",
    }


@pytest.mark.usefixtures("_in_tokyo")
def test_the_days_are_new_york_s():
    late = datetime(2026, 12, 3, 4, tzinfo=UTC)  # 23:00 on 2 December in New York
    assert _bars("ahead", now=late)[-1].time == "2026-12-02T05:00:00+00:00"


def test_a_read_says_how_far_it_is(monkeypatch):
    said = []

    class Bar:
        def __init__(self, what, total):
            said.append((what, total))

        def step(self):
            said.append("step")

    monkeypatch.setattr(e, "Progress", Bar)
    pages = _with_lists() | {fomc.HISTORY.format(year=2020): ""}
    e.beige_books(pages.__getitem__, 2025)
    e.usual_days(pages.__getitem__, 2020)
    e._remarks(pages.__getitem__, "speech", 2005)
    assert said == [("Beige Book years read", 1), "step", ("FOMC years read", 1), "step",
                    ("years of the Fed's speech read", 1), "step"]  # fmt: skip


def test_an_unknown_series_is_refused():
    with pytest.raises(ValueError, match="^'tone' is not one of fed's series: beige_book, "
                       "testimony, jackson_hole, stress_test, speech, h41, ahead$"):  # fmt: skip
        _bars("tone")


def test_fetch_asks_with_the_project_s_agent(monkeypatch):
    seen, read = [], []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def urlopen(req, timeout):
        seen.append((req.full_url, req.get_header("User-agent"), timeout))
        return Response()

    monkeypatch.setattr(e.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(e.web, "read", lambda *got: read.append(got) or b"\xef\xbb\xbf\xc3\xa9\x92")
    assert e.fetch("https://example.test/x") == "é\ufffd"  # no byte order mark
    assert isinstance(read[0][0], Response)
    assert read[0][1:] == ("https://example.test/x", fomc.PAGE_MAX)
    assert seen == [("https://example.test/x", web.AGENT, 60)]


def test_the_macro_calendar_reads_a_series_of_the_fed(monkeypatch):
    asked = []
    monkeypatch.setattr(refunding, "_CACHE", {})
    monkeypatch.setattr(e, "fetch", lambda url: asked.append(url) or PAGES[url])
    got = fetchers.macro_calendar("fed.stress_test", "daily", LAST)
    assert [b.time for b in got] == ["2026-06-24T20:00:00+00:00"]
    assert fetchers.macro_calendar("fed.stress_test", "daily", LAST) == got
    assert asked == [e.PRESS]  # each page is read once an hour


def test_every_series_has_a_ticker():
    symbols = {s["symbol"] for path in Path("registry/tickers").glob("FED-*.yaml")
               for s in yaml.safe_load(path.read_text())["sources"]
               if s["dataset"] == "macro-calendar"}  # fmt: skip
    assert symbols == {f"{e.FAMILY}.{s}" for s in e.SERIES}
