"""The FOMC's meetings, from the Fed's calendar page, as point-in-time events (#570)."""

# Reads data: tests/fixtures

import io
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from open_familyoffice.data.macro import fomc
from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.data.markets.fetchers import macro_calendar as pull
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

# A cut-down copy of the Fed's page, saved on 2026-11-28: 2025, 2023 and 2027, in its order.
PAGE = (Path(__file__).parent / "fixtures" / "fomccalendars.htm").read_text(encoding="utf-8")
ET = fomc.ET


def at(year, month, day, hour=0):
    return datetime(year, month, day, hour, tzinfo=ET)


# The page


def test_the_page_gives_each_meeting_of_each_year():
    found = fomc.meetings(PAGE)
    assert len(found) == 25 and {m.first.year for m in found} == {2023, 2025, 2027}
    jan = next(m for m in found if m.first == date(2023, 1, 31))
    assert jan.last == date(2023, 2, 1)  # "Jan/Feb 31-1" spans two months
    assert jan.minutes == date(2023, 2, 22) and jan.scheduled and not jan.projections


def test_a_star_marks_projections_and_a_notation_vote_is_unscheduled():
    found = fomc.meetings(PAGE)
    march = next(m for m in found if m.first == date(2025, 3, 18))
    assert march.projections and march.last == date(2025, 3, 19)
    vote = next(m for m in found if not m.scheduled)
    assert vote == fomc.Meeting(date(2025, 8, 22), date(2025, 8, 22), False, False, None)
    assert sum(not m.scheduled for m in found) == 1


def test_a_future_year_has_its_meetings_and_no_minutes_yet():
    later = [m for m in fomc.meetings(PAGE) if m.first.year == 2027]
    assert len(later) == 8 and all(m.minutes is None and m.scheduled for m in later)


def test_a_page_with_no_meetings_gives_none_and_an_unreadable_row_is_refused():
    assert fomc.meetings("<html>no meetings</html>") == []
    bad = ('<h4>2030 FOMC Meetings</h4><div class="fomc-meeting__month x"><strong>Smarch</strong>'
           '</div>\n<div class="fomc-meeting__date y">3-4</div>')  # fmt: skip
    with pytest.raises(ValueError, match="can't read the meeting 'Smarch' '3-4' of 2030"):
        fomc.meetings(bad)
    no_days = bad.replace("Smarch", "March").replace(">3-4<", ">TBD<")
    with pytest.raises(ValueError, match="can't read the meeting 'March' 'TBD' of 2030"):
        fomc.meetings(no_days)


def test_an_unscheduled_meeting_is_marked_so():
    row = ('<h4>2020 FOMC Meetings</h4><div class="fomc-meeting__month x"><strong>March</strong>'
           '</div>\n<div class="fomc-meeting__date y">15 (Unscheduled)</div>')  # fmt: skip
    assert fomc.meetings(row) == [
        fomc.Meeting(date(2020, 3, 15), date(2020, 3, 15), False, False, None)
    ]


# The series


def test_a_scheduled_statement_is_at_two_pm_and_known_from_the_start_of_its_year():
    bars = {b.time: b.values for b in fomc.bars(fomc.meetings(PAGE), "statement")}
    march = bars[at(2025, 3, 19, 14).astimezone(UTC).isoformat()]
    assert march == {"scheduled": 1.0, "projections": 1.0, "statement": 1.0,
                     KNOWN: at(2025, 1, 1).timestamp()}  # fmt: skip
    assert at(2025, 3, 19, 14).astimezone(UTC).isoformat() == "2025-03-19T18:00:00+00:00"  # EDT
    assert "2025-01-29T19:00:00+00:00" in bars  # EST in January


def test_an_unscheduled_statement_is_known_only_from_the_day_after():
    vote = next(b for b in fomc.bars(fomc.meetings(PAGE), "statement") if not b.values["scheduled"])
    assert vote.time == at(2025, 8, 22).astimezone(UTC).isoformat()
    assert vote.values[KNOWN] == at(2025, 8, 23).timestamp()


def test_minutes_are_released_at_two_pm_and_known_from_the_day_after_the_meeting():
    found = fomc.bars(fomc.meetings(PAGE), "minutes")
    assert len(found) == 16  # 2023 and 2025, but not the vote or 2027
    first = next(b for b in found if b.time.startswith("2023-02-22"))
    assert first.values == {"released": 1.0, KNOWN: at(2023, 2, 2).timestamp()}
    assert [b.time for b in found] == sorted(b.time for b in found)


def test_an_unknown_series_is_refused():
    with pytest.raises(ValueError, match="unknown series 'speeches': one of statement, minutes"):
        fomc.bars([], "speeches")


def test_a_meeting_is_read_point_in_time(tmp_path):
    store, source = Store(tmp_path), Source("macro-calendar", "fomc.statement")
    store.record(
        source, fomc.bars(fomc.meetings(PAGE), "statement"), datetime(2026, 11, 28, tzinfo=UTC)
    )
    known_2026 = store.as_of(source, at(2026, 12, 31))
    assert {b.time[:4] for b in known_2026} == {"2023", "2025"}  # 2027's meetings not yet
    assert len(store.as_of(source, at(2027, 1, 1))) == 25  # 2027 from its first day
    before_vote = store.as_of(source, at(2025, 8, 22, 12))
    assert all(b.values["scheduled"] for b in before_vote)


# The fetcher


HISTORY = Path(__file__).parent / "fixtures" / "fomchistorical"


@pytest.fixture
def fed(monkeypatch):
    requests = []

    def urlopen(request, timeout):
        requests.append((request, timeout))
        if request.full_url == fomc.URL:
            return io.BytesIO(PAGE.encode("utf-8"))
        saved = HISTORY / request.full_url.rsplit("fomchistorical", 1)[1]
        return io.BytesIO(saved.read_bytes() if saved.exists() else b"<html></html>")

    monkeypatch.setattr(fomc.urllib.request, "urlopen", urlopen)
    return requests


def test_the_fetcher_reads_each_year_s_page_then_the_calendar_with_a_generic_client_name(fed):
    bars = pull("fomc.minutes", "daily", None)
    urls = [request.full_url for request, _ in fed]
    assert urls == [fomc.HISTORY.format(year=y) for y in range(1936, 2021)] + [fomc.URL]
    assert all(timeout == 60 for _, timeout in fed)
    assert {request.get_header("User-agent") for request, _ in fed} == {web.AGENT}
    assert fetchers.FETCHERS["macro-calendar"] is pull
    # Eight release days in each saved year from 2007 to 2020, then 2023's and 2025's.
    assert len(bars) == 6 * 8 + 16
    assert bars[0].time.startswith("2007-02-21") and bars[-1].time.startswith("2025")


@pytest.mark.parametrize("symbol", ["statement", "fomc.speeches", "fomc"])
def test_a_symbol_outside_the_fomc_series_is_refused_before_any_request(fed, symbol):
    with pytest.raises(ValueError, match="is not one of fomc.statement, fomc.minutes"):
        pull(symbol, "daily", None)
    assert fed == []


# The countdown to the next statement (#820)


def _meeting(last, scheduled=True):
    return fomc.Meeting(last, last, scheduled, False, None)


def _days(bars):
    return {b.time[:10]: b.values["days"] for b in bars}


def test_weekdays_count_the_days_after_the_start_up_to_the_end():
    assert fomc.weekdays(date(2024, 1, 29), date(2024, 1, 31)) == 2
    assert fomc.weekdays(date(2024, 1, 26), date(2024, 1, 29)) == 1  # Friday to Monday
    assert fomc.weekdays(date(2024, 1, 31), date(2024, 1, 31)) == 0
    assert fomc.weekdays(date(2024, 1, 31), date(2024, 1, 30)) == 0


def test_ahead_is_one_on_the_eve_and_zero_on_the_day():
    found = [_meeting(date(2024, 1, 31)), _meeting(date(2024, 3, 20))]
    days = _days(fomc.ahead(found, date(2024, 2, 2)))
    assert (days["2024-01-29"], days["2024-01-30"], days["2024-01-31"]) == (2, 1, 0)
    assert days["2024-02-01"] == fomc.weekdays(date(2024, 2, 1), date(2024, 3, 20))
    assert "2024-02-03" not in days and "2024-02-04" not in days  # a weekend has no bar
    assert max(days) == "2024-02-02"  # nothing after the last day


def test_ahead_starts_with_the_first_announced_decision_at_midnight_in_new_york():
    bars = fomc.ahead([_meeting(date(1994, 2, 4))], date(1994, 2, 8))
    assert bars[0].time == "1994-02-04T05:00:00+00:00"  # 00:00 EST
    assert [b.values["days"] for b in bars] == [0, fomc.NONE_KNOWN, fomc.NONE_KNOWN]
    assert list(bars[0].values) == ["days"]  # no KNOWN: it is known at its own time


def test_ahead_skips_an_unscheduled_meeting():
    found = [_meeting(date(2024, 1, 31)), _meeting(date(2024, 1, 24), scheduled=False)]
    days = _days(fomc.ahead(found, date(2024, 1, 31)))
    assert (days["2024-01-23"], days["2024-01-24"]) == (6, 5)


def test_next_year_s_meeting_is_not_known_in_december():
    found = [_meeting(date(2024, 12, 18)), _meeting(date(2025, 1, 29))]
    days = _days(fomc.ahead(found, date(2025, 1, 2)))
    assert days["2024-12-18"] == 0
    assert days["2024-12-31"] == fomc.NONE_KNOWN
    assert days["2025-01-01"] == fomc.weekdays(date(2025, 1, 1), date(2025, 1, 29))


def test_ahead_runs_to_today_by_default_and_is_known_at_its_own_time(tmp_path):
    bars = fomc.bars([_meeting(date(2024, 1, 31))], "ahead")
    assert bars[-1].time[:10] <= datetime.now(fomc.ET).date().isoformat()
    assert fetchers.BACKFILL["macro-calendar"] == fetchers.timedelta(0)
    store, source = Store(tmp_path), Source("macro-calendar", "fomc.ahead")
    store.record(source, fomc.bars([_meeting(date(2024, 1, 31))], "ahead", date(2024, 2, 1)),
                 datetime(2026, 11, 28, tzinfo=UTC))  # fmt: skip
    from open_familyoffice.data.markets.actions import known_at

    eve = datetime(2024, 1, 30, 5, tzinfo=UTC)  # 00:00 EST on the eve
    seen = known_at(store.records(source), eve, fetchers.BACKFILL["macro-calendar"])
    assert seen[-1].values["days"] == 1 and seen[-1].time == eve


def test_the_fetcher_gives_the_countdown(fed):
    bars = pull("fomc.ahead", "daily", None)
    assert bars[0].time.startswith("1994-02-04") and set(bars[0].values) == {"days"}


def test_the_first_announced_decision_has_a_statement():
    (bar,) = fomc.bars([_meeting(fomc.FIRST_ANNOUNCED)], "statement")
    assert bar.values["statement"] == 1.0


def test_a_release_of_two_meetings_minutes_is_known_after_the_later_meeting():
    later = fomc.Meeting(date(2007, 10, 5), date(2007, 10, 5), False, False, date(2007, 10, 9))
    earlier = fomc.Meeting(date(2007, 9, 18), date(2007, 9, 18), True, False, date(2007, 10, 9))
    (bar,) = fomc.bars([later, earlier], "minutes")
    assert bar.values[KNOWN] == fomc._after(date(2007, 10, 5))


def test_ahead_runs_to_today_in_new_york(monkeypatch):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            day = 1 if tz is fomc.ET else 5  # another zone gives another day
            return datetime(2024, 2, day, 12, tzinfo=tz)

    monkeypatch.setattr(fomc, "datetime", Clock)
    bars = fomc.bars([_meeting(date(2024, 1, 31))], "ahead")
    assert bars[-1].time.startswith("2024-02-01")
