"""Tests for the bet on a lower Fed rate after a stock sell-off (draw-1217102521)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_stock_selloff as m

AT = datetime(2025, 4, 10, tzinfo=UTC)
CLOSES = AT + timedelta(days=30)  # inside the window of 60 days
LAST = AT - timedelta(days=1)


def _spy(moved: float) -> list[Bar]:
    """SPY at 500 14 days before the last bar, and at 500 * exp(``moved``) at the last bar."""
    return [Bar((LAST - timedelta(days=20)).isoformat(), {m.FIELD: 900.0}),
            Bar((LAST - timedelta(days=14)).isoformat(), {m.FIELD: 500.0}),
            Bar((LAST - timedelta(days=7)).isoformat(), {m.FIELD: 100.0}),
            Bar(LAST.isoformat(), {m.FIELD: 500.0 * math.exp(moved)})]  # fmt: skip


def _params(moved: float = -0.08, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _spy(moved)}, **extra}


def _contract(market: str, price: float, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None)


def test_log_change_reads_the_last_close_at_or_before_the_lookback():
    assert math.isclose(m.log_change(_spy(-0.08), 14), -0.08)
    assert math.isclose(m.log_change(_spy(-0.08), 15), math.log(500 * math.exp(-0.08) / 900))
    assert m.log_change(_spy(-0.08), 21) is None  # no bar that old
    assert m.log_change([], 14) is None
    assert m.log_change(None, 14) is None


def test_step_buys_no_on_the_threshold_in_doubt_after_a_fall():
    doubt = _contract("KXFED-25MAY-T4.25", 0.55)  # no at 45c
    sure = _contract("KXFED-25MAY-T4.50", 0.05)
    orders, state = m.step(AT, [doubt, sure], _params(), "kept")
    assert orders == [Order(doubt.market, NO, m.STAKE)]
    assert state == "kept"


def test_step_buys_after_a_fall_past_the_move_only():
    c = _contract("KXFED-25MAY-T4.25", 0.50)
    assert m.step(AT, [c], _params(-0.051))[0] == [Order(c.market, NO, m.STAKE)]
    assert m.step(AT, [c], _params(-0.049))[0] == []
    assert m.step(AT, [c], _params(0.08))[0] == []  # a rise buys nothing


def test_step_buys_nothing_without_spy():
    c = _contract("KXFED-25MAY-T4.25", 0.50)
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []


def test_step_keeps_no_inside_the_band_rounded_to_the_cent():
    assert m.step(AT, [_contract("X-T4.25", 0.85)], _params())[0] == [Order("X-T4.25", NO, m.STAKE)]
    assert m.step(AT, [_contract("X-T4.25", 0.1451)], _params())[0] == [
        Order("X-T4.25", NO, m.STAKE)
    ]  # no at 85.49c rounds to 85c
    assert m.step(AT, [_contract("X-T4.25", 0.14)], _params())[0] == []  # no at 86c
    assert m.step(AT, [_contract("X-T4.25", 0.86)], _params())[0] == []  # no at 14c


def test_step_reads_its_parameters():
    c = _contract("KXFED-25MAY-T4.25", 0.50)
    assert m.step(AT, [c], _params(move=0.1))[0] == []
    assert m.step(AT, [c], _params(lookback=21))[0] == []  # no bar that old
    assert m.step(AT, [c], _params(days_to_close=20))[0] == []
    assert m.step(AT, [c], _params(low=0.55))[0] == []
    assert m.step(AT, [c], _params(high=0.45))[0] == []
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, NO, 0.02)]
    far = _contract("KXFED-25JUL-T4.25", 0.50, AT + timedelta(days=61))
    assert m.step(AT, [far], _params())[0] == []


def test_step_buys_at_a_fall_of_exactly_the_move():
    c = _contract("KXFED-25MAY-T4.25", 0.50)
    edge = -m.log_change(_spy(-0.06), 14)
    assert m.step(AT, [c], _params(-0.06, move=edge))[0] == [Order(c.market, NO, m.STAKE)]


def test_step_reads_the_band_on_the_price_of_no():
    c = _contract("KXFED-25MAY-T4.25", 0.30)  # yes at 30c, no at 70c
    assert m.step(AT, [c], _params(low=0.5))[0] == [Order(c.market, NO, m.STAKE)]
