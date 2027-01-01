"""The false bars of Yahoo's currency pairs are left out of each read of the store (#2292)."""

# Reads data: units

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.rules.bartime import month_days
from open_familyoffice.storage import false_bars
from open_familyoffice.store import migrations
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

EURUSD = Source("yahoo-finance", "EURUSD=X")
NOW = datetime(2026, 12, 9, tzinfo=UTC)
LISTED = [(symbol, bar) for symbol, bars in false_bars.FALSE_BARS.items() for bar in bars]


def _old(day, close=1.0):
    """A bar as the tick stored it before #933: at London's midnight, with High and Low."""
    midnight = datetime(day.year, day.month, day.day, tzinfo=false_bars.yahoo_fx.LONDON)
    return Bar(midnight.astimezone(UTC).isoformat(), {"Close": close, "High": close, "Low": close})


def _new(day, close=1.0):
    """The same bar as the fetcher restamps it since #2314: on its own day, with High and Low."""
    return false_bars.yahoo_fx.restamp([_old(day, close)])[0]


def _933(day, close=1.0):
    """The same bar as #933's restamp gave it: a day early, with no High or Low."""
    before = datetime(day.year, day.month, day.day, tzinfo=UTC) - timedelta(days=1)
    return Bar(before.isoformat(), {"Close": close})


@pytest.mark.parametrize("stamp", [_old, _new, _933])
@pytest.mark.parametrize(("symbol", "bar"), LISTED)
def test_a_read_leaves_out_only_the_false_bar(tmp_path, symbol, bar, stamp):
    store, source = Store(tmp_path), Source("yahoo-finance", symbol)
    before = 3 if bar.day.weekday() == 0 else 1  # a pair has no bar on a weekend (#4821)
    after = 3 if bar.day.weekday() == 4 else 1
    near = [stamp(bar.day + timedelta(days=k)) for k in (-before, 0, after)]
    store.record(source, near, NOW)
    assert store.bars(source) == [near[0], near[2]]
    assert [line["time"] for line in store.records(source)] == [near[0].time, near[2].time]
    assert store.as_of(source, NOW) == [near[0], near[2]]


def test_the_list_is_21_dated_bars_each_with_its_evidence():
    assert [len(bars) for bars in false_bars.FALSE_BARS.values()] == [8, 7, 1, 1, 1, 1, 2, 1, 1]
    first, last = false_bars.FALSE_BARS["EURUSD=X"][0], false_bars.FALSE_BARS["EURUSD=X"][-1]
    assert first == false_bars.FalseBar(
        date(2008, 1, 8), 1.4717, "the bar of 2008-08-01, when FRED had 1.5567")  # fmt: skip
    assert last == false_bars._swapped(12, 1.2942, 1.4905)
    assert last == false_bars.FalseBar(
        date(2008, 12, 8), 1.2942, "the bar of 2008-08-12, when FRED had 1.4905")  # fmt: skip
    real = date(2008, 9, 8)  # false in EURUSD, and real in USDJPY
    assert real in {b.day for b in false_bars.FALSE_BARS["EURUSD=X"]}
    assert real not in {b.day for b in false_bars.FALSE_BARS["USDJPY=X"]}
    # CADUSD's holiday close is above FRED's rate, and is the mirror of USDCAD's (#2859).
    cad, usd = false_bars.FALSE_BARS["CADUSD=X"][0], false_bars.FALSE_BARS["USDCAD=X"][0]
    assert cad.day == usd.day == date(2021, 1, 1)
    assert cad.rate == pytest.approx(1 / usd.rate, abs=1e-4)


@pytest.mark.parametrize(("source", "horizon"), [
    (Source("yahoo-finance", "AUDUSD=X"), "daily"),  # its own falls of 2008 are real
    (Source("another", "EURUSD=X"), "daily"),
    (EURUSD, "hourly"),
])  # fmt: skip
def test_another_series_keeps_its_bar_of_the_same_day(tmp_path, source, horizon):
    store, bar = Store(tmp_path), _old(date(2008, 12, 8))
    store.record(source, [bar], NOW, horizon)
    assert store.bars(source, horizon) == [bar]
    assert len(store.records(source, horizon)) == 1


def test_the_file_keeps_the_false_bar_through_each_write(tmp_path):
    store, bars = Store(tmp_path), [_old(date(2008, 12, 8)), _old(date(2008, 12, 9))]
    assert store.record(EURUSD, bars, NOW) == (2, 0)
    assert store.record(EURUSD, bars, NOW) == (0, 0)  # known already, so not written again
    assert len(store.raw_records(EURUSD)) == 2
    assert store.mirror(EURUSD, store.raw_records(EURUSD)) is False
    migrations.restamp_fx(store, units.load(), apply=True)
    # Before the cutover, each bar stays on its own day (#2314).
    assert [line["time"][:10] for line in store.raw_records(EURUSD)] == ["2008-12-08", "2008-12-09"]
    assert [bar.time[:10] for bar in store.bars(EURUSD)] == ["2008-12-09"]


def test_mirror_drops_a_false_bar_that_the_caller_drops(tmp_path):
    store = Store(tmp_path)
    store.record(EURUSD, [_old(date(2008, 12, 8)), _old(date(2008, 12, 9))], NOW)
    kept = [line for line in store.raw_records(EURUSD) if line["time"] > "2008-12-08T12"]
    assert store.mirror(EURUSD, kept) is True
    assert len(store.raw_records(EURUSD)) == 1


MGC = Source("yahoo-finance", "MGC=F")


def _us(day, close):
    """A US daily bar as Yahoo stamps it: New York's midnight, in UTC."""
    return Bar(f"{day.isoformat()}T04:00:00+00:00", {"Close": close})


def test_a_read_leaves_out_the_bars_before_the_first_true_day(tmp_path):
    store, first = Store(tmp_path), false_bars.FIRST_DAYS["MGC=F"]
    assert first == date(2012, 4, 27)
    bars = [_us(date(2012, 4, 25), 164.1), _us(first, 1664.8), _us(date(2012, 4, 30), 1664.2),
            _us(date(2012, 5, 1), 1662.4)]  # fmt: skip
    store.record(MGC, bars, NOW)
    kept = bars[1:3]  # the newest bar isn't settled (#3741)
    assert store.bars(MGC) == kept
    assert [line["time"] for line in store.records(MGC)] == [b.time for b in kept]
    assert store.as_of(MGC, NOW) == kept
    assert len(store.raw_records(MGC)) == 4  # the file keeps them as Yahoo sent them


@pytest.mark.parametrize(("source", "horizon"), [
    (Source("yahoo-finance", "GC=F"), "daily"),
    (Source("another", "MGC=F"), "daily"),
    (MGC, "hourly"),
])  # fmt: skip
def test_another_series_keeps_its_bars_before_the_day(tmp_path, source, horizon):
    store, bar = Store(tmp_path), _us(date(2012, 4, 25), 164.1)
    later = _us(date(2012, 4, 26), 164.2)  # it settles a future's daily bar (#3741)
    store.record(source, [bar, later], NOW, horizon)
    assert store.bars(source, horizon)[0] == bar


# The days of #3275: Friday, Saturday, Sunday and Monday. Yahoo gave CL=F a Sunday bar.
FRIDAY, SATURDAY, SUNDAY, MONDAY = (date(2026, 12, 11) + timedelta(days=i) for i in range(4))


@pytest.mark.parametrize("symbol", ["CL=F", "MGC=F"])  # MGC=F also has a first true day
def test_a_read_leaves_out_a_futures_weekend_bars(tmp_path, symbol):
    store, source = Store(tmp_path), Source("yahoo-finance", symbol)
    bars = [_us(FRIDAY, 77.2), _us(SATURDAY, 77.3), _us(SUNDAY, 77.41), _us(MONDAY, 77.52),
            _us(MONDAY + timedelta(days=1), 77.6)]  # fmt: skip
    store.record(source, bars, NOW)
    assert store.bars(source) == [bars[0], bars[3]]  # the newest isn't settled (#3741)
    assert len(store.raw_records(source)) == 5  # the file keeps them as Yahoo sent them


@pytest.mark.parametrize(("source", "horizon"), [
    (Source("yahoo-finance", "CL=F"), "hourly"),  # Monday's session opens on Sunday evening
    (EURUSD, "hourly"),  # its week opens on Sunday evening
    (Source("yahoo-finance", "BTC-USD"), "daily"),  # it trades every day
    (Source("another", "CL=F"), "daily"),
])  # fmt: skip
def test_another_series_keeps_its_weekend_bars(tmp_path, source, horizon):
    store, bars = Store(tmp_path), [_us(SATURDAY, 1.0), _us(SUNDAY, 1.1)]
    store.record(source, bars, NOW, horizon)
    assert store.bars(source, horizon) == bars


@pytest.mark.parametrize("stamp", [_old, _new, _933])
@pytest.mark.parametrize("friday", [FRIDAY, date(2026, 7, 10), date(2008, 11, 14)])
def test_a_read_leaves_out_a_pair_s_bar_that_yahoo_dates_on_a_weekend(tmp_path, friday, stamp):
    # #4821: a pull at the weekend gets the weekend's quote as a bar of its own. In winter, in
    # summer (London's midnight is 23:00 UTC), and before the cut-over of 2010.
    store = Store(tmp_path)
    thursday, *weekend, monday = (stamp(friday + timedelta(days=k)) for k in (0, 1, 2, 3))
    store.record(EURUSD, [thursday, *weekend, monday], NOW)
    assert store.bars(EURUSD) == [thursday, monday]
    assert store.as_of(EURUSD, NOW) == [thursday, monday]
    assert len(store.raw_records(EURUSD)) == 4  # the file keeps them as Yahoo sent them


def test_a_weekend_s_pulls_give_the_bars_of_yahoo_s_history(tmp_path):
    # GBPUSD on the Volume: the ticks of Sunday 13 and Monday 14 December 2026.
    store, source = Store(tmp_path), Source("yahoo-finance", "GBPUSD=X")
    thursday, stray, sunday = (_new(FRIDAY + timedelta(days=k), c)
                               for k, c in ((0, 1.29), (1, 1.2918), (3, 1.2917)))  # fmt: skip
    assert [b.time[:10] for b in (thursday, stray, sunday)] == ["2026-12-10", "2026-12-11",
                                                                "2026-12-13"]  # fmt: skip
    store.record(source, [thursday, stray], datetime(2026, 12, 13, 0, 7, tzinfo=UTC))
    assert store.bars(source) == [thursday]  # until Monday, Thursday's bar is the newest
    store.record(source, [thursday, sunday], datetime(2026, 12, 14, 0, 7, tzinfo=UTC))
    assert store.bars(source) == [thursday, sunday]
    # So one bar holds Friday's session, and a rule of the month's days acts on it once.
    days = [month_days(b.time, weekdays=True, end=False, pair=True) for b in store.bars(source)]
    assert days == [8.0, 9.0]
