"""Tests for copper's side of Kalshi GDP markets (draw-1219103610)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_stock_quarter as family
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_copper_quarter as m
from open_familyoffice.units import Source

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {family.FIELD: value})


def _copper(q2_last: float) -> list[Bar]:
    """Closes: 300 in Q1, 100 on Q1's last day, then ``q2_last`` in Q2."""
    return [_bar("2025-02-14", 300.0), _bar("2025-03-31", 100.0), _bar("2025-06-19", q2_last)]


def _params(q2_last: float = 110.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _copper(q2_last)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_is_copper_and_the_other_defaults_are_the_stock_units():
    assert Source("yahoo-finance", "HG=F") == m.SIGNAL
    assert m.MOVE == 0.075
    assert (m.DAYS_TO_CLOSE, m.LOW, m.HIGH, m.STAKE) == (
        family.DAYS_TO_CLOSE, family.LOW, family.HIGH, family.STAKE,
    )  # fmt: skip


def test_step_buys_yes_after_a_rise_in_the_resolved_quarter():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # yes at 40c
        _contract("KXGDP-25JUL30-T3.0", 0.86),  # too dear
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # band bottom, negative threshold
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(110.0), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_after_a_fall_in_the_resolved_quarter():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.85)  # no at 15c
    cheap = _contract("KXGDP-25JUL30-T2.5", 0.90)  # no at 10c: too cheap
    assert m.step(AT, [ok, cheap], _params(90.0))[0] == [Order(ok.market, NO, m.STAKE)]


def test_step_needs_a_move_of_seven_and_a_half_percent():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    # A log change of 6.8% gives no side; one of 7.7% does.
    assert m.step(AT, [c], _params(107.0))[0] == []
    assert m.step(AT, [c], _params(108.0))[0] == [Order(c.market, YES, m.STAKE)]


def test_step_skips_missing_signals_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: [_bar("2025-03-31", 100.0)]}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))  # exactly 90 days
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params(110.0))[0] == [Order(edge.market, YES, m.STAKE)]


def test_step_buys_at_the_top_of_the_band():
    top = _contract("KXGDP-25JUL30-T2.0", 0.85)  # yes at 85c: band top
    assert m.step(AT, [top], _params(110.0))[0] == [Order(top.market, YES, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)
    assert m.step(AT, [c], _params(110.0, move=0.2))[0] == []
    assert m.step(AT, [c], _params(110.0, days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(110.0, low=0.45))[0] == []
    assert m.step(AT, [c], _params(110.0, high=0.35))[0] == []
    assert m.step(AT, [c], _params(110.0, stake=0.05))[0] == [Order(c.market, YES, 0.05)]
