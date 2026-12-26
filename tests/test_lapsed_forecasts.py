"""The surprises against a lapsed forecast are left out of each read of the store (#4342)."""

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.data.macro.release_forecasts import CALENDAR
from open_familyoffice.storage import lapsed_forecasts as lapsed
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 25, tzinfo=UTC)
LISTED = [(symbol, day) for symbol, days in lapsed.LAPSED.items() for day in sorted(days)]


def _bar(day: date, settled: str) -> Bar:
    """A surprise whose forecast is of 08:00 in New York on ``day``."""
    cutoff = datetime(day.year, day.month, day.day, 8, tzinfo=lapsed.ET)
    return Bar(settled, {"surprise": 1.0, lapsed.FORECAST_TIME: cutoff.timestamp()})


@pytest.mark.parametrize(("symbol", "day"), LISTED)
def test_a_read_leaves_out_only_the_lapsed_surprise(tmp_path, symbol, day):
    store, source = Store(tmp_path), Source(lapsed.DATASET, symbol)
    # Each settles in January 2026, so only the day of the forecast can tell them apart.
    near = [_bar(day + timedelta(days=k), f"2026-01-0{k + 2}T14:00:00+00:00") for k in (-1, 0, 1)]
    store.record(source, near, NOW)
    assert store.bars(source) == [near[0], near[2]]
    assert [line["time"] for line in store.records(source)] == [near[0].time, near[2].time]
    assert store.as_of(source, NOW) == [near[0], near[2]]
    assert len(store.raw_records(source)) == 3  # the file keeps it
    assert store.record(source, near, NOW) == (0, 0)  # and doesn't write it again


@pytest.mark.parametrize("source", [
    Source(lapsed.DATASET, "payrolls.forecast"),  # it was known at its cutoff, so it stays
    Source(lapsed.DATASET, "fed.surprise"),
    Source("another", "payrolls.surprise"),
])  # fmt: skip
def test_another_series_keeps_its_bar_of_the_same_day(tmp_path, source):
    store, bar = Store(tmp_path), _bar(date(2025, 10, 3), "2025-11-20T14:48:11+00:00")
    store.record(source, [bar], NOW)
    assert store.bars(source) == [bar]


def test_the_list_is_the_four_lapsed_surprises_of_the_shutdown_of_2025():
    assert [
        ("cpi.surprise", date(2025, 10, 15)),
        ("cpi.surprise", date(2025, 11, 13)),
        ("payrolls.surprise", date(2025, 10, 3)),
        ("gdp.surprise", date(2025, 10, 30)),
    ] == LISTED
    assert {symbol.partition(".")[0] for symbol, _ in LISTED} <= CALENDAR.keys()


def test_the_day_of_a_forecast_is_new_york_s():
    assert lapsed.forecast_day(datetime(2025, 10, 4, 3, 59, tzinfo=UTC)) == date(2025, 10, 3)
    assert lapsed.forecast_day(datetime(2025, 10, 4, 4, 0, tzinfo=UTC)) == date(2025, 10, 4)
