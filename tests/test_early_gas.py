"""The lines of EIA's gas report that count too early are left out of each read (#4478)."""

from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.macro import eia
from open_familyoffice.data.macro.energy import early_gas, revisions
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 27, tzinfo=UTC)
STORAGE = Source("macro-calendar", "ngs.storage")
RELEASE = Source("macro-calendar", "ngs.release")
THREE = datetime(2015, 11, 13, 15, 30, tzinfo=UTC)  # the last report of three regions
FIVE = datetime(2015, 11, 16, 20, tzinfo=UTC)  # the same report, with five
EARLIER = "2015-11-05T15:30:00+00:00"


def _bar(time: str, known: datetime, stocks: float = 1.0) -> Bar:
    return Bar(time, {"stocks": stocks, KNOWN: known.timestamp()})


@pytest.mark.parametrize("horizon", ["daily", "hourly"])
@pytest.mark.parametrize("source", [STORAGE, RELEASE])
def test_a_read_leaves_out_the_report_stored_a_day_early(tmp_path, source, horizon):
    store = Store(tmp_path)
    days = [_bar(f"2010-02-{d}T15:30:00+00:00", datetime(2010, 2, d, 15, 30, tzinfo=UTC))
            for d in (11, 12, 18)]  # fmt: skip
    store.record(source, days, NOW, horizon)
    assert store.bars(source, horizon) == days[1:]
    assert len(store.raw_records(source, horizon)) == 3  # the file keeps it
    assert store.record(source, days, NOW, horizon) == (0, 0)  # and doesn't write it again


def test_a_restated_week_counts_from_the_report_of_five_regions(tmp_path):
    store = Store(tmp_path)
    first = _bar(EARLIER, datetime(2015, 11, 5, 15, 30, tzinfo=UTC), 3929.0)
    early, right = _bar(EARLIER, THREE, 3931.0), _bar(EARLIER, FIVE, 3931.0)
    own = _bar(THREE.isoformat(), THREE, 3978.0)
    store.record(STORAGE, [first, early, right, own], NOW)
    assert store.as_of(STORAGE, datetime(2015, 11, 16, 19, 59, tzinfo=UTC)) == [first, own]
    assert store.as_of(STORAGE, FIVE) == [right, own]


@pytest.mark.parametrize("source", [
    Source("macro-calendar", "wpsr.crude"), Source("another", "ngs.storage"),
])  # fmt: skip
def test_another_series_gives_its_own_lines(source):
    lines = [{"time": early_gas.SNOW, "values": {KNOWN: THREE.timestamp()}, "seen_at": "x"}]
    assert early_gas.without(source, lines) is lines


def test_a_line_with_no_known_time_stays():
    lines = [{"time": EARLIER, "values": {"stocks": 1.0}, "seen_at": "x"}]
    assert early_gas.without(STORAGE, lines) == lines


def test_the_early_times_are_the_fetcher_s():
    weeks = [date(2010, 2, 5), revisions.LAST_THREE]
    usual, moved = (dict(eia.ngs_releases(weeks, a)) for a in ({}, eia.PAST_ALTERNATES))
    assert usual[weeks[0]].isoformat() == early_gas.SNOW
    assert moved[weeks[1]] == early_gas.LAST_THREE == THREE
    assert revisions.REGIONS_OUT == FIVE
    assert {f"{eia.NGS}.{eia.RELEASE}", f"{eia.NGS}.storage"} == early_gas.SYMBOLS
