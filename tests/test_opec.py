"""OPEC's and OPEC+'s ministerial meetings as point-in-time events (#1403)."""

# Reads data: registry/tickers

import time as time_module
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
import yaml

from open_familyoffice.data.macro import fomc
from open_familyoffice.data.macro.energy import opec
from open_familyoffice.data.macro.energy import opec_table as table
from open_familyoffice.data.macro.energy.opec_table import CONFERENCE, PLUS, VOLUNTARY, Meeting
from open_familyoffice.data.markets import fetchers
from open_familyoffice.store.store import KNOWN

FRIDAY, MONDAY = date(2024, 3, 1), date(2024, 3, 4)


@pytest.fixture(autouse=True)
def tokyo(monkeypatch):
    """Run in Tokyo, so that the local zone can pass for neither Vienna nor UTC."""
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time_module.tzset()
    yield
    monkeypatch.undo()
    time_module.tzset()


def _clock(monkeypatch, now: datetime):
    """Set the time of a pull."""

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz)

    monkeypatch.setattr(opec, "datetime", Clock)


def _known(bar) -> str:
    return datetime.fromtimestamp(bar.values[KNOWN], UTC).isoformat()


def _days(bars) -> dict[str, float]:
    """Each bar's day in Vienna, with its count."""
    return {datetime.fromisoformat(b.time).astimezone(opec.VIENNA).date().isoformat():
            b.values["days"] for b in bars}  # fmt: skip


# The meetings


def test_a_meeting_is_at_the_end_of_its_day_in_vienna_and_known_from_the_end_of_its_notice():
    late = Meeting(date(2024, 6, 2), PLUS, date(2023, 11, 30))
    winter, summer = opec.meetings((late, Meeting(date(2024, 1, 10), CONFERENCE, date(2024, 1, 3))))
    assert winter.time == "2024-01-10T23:00:00+00:00" and summer.time == "2024-06-02T22:00:00+00:00"
    assert _known(winter) == "2024-01-03T23:00:00+00:00"
    assert _known(summer) == "2023-11-30T23:00:00+00:00"


def test_a_meeting_with_no_notice_is_known_only_when_it_is_over():
    (bar,) = opec.meetings((Meeting(MONDAY, VOLUNTARY),))
    assert _known(bar) == bar.time == "2024-03-04T23:00:00+00:00"


def test_two_bodies_on_one_day_are_one_bar_known_from_the_first_notice():
    told = (Meeting(MONDAY, CONFERENCE, date(2024, 2, 1)), Meeting(MONDAY, PLUS, date(2024, 1, 2)))
    (bar,) = opec.meetings((*told, Meeting(MONDAY, PLUS)))
    assert {k: v for k, v in bar.values.items() if k != KNOWN} == {
        CONFERENCE: 1.0, PLUS: 1.0, VOLUNTARY: 0.0}  # fmt: skip
    assert _known(bar) == "2024-01-02T23:00:00+00:00"


# The decisions


def test_a_decision_is_known_only_when_its_meeting_is_over():
    cut, hold, unsized = opec.decisions((
        Meeting(date(2024, 3, 6), PLUS, date(2024, 1, 2), 1),
        Meeting(date(2024, 3, 5), PLUS, date(2024, 1, 2), 0, 0.0),
        Meeting(MONDAY, PLUS, date(2024, 1, 2), -1, -0.5),
        Meeting(FRIDAY, CONFERENCE, date(2024, 1, 2)),
    ))  # fmt: skip
    assert (cut.values["action"], cut.values["change"]) == (-1.0, -0.5)
    assert cut.time == _known(cut) == "2024-03-04T23:00:00+00:00"
    assert (hold.values["action"], hold.values["change"]) == (0.0, 0.0)
    assert set(unsized.values) == {"action", KNOWN} and unsized.values["action"] == 1.0


# The countdown


def test_the_countdown_starts_after_the_notice_and_skips_the_weekend():
    found = (Meeting(date(2024, 3, 6), PLUS, date(2024, 2, 29)), Meeting(FRIDAY, VOLUNTARY))
    bars = opec.ahead(found, (), date(2024, 3, 7))
    assert _days(bars) == {"2024-03-01": 3, "2024-03-04": 2, "2024-03-05": 1, "2024-03-06": 0,
                           "2024-03-07": fomc.NONE_KNOWN}  # fmt: skip
    assert bars[0].time == "2024-02-29T23:00:00+00:00" and set(bars[0].values) == {"days"}


def test_the_countdown_goes_to_the_nearest_meeting_known_so_far():
    found = (Meeting(date(2024, 3, 8), PLUS, date(2024, 2, 29)),
             Meeting(date(2024, 3, 6), CONFERENCE, MONDAY))  # fmt: skip
    got = _days(opec.ahead(found, (), date(2024, 3, 7)))
    assert got == {"2024-03-01": 5, "2024-03-04": 4, "2024-03-05": 1, "2024-03-06": 0,
                   "2024-03-07": 1}  # fmt: skip


def test_a_moved_meeting_counts_on_its_old_day_until_the_notice_of_the_move():
    found = (Meeting(date(2024, 3, 8), PLUS, MONDAY),)
    withdrawn = ((date(2024, 3, 6), date(2024, 2, 28), MONDAY),)
    got = _days(opec.ahead(found, withdrawn, date(2024, 3, 6)))
    assert got == {"2024-02-29": 4, "2024-03-01": 3, "2024-03-04": 2, "2024-03-05": 3,
                   "2024-03-06": 2}  # fmt: skip


# The table


def test_the_table_is_in_order_and_no_notice_comes_after_its_meeting():
    days = [m.day for m in table.MEETINGS]
    assert days == sorted(days) and len(set((m.day, m.body) for m in table.MEETINGS)) == len(days)
    assert all(m.told < m.day for m in table.MEETINGS if m.told)
    assert all(told < dropped <= day for day, told, dropped in table.WITHDRAWN)
    assert {m.body for m in table.MEETINGS} == set(table.BODIES)


def test_a_day_has_one_decision_and_its_size_has_its_sign():
    acted = [m.day for m in table.MEETINGS if m.action is not None]
    assert len(acted) == len(set(acted))
    for m in table.MEETINGS:
        if m.change is not None:
            assert m.action == (m.change > 0) - (m.change < 0)


# The pull


def test_a_pull_leaves_out_a_meeting_until_its_day_is_over(monkeypatch):
    monkeypatch.setattr(opec, "MEETINGS", (Meeting(MONDAY, PLUS, FRIDAY, 0, 0.0),))
    monkeypatch.setattr(opec, "WITHDRAWN", ())
    over = opec.end(MONDAY)
    _clock(monkeypatch, over - timedelta(seconds=1))
    assert opec.pull("meeting", None) == opec.pull("decision", None) == []
    assert list(_days(opec.pull("ahead", None))) == ["2024-03-04"]
    _clock(monkeypatch, over)
    (met,), (decided,) = opec.pull("meeting", None), opec.pull("decision", None)
    assert met.values[PLUS] == 1.0 and decided.values["action"] == 0.0
    assert list(_days(opec.pull("ahead", None))) == ["2024-03-04", "2024-03-05"]


def test_an_unknown_series_is_refused_with_the_names():
    with pytest.raises(ValueError, match=r"^'opec\.quota' is not one of opec\.meeting, opec\.dec"):
        opec.pull("quota", None)


def test_the_macro_calendar_reads_an_opec_series():
    first = fetchers.macro_calendar("opec.meeting", "daily", None)[0]
    assert first.time == opec.end(table.MEETINGS[0].day).astimezone(UTC).isoformat()


def test_every_series_has_a_ticker():
    symbols = {s["symbol"] for p in Path("registry/tickers").glob("*.yaml")
               for s in yaml.safe_load(p.read_text()).get("sources", [])
               if s["dataset"] == "macro-calendar"}  # fmt: skip
    assert {f"{opec.FAMILY}.{name}" for name in opec.SERIES} <= symbols
