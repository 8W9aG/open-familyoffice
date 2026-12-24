"""Tests for the release-day underdogs in Polymarket's daily Bitcoin markets (draw-1213201758)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_release_day_underdogs as m
from open_familyoffice.units import Source

AT = datetime(2025, 6, 11, tzinfo=UTC)  # 00:00 UTC on a CPI day
NOON = AT + timedelta(hours=16)  # noon New York time, in summer
CPI = AT + timedelta(hours=12, minutes=30)  # 08:30 New York time
PARAMS = {"days_to_close": 1, "low": 0.10, "high": 0.45, "stake": 0.05}


def _contract(market: str, price: float, closes: datetime = NOON) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "btc-up-or-down-daily", closes - timedelta(days=2), closes, trades,
                    None, None)  # fmt: skip


def _signals(*times: datetime, source: Source = m.RELEASES[0]) -> dict:
    bars = [Bar(t.isoformat(), {"released": 1.0, "known": 0.0}) for t in times]
    return {SIGNALS: {source: bars}}


def test_release_in_counts_a_release_after_the_start_and_at_or_before_the_end():
    signals = _signals(CPI)[SIGNALS]
    assert m.release_in(signals, AT, NOON)
    assert m.release_in(signals, AT, CPI)  # at the end: in the span
    assert not m.release_in(signals, CPI, NOON)  # at the start: not in the span
    assert not m.release_in(signals, AT, CPI - timedelta(seconds=1))
    assert not m.release_in({}, AT, NOON)


def test_release_in_reads_each_release():
    for source in m.RELEASES:
        assert m.release_in(_signals(CPI, source=source)[SIGNALS], AT, NOON)
    other = Source("macro-calendar", "release.180")  # weekly claims: not one of the five
    assert not m.release_in(_signals(CPI, source=other)[SIGNALS], AT, NOON)


def test_step_buys_the_underdog_on_a_release_day():
    open_ = [
        _contract("UP-CHEAP", 0.30),  # Up at 30c: buy Up.
        _contract("DOWN-CHEAP", 0.75),  # Down at 25c: buy Down.
        _contract("EVEN", 0.50),  # no underdog in the band.
        _contract("UP-AT-LOW", 0.10),  # the band's foot.
        _contract("UP-TOO-CHEAP", 0.09),  # under the band.
        _contract("UP-AT-HIGH", 0.45),  # the band's top.
        _contract("UP-TOO-DEAR", 0.46),  # above the band, and Down at 54c is too.
    ]
    orders, state = m.step(AT, open_, {**PARAMS, **_signals(CPI)}, "kept")
    assert orders == [
        Order("UP-CHEAP", YES, 0.05),
        Order("DOWN-CHEAP", NO, 0.05),
        Order("UP-AT-LOW", YES, 0.05),
        Order("UP-AT-HIGH", YES, 0.05),
    ]
    assert state == "kept"


def test_step_buys_nothing_without_a_release_before_the_close():
    open_ = [_contract("UP-CHEAP", 0.30)]
    assert m.step(AT, open_, PARAMS, "kept") == ([], "kept")  # no signals at all
    after_close = _signals(NOON + timedelta(days=1))
    assert m.step(AT, open_, {**PARAMS, **after_close})[0] == []
    before = _signals(AT - timedelta(hours=1))  # yesterday's release
    assert m.step(AT, open_, {**PARAMS, **before})[0] == []


def test_step_keeps_only_the_markets_whose_span_holds_the_release():
    today = _contract("TODAY", 0.30)
    yesterday = _contract("YESTERDAY", 0.30, closes=CPI - timedelta(minutes=1))
    orders, _ = m.step(AT, [today, yesterday], {**PARAMS, **_signals(CPI)})
    assert orders == [Order("TODAY", YES, 0.05)]
