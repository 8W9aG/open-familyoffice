"""Earnings announcement dates from 8-K Item 2.02, and the close that can first react (#567)."""

import time
from datetime import UTC, datetime

from open_familyoffice import earnings
from open_familyoffice.fetchers import EARNINGS_CLOSE, edgar_events


def _close(day: str) -> float:
    return datetime.fromisoformat(f"{day}T16:00:00").replace(tzinfo=earnings.NEW_YORK).timestamp()


def test_a_release_before_the_close_moves_that_day_s_close():
    before = datetime(2026, 1, 29, 20, 59, 59, tzinfo=UTC)  # 15:59:59 in New York (EST)
    assert earnings.first_close(before) == _close("2026-01-29")
    summer = datetime(2026, 7, 30, 19, 30, tzinfo=UTC)  # 15:30 in New York (EDT)
    assert earnings.first_close(summer) == _close("2026-07-30")


def test_a_release_at_or_after_the_close_moves_the_next_weekday_s():
    at = datetime(2026, 1, 29, 21, 0, tzinfo=UTC)  # 16:00 in New York: the close has passed
    assert earnings.first_close(at) == _close("2026-01-30")
    friday = datetime(2026, 7, 31, 20, 30, tzinfo=UTC)  # Friday, 16:30 in New York
    assert earnings.first_close(friday) == _close("2026-08-03")  # Monday
    sunday = datetime(2026, 8, 2, 12, 0, tzinfo=UTC)
    assert earnings.first_close(sunday) == _close("2026-08-03")
    saturday = datetime(2026, 8, 1, 3, 0, tzinfo=UTC)  # Friday 23:00 in New York
    assert earnings.first_close(saturday) == _close("2026-08-03")


# A submissions document with three earnings 8-Ks and an amended one.
RECENT = {
    "form": ["8-K", "8-K", "8-K/A", "8-K", "10-Q"],
    "items": ["2.02,9.01", "2.02,9.01", "2.02", "2.01,2.02", "2.02"],
    "acceptanceDateTime": ["2026-11-02T21:30:23.000Z", "2026-10-28T13:00:00.000Z",
                           "2026-11-03T12:00:00.000Z", "2026-07-31T20:30:00.000Z",
                           "2026-11-04T12:00:00.000Z"],
}  # fmt: skip


def test_edgar_events_date_each_earnings_8_k_with_the_close_that_can_react():
    bars = edgar_events({"filings": {"recent": RECENT}}, None)
    assert [(b.time, b.values) for b in bars] == [
        (
            "2026-07-31T20:30:00+00:00",
            {"8-K 2.01": 1.0, "8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2026-08-03")},
        ),
        ("2026-10-28T13:00:00+00:00", {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2026-10-28")}),
        ("2026-11-02T21:30:23+00:00", {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2026-11-03")}),
    ]  # fmt: skip  (the 8-K/A and the 10-Q add no event)


def test_the_close_is_new_york_s_whatever_the_machine_s_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time.tzset()
    try:
        before = datetime(2026, 1, 29, 20, 0, tzinfo=UTC)  # 15:00 in New York, 05:00 in Tokyo
        assert earnings.first_close(before) == _close("2026-01-29")
    finally:
        monkeypatch.undo()
        time.tzset()
