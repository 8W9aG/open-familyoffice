"""Tests for the T3MFF-spread bet on the Fed threshold in doubt (draw-1222032625)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_doubt_bill_spread as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
CLOSES = AT + timedelta(days=15)  # inside the 30-day window


def _spread(latest: float, earlier: float = 0.0) -> list[Bar]:
    """Three T3MFF bars so tests catch reading index 0 or +1 instead of the last."""
    last = AT - timedelta(days=1)
    return [Bar((last - timedelta(days=14)).isoformat(), {"value": earlier}),
            Bar((last - timedelta(days=7)).isoformat(), {"value": earlier}),
            Bar(last.isoformat(), {"value": latest})]  # fmt: skip


def _params(latest: float = 0.25, earlier: float = 0.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _spread(latest, earlier)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None)


def test_step_buys_yes_on_the_threshold_in_doubt_at_or_above_spread():
    c = _contract("KXFED-25JUL-T4.25", 0.60)
    orders, state = m.step(AT, [c, _contract("KXFED-25JUL-T4.50", 0.05)], _params(0.125), "kept")
    assert orders == [Order(c.market, YES, m.STAKE)]
    assert state == "kept"
    assert m.step(AT, [_contract("X-T4.25", 0.15)], _params())[0] == [
        Order("X-T4.25", YES, m.STAKE)
    ]
    assert m.step(AT, [_contract("X-T4.25", 0.8549)], _params())[0] == [
        Order("X-T4.25", YES, m.STAKE)
    ]
    assert m.step(AT, [_contract("X-T4.25", 0.86)], _params())[0] == []
    assert m.step(AT, [_contract("X-T4.25", 0.14)], _params())[0] == []


def test_step_buys_no_at_or_below_negative_spread_and_checks_side_price():
    c = _contract("KXFED-25JUL-T4.25", 0.30)  # no at 70c
    assert m.step(AT, [c], _params(-0.125))[0] == [Order(c.market, NO, m.STAKE)]
    dear = _contract("KXFED-25JUL-T4.50", 0.14)  # no at 86c: above high
    assert m.step(AT, [dear], _params(-0.25))[0] == []
    # Asymmetric band distinguishes side_price(NO) from side_price(YES).
    cheap_no = _contract("KXFED-25JUL-T4.25", 0.80)  # no at 20c, yes at 80c
    assert m.step(AT, [cheap_no], _params(-0.25, low=0.10, high=0.30))[0] == [
        Order(cheap_no.market, NO, m.STAKE)
    ]
    assert m.step(AT, [cheap_no], _params(0.25, low=0.10, high=0.30))[0] == []


def test_step_buys_nothing_inside_cutoff_or_without_signal():
    c = _contract("KXFED-25JUL-T4.25", 0.50)
    assert m.step(AT, [c], _params(0.12, earlier=0.50))[0] == []
    assert m.step(AT, [c], _params(-0.12, earlier=-0.50))[0] == []
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: []}})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    assert m.step(AT, [c], {})[0] == []


def test_step_reads_its_parameters():
    c = _contract("KXFED-25JUL-T4.25", 0.60)
    assert m.step(AT, [c], _params(0.25, spread=0.30))[0] == []
    assert m.step(AT, [c], _params(0.25, days_to_close=10))[0] == []
    assert m.step(AT, [_contract("X-T4.25", 0.60, AT + timedelta(days=30))], _params())[0] == [
        Order("X-T4.25", YES, m.STAKE)
    ]
    assert m.step(AT, [_contract("X-T4.25", 0.60, AT + timedelta(days=31))], _params())[0] == []
    assert m.step(AT, [c], _params(low=0.65))[0] == []
    assert m.step(AT, [c], _params(high=0.55))[0] == []
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, YES, 0.02)]
