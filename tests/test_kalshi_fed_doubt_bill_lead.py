"""Tests for the bill-yield bet on the Fed threshold in doubt (draw-1216151357)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_doubt_bill_lead as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
CLOSES = AT + timedelta(days=3)  # inside the window of 7 days


def _bills(moved: float) -> list[Bar]:
    """Bills at 4.0 28 days before the last bar, and at 4.0 + ``moved`` at the last bar."""
    last = AT - timedelta(days=1)
    return [Bar((last - timedelta(days=28)).isoformat(), {"value": 4.0}),
            Bar(last.isoformat(), {"value": 4.0 + moved})]  # fmt: skip


def _params(moved: float = 0.25, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _bills(moved)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None)


def test_in_doubt_takes_the_market_nearest_50c_of_each_meeting():
    later = CLOSES + timedelta(days=2)
    open_ = [
        _contract("KXFED-25JUL-T4.00", 0.90),
        _contract("KXFED-25JUL-T4.25", 0.454),  # 45c: 5c from 50c
        _contract("KXFED-25JUL-T4.50", 0.20),
        _contract("KXFED-25JUL-T4.75", None),  # no trade
        _contract("KXFED-25JUL", 0.50),  # no threshold
        _contract("KXFED-25JUX-T4.25", 0.55, later),  # another day: 5c from 50c
        _contract("KXFED-25JUX-T4.00", 0.45, later),  # a tie, and the lower id
    ]
    assert [c.market for c in m.in_doubt(open_, AT, 7)] == ["KXFED-25JUL-T4.25",
                                                              "KXFED-25JUX-T4.00"]  # fmt: skip
    assert m.in_doubt([_contract("KXFED-25JUL-T4.75", None)], AT, 7) == []


def test_in_doubt_reads_only_markets_that_close_inside_the_window():
    edge = _contract("A-T4.25", 0.5, AT + timedelta(days=7))
    far = _contract("B-T4.25", 0.5, AT + timedelta(days=7, seconds=1))
    closed = _contract("C-T4.25", 0.5, AT)
    assert m.in_doubt([edge, far, closed], AT, 7) == [edge]


def test_step_buys_the_side_that_a_rise_favours_inside_the_band():
    c = _contract("KXFED-25JUL-T4.25", 0.60)
    orders, state = m.step(AT, [c, _contract("KXFED-25JUL-T4.50", 0.05)], _params(), "kept")
    assert orders == [Order(c.market, YES, m.STAKE)]
    assert state == "kept"
    assert m.step(AT, [_contract("X-T4.25", 0.85)], _params())[0] == [
        Order("X-T4.25", YES, m.STAKE)
    ]  # the band's top
    assert m.step(AT, [_contract("X-T4.25", 0.86)], _params())[0] == []


def test_step_buys_no_after_a_fall():
    c = _contract("KXFED-25JUL-T4.25", 0.30)  # no at 70c
    assert m.step(AT, [c], _params(-0.25))[0] == [Order(c.market, NO, m.STAKE)]
    dear = _contract("KXFED-25JUL-T4.50", 0.14)  # no at 86c: too dear
    assert m.step(AT, [dear], _params(-0.25))[0] == []


def test_step_buys_nothing_after_a_small_move_or_without_the_bills():
    c = _contract("KXFED-25JUL-T4.25", 0.50)
    assert m.step(AT, [c], _params(0.1))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []


def test_step_reads_its_parameters():
    c = _contract("KXFED-25JUL-T4.25", 0.60)
    assert m.step(AT, [c], _params(move=0.3))[0] == []
    assert m.step(AT, [c], _params(lookback=40))[0] == []  # no bar that old
    assert m.step(AT, [c], _params(days_to_close=2))[0] == []
    assert m.step(AT, [c], _params(low=0.65))[0] == []
    assert m.step(AT, [c], _params(high=0.55))[0] == []
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, YES, 0.02)]


def test_in_doubt_reads_the_distance_in_cents():
    near, far = _contract("B-T4.25", 0.59), _contract("A-T4.25", 0.40)  # 9c and 10c from 50c
    assert m.in_doubt([far, near], AT, 7) == [near]


def test_step_buys_at_the_band_foot_and_rounds_the_price_to_the_cent():
    assert m.step(AT, [_contract("X-T4.25", 0.15)], _params())[0] == [
        Order("X-T4.25", YES, m.STAKE)
    ]
    assert m.step(AT, [_contract("X-T4.25", 0.8549)], _params())[0] == [
        Order("X-T4.25", YES, m.STAKE)
    ]
