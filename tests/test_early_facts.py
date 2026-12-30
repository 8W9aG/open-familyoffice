"""A company fact whose period ends after its own filing is left out of each read (#4816)."""

import time
from datetime import UTC, datetime

import pytest

from open_familyoffice.data.filings import early_facts
from open_familyoffice.data.markets.fetchers import fred_known
from open_familyoffice.store.records import KNOWN
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 30, tzinfo=UTC)


@pytest.fixture(autouse=True)
def new_york(monkeypatch):
    """Run in New York, where 00:00 UTC is still the day before."""
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def _bar(end, filed, value):
    return Bar(f"{end}T00:00:00+00:00", {"value": value, KNOWN: fred_known(filed)})


# American Airlines' share count: a true one, one filed on its own day, and a wrong year.
AAL = [_bar("2026-04-17", "2026-04-23", 660e6), _bar("2026-07-17", "2026-07-17", 661e6),
       _bar("2027-07-17", "2026-07-23", 662e6)]  # fmt: skip


@pytest.mark.parametrize("symbol", ["6201.shares_outstanding", "6201@..2028-01-01.cash"])
def test_a_read_leaves_out_a_period_that_had_not_ended(tmp_path, symbol):
    store, source = Store(tmp_path), Source("sec-xbrl", symbol)
    store.record(source, AAL, NOW)
    assert store.bars(source) == AAL[:2]
    assert store.as_of(source, NOW) == AAL[:2]
    assert store.raw_records(source)[2]["values"] == AAL[2].values  # the file keeps it


def test_a_period_filed_one_day_early_is_left_out_and_a_later_vintage_stays(tmp_path):
    store, source = Store(tmp_path), Source("sec-xbrl", "4977.shares_outstanding")
    early, later = _bar("2012-02-29", "2012-02-28", 467e6), _bar("2012-02-29", "2012-05-04", 468e6)
    store.record(source, [early, later], NOW)
    assert [line["values"] for line in store.records(source)] == [later.values]


def test_a_line_with_no_known_time_stays(tmp_path):
    store, source = Store(tmp_path), Source("sec-xbrl", "6201.cash")
    bar = Bar("2027-07-17T00:00:00+00:00", {"value": 5.0})
    store.record(source, [bar], NOW)
    assert store.bars(source) == [bar]


def test_another_dataset_keeps_a_value_known_before_its_time(tmp_path):
    store, source = Store(tmp_path), Source("fred", "6201.shares_outstanding")
    store.record(source, AAL, NOW)
    assert store.bars(source) == AAL


@pytest.mark.parametrize("filed", ["2026-07-23", "2024-02-28", "2024-12-31"])
def test_the_filing_date_is_the_one_that_the_fetcher_read(filed):
    assert early_facts._filed(fred_known(filed)) == filed
