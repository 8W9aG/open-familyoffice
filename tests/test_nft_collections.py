"""The NFT collections' fetcher (#1711)."""

from datetime import UTC, date, datetime, timedelta

import pyarrow.parquet as pq
import pytest

from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.nft import collections as nft
from open_familyoffice.nft.chain import DayMissing, Sale
from tests.nft_chain import ANN, APES, BOB, CAT, CATS, stamp

NOW = datetime(2022, 7, 5, 4, tzinfo=UTC)


def _sale(day, collection=APES, token=1.0, seller=ANN, buyer=BOB, eth=1.0):
    when = stamp(datetime(day.year, day.month, day.day, 12))
    return Sale(when, "opensea", collection, token, seller, buyer, eth)


def _day(n):
    return date(2022, 7, 1) + timedelta(n)


def _no_read(day):
    raise AssertionError(f"read {day}")


@pytest.fixture
def kept(tmp_path):
    nft.keep(tmp_path, _day(0), [_sale(_day(0), CATS)])
    nft.keep(tmp_path, _day(1), [_sale(_day(1)), _sale(_day(1), CATS)])
    return tmp_path


def test_a_kept_day_reads_back_one_collection(kept):
    assert (kept / "nft" / "sales" / "2022" / "2022-07-02.parquet").is_file()
    assert nft.sales(kept, APES, _day(0), _day(1)) == [_sale(_day(1))]
    assert nft.newest(kept) == _day(1)


def test_a_kept_day_is_small(kept):
    file = pq.ParquetFile(nft.path(kept, _day(1)))
    assert file.metadata.row_group(0).column(0).compression == "ZSTD"


def test_the_days_say_how_far_they_are(kept, monkeypatch):
    said = []

    class Bar:
        def __init__(self, label, total):
            said.append((label, total))

        def step(self):
            said.append("step")

    monkeypatch.setattr(nft, "Progress", Bar)
    assert nft.catch_up(kept, _day(3), lambda day: []) is None
    assert said == [("ethereum-nft-sales days", 2), "step", "step"]


def test_with_no_day_kept_the_history_comes_first(tmp_path):
    with pytest.raises(ValueError, match="pull the history with scripts/nft_collections.py"):
        nft.fetch(APES, "daily", None, tmp_path, _no_read, NOW)


def test_a_pull_adds_the_new_days_once_for_every_collection(kept, monkeypatch):
    monkeypatch.setattr(nft, "FIRST", _day(0))
    asked = []

    def read(day):
        asked.append(day)
        return [_sale(day, eth=2.0), _sale(day, CATS, seller=BOB, buyer=CAT)]

    bars = nft.fetch(APES, "daily", None, kept, read, NOW)
    assert asked == [_day(2), _day(3)]  # to yesterday
    assert [b.time[:10] for b in bars] == ["2022-07-02", "2022-07-03", "2022-07-04"]  # first sale
    assert [b.values["volume_eth"] for b in bars] == [1.0, 2.0, 0.0]  # the third is a pair's third
    assert bars[2].values["wash_sales"] == 1.0
    assert len(nft.fetch(CATS, "daily", None, kept, _no_read, NOW)) == 4
    assert nft.fetch("0x" + "e" * 40, "daily", None, kept, _no_read, NOW) == []


def test_a_later_pull_gives_only_the_days_since(kept, monkeypatch):
    monkeypatch.setattr(nft, "FIRST", _day(0))
    last = "2022-07-02T00:00:00+00:00"
    bars = nft.fetch(APES, "daily", last, kept, lambda day: [_sale(day)], NOW)
    assert [b.time[:10] for b in bars] == ["2022-07-03", "2022-07-04"]
    assert [b.values["wash_sales"] for b in bars] == [0.0, 1.0]  # it reads the days before too
    assert nft.fetch(APES, "daily", bars[-1].time, kept, _no_read, NOW) == []


def test_the_days_before_reach_thirty_days_back(tmp_path):
    first = date(2022, 1, 1)
    for n in range(35):
        back = n == 34  # the token comes back on the last day, sold on the fourth
        rows = [_sale(first + timedelta(n), seller=BOB, buyer=ANN)] if back else []
        nft.keep(tmp_path, first + timedelta(n), [_sale(first + timedelta(4))] if n == 4 else rows)
    now = datetime(2022, 2, 5, tzinfo=UTC)
    [bar] = nft.fetch(APES, "daily", "2022-02-03T00:00:00+00:00", tmp_path, _no_read, now)
    assert bar.time[:10] == "2022-02-04" and bar.values["wash_sales"] == 1.0


def test_a_day_that_is_not_out_leaves_the_series_due(kept, monkeypatch):
    monkeypatch.setattr(nft, "FIRST", _day(0))

    def read(day):
        if day == _day(3):
            raise DayMissing("no logs for 2022-07-04")
        return [_sale(day)]

    with pytest.raises(FetchSkipped, match="^partial: no logs for 2022-07-04$") as short:
        nft.fetch(APES, "daily", None, kept, read, NOW)
    assert [b.time[:10] for b in short.value.bars] == ["2022-07-02", "2022-07-03"]
    with pytest.raises(FetchSkipped, match="^no logs for 2022-07-04$") as short:
        nft.fetch(APES, "daily", "2022-07-03T00:00:00+00:00", kept, read, NOW)
    assert short.value.bars == []


@pytest.mark.parametrize("symbol", ["", "BAYC", "0x" + "A" * 40, "0x" + "a" * 41, "../x"])
def test_a_symbol_is_an_address(symbol, tmp_path):
    with pytest.raises(ValueError, match="is not a contract's address"):
        nft.fetch(symbol, "daily", None, tmp_path, _no_read, NOW)


def test_a_pull_needs_the_store():
    with pytest.raises(ValueError, match="needs the store's root"):
        nft.fetch(APES, "daily", None)


def test_the_tick_gives_the_store_and_waits_for_the_days_end():
    assert nft.DATASET in fetchers.ROOTED
    assert fetchers.BACKFILL[nft.DATASET] == timedelta(days=1)


def test_the_clock_is_in_utc(kept, monkeypatch):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            assert tz is UTC
            return NOW

    monkeypatch.setattr(nft, "datetime", Clock)
    monkeypatch.setattr(nft, "FIRST", _day(0))
    asked = []
    nft.fetch(APES, "daily", None, kept, lambda day: asked.append(day) or [])
    assert asked == [_day(2), _day(3)]


def test_the_clock_is_the_default(kept, monkeypatch):
    monkeypatch.setattr(nft, "FIRST", _day(0))
    today = datetime.now(UTC).date()
    nft.keep(kept, today - timedelta(1), [])
    nft.keep(kept, today, [])
    last = f"{today - timedelta(1)}T00:00:00+00:00"
    for n in range(2, 32):
        nft.keep(kept, today - timedelta(n), [])
    [bar] = nft.fetch(APES, "daily", last, kept, _no_read)
    assert bar.time[:10] == str(today)
