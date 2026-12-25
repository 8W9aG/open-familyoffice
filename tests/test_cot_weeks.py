"""A read of the Commitments of Traders keeps one report a week (#3979)."""

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.data.macro import cot
from open_familyoffice.data.macro.cot_calendar import in_et, past_days
from open_familyoffice.storage import cot_weeks
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 24, tzinfo=UTC)
POSITIONS = Source(cot.DATASET, "tff.6E")
REPORTS = ("2026-12-01", "2026-12-08", "2026-12-14", "2026-12-16", "2026-12-21")
BOTH = [date(2026, 12, 4), date(2026, 12, 11), date(2026, 12, 16), date(2026, 12, 18),
        date(2026, 12, 23)]  # fmt: skip


def _time(day):
    return in_et(day).astimezone(UTC).isoformat()


def _pulled():
    rows = [{cot.DATE: f"{day}T00:00:00.000", "open_interest_all": str(n)}
            for n, day in enumerate(REPORTS)]  # fmt: skip
    return cot.bars(rows, cot.REPORTS[cot.TFF], past_days(), NOW)


def test_a_read_keeps_the_friday_report_and_the_file_keeps_both(tmp_path):
    store = Store(tmp_path)
    assert store.record(POSITIONS, _pulled(), NOW) == (5, 0)
    assert [line["time"] for line in store.raw_records(POSITIONS)] == [_time(d) for d in BOTH]
    weekly = [_time(d) for d in (date(2026, 12, 4), date(2026, 12, 11), date(2026, 12, 18))]
    assert [line["time"] for line in store.records(POSITIONS)] == weekly
    assert [b.values["open_interest"] for b in store.bars(POSITIONS)] == [0, 1, 3]
    assert [b.time for b in store.as_of(POSITIONS, NOW)] == weekly
    # A second pull of the same reports adds nothing, although a read doesn't show two of them.
    assert store.record(POSITIONS, _pulled(), NOW + timedelta(days=1)) == (0, 0)


@pytest.mark.parametrize("source", [Source(cot.DATASET, cot.RELEASE), Source("fred", "DGS10")])
def test_the_release_days_and_other_datasets_keep_every_line(tmp_path, source):
    store = Store(tmp_path)
    store.record(source, [Bar(_time(day), {"released": 1.0}) for day in BOTH], NOW)
    assert [b.time for b in store.bars(source)] == [_time(day) for day in BOTH]
    lines = store.raw_records(source)
    assert cot_weeks.weekly(source, lines) is lines


def test_a_window_of_reports_spans_weeks_across_the_change(tmp_path):
    fridays = [date(2026, 9, 4) + timedelta(days=7 * n) for n in range(30)]
    wednesdays = [d - timedelta(days=2) for d in fridays if d >= date(2026, 12, 18)]
    store = Store(tmp_path)
    store.record(POSITIONS, [Bar(_time(d), {"v": 1.0}) for d in fridays + wednesdays], NOW)
    assert len(store.raw_records(POSITIONS)) == 30 + len(wednesdays)
    times = [datetime.fromisoformat(b.time).date() for b in store.bars(POSITIONS)]
    assert times == fridays
