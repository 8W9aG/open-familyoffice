"""The series that FRED posts after their vintage's date are known when posted (#2297)."""

# Reads data: units

from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.markets import fetchers
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.storage import late_posts
from open_familyoffice.store import pullcache
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source, load

VIX, SPREAD = Source("fred", "VIXCLS"), Source("fred", "BAMLH0A0HYM2")
VIX3M = Source("fred", "VXVCLS")
ICE = [Source("fred", t) for t in sorted(load().tickers) if t.startswith("BAML")]
NOW = datetime(2026, 12, 9, 0, 7, tzinfo=UTC)


def _bar(day, vintage, value=1.0):
    """A bar as the fetcher makes it, from an observation's date and its vintage's date."""
    return Bar(f"{day}T00:00:00+00:00", {"value": value, KNOWN: fetchers.fred_known(vintage)})


def _known(store, source, horizon=DAILY):
    """The day at whose start each line of a read is known, in the order written."""
    times = [line["values"][KNOWN] for line in store.records(source, horizon)]
    assert all(t % 86400 == 0 for t in times)
    return [datetime.fromtimestamp(t, UTC).date().isoformat() for t in times]


@pytest.mark.parametrize("source", [VIX, VIX3M, *ICE])
@pytest.mark.parametrize(("day", "vintage", "known"), [
    ("2026-12-07", "2026-12-07", "2026-12-09"),  # a Monday, posted on Tuesday.
    ("2026-12-04", "2026-12-04", "2026-12-08"),  # a Friday, posted on Monday.
    ("2026-11-25", "2026-11-25", "2026-11-28"),  # the day before Thanksgiving.
    ("2026-05-25", "2026-05-22", "2026-05-27"),  # a holiday's value, dated on the Friday before.
    ("2021-12-30", "2021-12-30", "2022-01-04"),  # New Year's Day on a Saturday closes the Friday.
    ("2011-03-04", "2011-03-07", "2011-03-08"),  # dated on the day of the post: it stays.
    ("2011-03-04", "2011-03-09", "2011-03-10"),  # later than the rule: it stays.
])  # fmt: skip
def test_a_value_is_known_at_the_end_of_the_next_business_day(
        tmp_path, source, day, vintage, known):  # fmt: skip
    store = Store(tmp_path)
    store.record(source, [_bar(day, vintage)], NOW)
    assert _known(store, source) == [known]
    at = datetime.fromisoformat(known).replace(tzinfo=UTC)
    assert store.as_of(source, at) == store.bars(source)
    assert store.as_of(source, at.replace(day=at.day - 1, hour=23, minute=59)) == []


def test_a_revision_is_known_after_the_business_day_that_follows_its_vintage(tmp_path):
    store = Store(tmp_path)
    store.record(VIX, [_bar("2026-12-01", "2026-12-01", 19.0)], NOW)
    store.record(VIX, [_bar("2026-12-01", "2026-12-07", 18.0)], NOW)
    assert _known(store, VIX) == ["2026-12-03", "2026-12-09"]
    tuesday = datetime(2026, 12, 8, 23, 59, tzinfo=UTC)
    assert [b.values["value"] for b in store.as_of(VIX, tuesday)] == [19.0]
    assert [b.values["value"] for b in store.bars(VIX)] == [18.0]


def test_the_order_of_the_lines_doesn_t_say_which_one_is_the_revision(tmp_path):
    store = Store(tmp_path)
    store.record(VIX, [_bar("2026-12-01", "2026-12-07", 18.0)], NOW)
    store.record(VIX, [_bar("2026-12-01", "2026-12-01", 19.0)], NOW)
    assert _known(store, VIX) == ["2026-12-09", "2026-12-03"]


def test_a_revision_dated_before_its_observation_counts_from_the_observation(tmp_path):
    store = Store(tmp_path)
    store.record(VIX, [_bar("2026-05-25", "2026-05-21"), _bar("2026-05-25", "2026-05-22", 2.0)],
                 NOW)  # fmt: skip
    assert _known(store, VIX) == ["2026-05-27", "2026-05-27"]


@pytest.mark.parametrize("source", [Source("fred", "T10Y2Y"), Source("another", "VIXCLS")])
def test_another_series_keeps_its_times(tmp_path, source):
    store = Store(tmp_path)
    store.record(source, [_bar("2026-12-07", "2026-12-07")], NOW)
    assert _known(store, source) == ["2026-12-08"]
    assert store.records(source) == store.raw_records(source)


def test_a_line_with_no_known_time_counts_from_when_it_was_seen(tmp_path):
    store = Store(tmp_path)
    store.record(VIX, [Bar("2026-12-01T00:00:00+00:00", {"value": 3.0})], NOW)
    store.record(VIX, [_bar("2026-12-01", "2026-12-01")], NOW)
    plain, dated = store.records(VIX)
    assert plain["values"] == {"value": 3.0}
    assert dated["values"][KNOWN] == late_posts.posted(date(2026, 12, 1))


def test_an_hourly_strategy_s_copy_is_corrected_too(tmp_path):
    store = Store(tmp_path)
    store.record(VIX, [_bar("2026-12-07", "2026-12-07")], NOW, HOURLY)
    assert _known(store, VIX, HOURLY) == ["2026-12-09"]


def test_the_file_keeps_the_fetched_times_and_a_second_pull_adds_nothing(tmp_path):
    store, bars = Store(tmp_path), [_bar("2026-12-04", "2026-12-04")]
    assert store.record(VIX, bars, NOW) == (1, 0)
    store.records(VIX)
    assert store.record(VIX, bars, NOW) == (0, 0)
    assert [line["values"] for line in store.raw_records(VIX)] == [bars[0].values]


def test_a_run_s_copy_is_corrected_once(tmp_path):
    store, shared = Store(tmp_path / "run"), Store(tmp_path / pullcache.SHARED)
    bars = [_bar("2026-12-01", "2026-12-01"), _bar("2026-12-01", "2026-12-07", 2.0)]
    for _ in range(2):
        pullcache.pull_through(store, shared, {"fred": lambda *_: bars}, {(VIX, DAILY): DAILY}, NOW)
        assert _known(store, VIX) == _known(shared, VIX) == ["2026-12-03", "2026-12-09"]
        assert len(store.raw_records(VIX)) == 2


def test_the_list_is_the_series_that_fred_posts_late():
    ice = {s.symbol for s in ICE}
    assert len(ice) == 10 and SPREAD.symbol in ice  # each ICE spread of the registry (#1716)
    assert {"VIXCLS", "VXVCLS"} | ice == late_posts.LATE
    assert late_posts.posted(date(2026, 12, 7)) == datetime(2026, 12, 9, tzinfo=UTC).timestamp()
