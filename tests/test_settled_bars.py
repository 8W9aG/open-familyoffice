"""A continuous future's daily bar counts once a later weekday bar exists (#3741).

The values have the shape of the Volume's. The first Close is the next session's price. The pull
a day later gives the bar's own.
"""

# Reads data: units

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import tick, tick_reads, units
from open_familyoffice.storage.settled_bars import pending, settled
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

ES = Source("yahoo-finance", "ES=F")
SPY = Source("yahoo-finance", "SPY")
THU, FRI, SAT, SUN, MON, TUE = (datetime(2026, 12, 17, 5, tzinfo=UTC) + timedelta(days=i)
                                for i in range(6))  # fmt: skip


def _pull(day):
    """The tick's daily pull on the morning after ``day``."""
    return day + timedelta(hours=19, minutes=7)


def _bar(day, close):
    return Bar(day.isoformat(), {"Close": close})


def _lines(store, source=ES):
    return [(x["time"][:10], x["values"]["Close"], x["seen_at"]) for x in store.records(source)]


def test_a_bar_counts_from_the_first_pull_that_had_a_later_weekday_bar(tmp_path):
    store = Store(tmp_path)
    store.record(ES, [_bar(THU, 7238.5)], _pull(THU))
    assert _lines(store) == []
    store.record(ES, [_bar(THU, 7196.25), _bar(FRI, 7373.0)], _pull(FRI))
    assert _lines(store) == [("2026-12-17", 7196.25, _pull(FRI).isoformat())]
    assert store.bars(ES) == [_bar(THU, 7196.25)]
    assert len(store.raw_records(ES)) == 3  # the file keeps them as Yahoo sent them


def test_a_sunday_bar_settles_nothing(tmp_path):
    store = Store(tmp_path)
    store.record(ES, [_bar(FRI, 7373.0)], _pull(FRI))
    store.record(ES, [_bar(FRI, 7215.0), _bar(SUN, 7220.0)], _pull(SUN))
    assert _lines(store) == []
    store.record(ES, [_bar(FRI, 7215.0), _bar(MON, 7230.0)], _pull(MON))
    # The pull that settled it wrote no line, because the value was the same. The value known
    # then is the bar's first.
    assert _lines(store) == [("2026-12-18", 7215.0, _pull(SUN).isoformat())]


def test_a_revision_after_the_bar_settled_is_kept(tmp_path):
    store = Store(tmp_path)
    store.record(ES, [_bar(THU, 1.0), _bar(FRI, 2.0)], _pull(FRI))
    store.record(ES, [_bar(THU, 1.5)], _pull(MON))
    assert [close for _, close, _ in _lines(store)] == [1.0, 1.5]


def test_a_bar_settles_at_the_earliest_pull_of_any_later_bar(tmp_path):
    # Friday's bar came late, after Monday's. Monday's pull had settled Thursday's already.
    store = Store(tmp_path)
    store.record(ES, [_bar(THU, 1.0)], _pull(THU))
    store.record(ES, [_bar(THU, 1.1), _bar(MON, 4.0)], _pull(MON))
    store.record(ES, [_bar(THU, 1.2), _bar(FRI, 2.0), _bar(TUE, 5.0)], _pull(TUE))
    assert [(d, c) for d, c, _ in _lines(store)] == [
        ("2026-12-17", 1.1), ("2026-12-21", 4.0), ("2026-12-17", 1.2), ("2026-12-18", 2.0)
    ]  # fmt: skip


@pytest.mark.parametrize(("source", "horizon"), [
    (SPY, "daily"), (Source("another", "ES=F"), "daily"), (ES, "hourly"),
])  # fmt: skip
def test_another_series_keeps_its_newest_bar(tmp_path, source, horizon):
    store = Store(tmp_path)
    store.record(source, [_bar(THU, 1.0)], _pull(THU), horizon)
    store.record(source, [_bar(THU, 1.1), _bar(FRI, 2.0)], _pull(FRI), horizon)
    assert [x["values"]["Close"] for x in store.records(source, horizon)] == [1.0, 1.1, 2.0]


def test_pending_is_the_newest_bar_of_a_future():
    lines = [{"time": d.isoformat(), "values": {}, "seen_at": _pull(FRI).isoformat()}
             for d in (FRI, THU)]  # fmt: skip
    assert pending(ES, lines) == date(2026, 12, 18)
    assert pending(ES, []) is None
    assert settled(ES, []) == []
    assert pending(SPY, lines) is None


def _world(tmp_path, *tickers):
    """The live futures strategy on ``tickers``, daily, with a store of the two first pulls."""
    registry = units.load()
    s = replace(registry.strategies["futures-risk-parity-commodities-vol-target"],
                tickers=tickers, horizon="daily", rule=None, parameters={})  # fmt: skip
    store = Store(tmp_path)
    for source, first, final in ((ES, 7238.5, 7196.25), (SPY, 700.0, 700.0)):
        store.record(source, [_bar(THU, first)], _pull(THU))
        store.record(source, [_bar(THU, final), _bar(FRI, first + 1)], _pull(FRI))
    return registry, s, store


@pytest.mark.parametrize(("tickers", "prices"), [
    (("ES",), {"ES": 7196.25}),
    (("ES", "SPY"), {"ES": 7196.25, "SPY": 700.0}),  # SPY waits for ES's bar
    (("SPY", "ES"), {"ES": 7196.25, "SPY": 700.0}),
    (("SPY",), {"SPY": 701.0}),
])  # fmt: skip
def test_the_tick_fills_a_future_at_its_settled_close(tmp_path, tickers, prices):
    registry, s, store = _world(tmp_path, *tickers)
    day = FRI if tickers == ("SPY",) else THU
    equal = dict.fromkeys(tickers, 0.1)
    assert tick.act_strategy(registry, store, s, _pull(FRI), lambda _id: lambda _d, _n: equal) == (
        "acted"
    )
    assert store.ledger("strategies", s.id) == [
        {"at": day.isoformat(), "targets": equal, "prices": prices}
    ]
    assert tick.act_strategy(registry, store, s, _pull(SAT), lambda _id: lambda _d, _n: equal) == (
        "no new bar"
    )


def test_the_rule_reads_the_settled_close_of_the_bar_before(tmp_path):
    registry, s, store = _world(tmp_path, "ES")
    store.record(ES, [_bar(FRI, 7215.0), _bar(MON, 7300.0)], _pull(MON))
    assert tick_reads.decision_time(registry, store, s, _pull(MON)) == FRI
    # At Friday's bar the tick had seen Thursday's Close change. The rule reads the last one.
    read = tick_reads.data_at(registry, store, s, FRI).ticker("ES")
    assert [b.values["Close"] for b in read] == [7196.25]


def test_hourly_bars_of_a_future_do_not_wait(tmp_path):
    registry, store = units.load(), Store(tmp_path)
    s = replace(registry.strategies["futures-risk-parity-commodities-vol-target"],
                tickers=("ES",), horizon="hourly")  # fmt: skip
    source = registry.tickers["ES"].price("hourly")
    store.record(source, [_bar(THU, 1.0)], _pull(THU), "hourly")
    store.record(source, [_bar(THU, 1.0)], _pull(THU))  # a daily bar, which is pending
    assert tick_reads.newest_bar(registry, store, s, _pull(THU)) == THU


def test_a_daily_strategy_does_not_act_on_hourly_bars(tmp_path):
    registry, store = units.load(), Store(tmp_path)
    s = replace(registry.strategies["futures-risk-parity-commodities-vol-target"],
                tickers=("ES",), horizon="daily")  # fmt: skip
    source = registry.tickers["ES"].price("hourly")
    store.record(source, [_bar(THU, 1.0)], _pull(THU), "hourly")
    assert tick_reads.newest_bar(registry, store, s, _pull(FRI)) is None
