"""Tests for the bill-yield bet on Kalshi's far Fed markets (draw-1204142747)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_fed_bill_lead as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
CLOSES = AT + timedelta(days=60)  # inside the window of 30 to 100 days


def _bar(day: datetime, value: float) -> Bar:
    return Bar(day.isoformat(), {"value": value, "known": 0.0})


def _bills(moved: float, days: int = 28) -> list[Bar]:
    """Bills at 4.0 ``days`` days before the last bar, and at 4.0 + ``moved`` at the last bar."""
    last = AT - timedelta(days=1)
    return [_bar(last - timedelta(days=days), 4.0), _bar(last - timedelta(days=days - 1), 9.0),
            _bar(last, 4.0 + moved)]  # fmt: skip


def _params(moved: float = 0.25, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _bills(moved)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None)


def test_change_reads_the_last_value_less_the_value_lookback_days_before():
    bars = _bills(0.3)
    assert m.change(bars, 28) == 0.3 + 4.0 - 4.0
    assert abs(m.change(bars, 27) - (4.3 - 9.0)) < 1e-12  # the bar a day later is the older one
    assert m.change(bars, 29) is None  # no bar that old
    assert m.change([], 28) is None
    assert m.change(None, 28) is None


def test_side_of_follows_a_large_move_only():
    assert m.side_of(0.15, 0.15) == YES
    assert m.side_of(-0.15, 0.15) == NO
    assert m.side_of(0.149, 0.15) is None
    assert m.side_of(-0.149, 0.15) is None
    assert m.side_of(None, 0.15) is None


def test_step_buys_the_side_that_a_rise_favours_inside_the_band():
    open_ = [
        _contract("KXFED-25SEP-T4.00", None),  # no trade
        _contract("KXFED-25SEP-T4.25", 0.60),  # yes at 60c
        _contract("KXFED-25SEP-T4.50", 0.86),  # yes at 86c: too dear
        _contract("KXFED-25SEP-T4.75", 0.85),  # the band's top
        _contract("KXFED-25SEP-T5.00", 0.15),  # the band's foot
        _contract("KXFED-25SEP-T5.25", 0.14),  # too cheap
        _contract("KXFED-25SEP", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(), "kept")
    assert orders == [
        Order("KXFED-25SEP-T4.25", YES, m.STAKE),
        Order("KXFED-25SEP-T4.75", YES, m.STAKE),
        Order("KXFED-25SEP-T5.00", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_after_a_fall():
    c = _contract("KXFED-25SEP-T4.25", 0.30)  # no at 70c
    assert m.step(AT, [c], _params(-0.25))[0] == [Order(c.market, NO, m.STAKE)]
    dear = _contract("KXFED-25SEP-T4.50", 0.10)  # no at 90c: too dear
    assert m.step(AT, [dear], _params(-0.25))[0] == []


def test_step_buys_nothing_after_a_small_move_or_without_the_bills():
    c = _contract("KXFED-25SEP-T4.25", 0.50)
    assert m.step(AT, [c], _params(0.1))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: []}})[0] == []


def test_step_reads_only_markets_inside_the_window():
    inside = [_contract("A-T4.25", 0.5, AT + timedelta(days=30)),
              _contract("B-T4.25", 0.5, AT + timedelta(days=100))]  # fmt: skip
    outside = [_contract("C-T4.25", 0.5, AT + timedelta(days=30) - timedelta(seconds=1)),
               _contract("D-T4.25", 0.5, AT + timedelta(days=100, seconds=1))]  # fmt: skip
    orders = m.step(AT, inside + outside, _params())[0]
    assert orders == [Order("A-T4.25", YES, m.STAKE), Order("B-T4.25", YES, m.STAKE)]


def test_step_reads_its_parameters():
    c = _contract("KXFED-25SEP-T4.25", 0.60)
    assert m.step(AT, [c], _params(move=0.3))[0] == []
    assert m.step(AT, [c], _params(lookback=40))[0] == []  # no bar that old
    assert m.step(AT, [c], _params(min_days_to_close=61))[0] == []
    assert m.step(AT, [c], _params(days_to_close=59))[0] == []
    assert m.step(AT, [c], _params(low=0.65))[0] == []
    assert m.step(AT, [c], _params(high=0.55))[0] == []
    assert m.step(AT, [c], _params(stake=0.05))[0] == [Order(c.market, YES, 0.05)]
