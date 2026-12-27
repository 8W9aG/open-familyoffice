"""Tests for payroll growth's side of Kalshi GDP markets (draw-1227005412)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_payrolls as m

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2, inside 90 days of AT


def _params(**extra: float) -> dict:
    """Payrolls at 100 in Q1 2025 and 100.5 in April: 2.02% a year, so 3.52% with productivity."""
    values = {"2025-01": 100.0, "2025-02": 100.0, "2025-03": 100.0, "2025-04": 100.5}
    bars = [Bar(f"{month}-01T00:00:00+00:00", {"value": v}) for month, v in values.items()]
    return {SIGNALS: {m.SIGNAL: bars}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "PAYEMS")
    assert m.PRODUCTIVITY == 1.5
    assert m.DAYS_TO_CLOSE == 90
    assert m.MARGIN == 1.0
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


def test_step_buys_yes_below_the_implied_growth_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # 1.02 points under: yes at 40c
        _contract("KXGDP-25JUL30-T1.0", 0.86),  # yes at 86c: too dear
        _contract("KXGDP-25JUL30-T1.5", 0.85),  # yes at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # yes at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T0.5", 0.14),  # yes at 14c: too cheap
        _contract("KXGDP-25JUL30-T3.0", 0.50),  # 0.52 points under: too near
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-T1.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_above_the_implied_growth():
    ok = _contract("KXGDP-25JUL30-T5.0", 0.85)  # no at 15c: band bottom
    cheap = _contract("KXGDP-25JUL30-T5.5", 0.90)  # no at 10c: too cheap
    near = _contract("KXGDP-25JUL30-T4.5", 0.50)  # 0.98 points over: too near
    assert m.step(AT, [ok, cheap, near], _params())[0] == [Order(ok.market, NO, m.STAKE)]


def test_step_reads_each_markets_own_quarter():
    # A market closing in October resolves on Q3, of which no month is known yet.
    q3 = _contract("KXGDP-25OCT30-T2.0", 0.50, datetime(2025, 10, 30, tzinfo=UTC))
    q2 = _contract("KXGDP-25JUL30-T2.0", 0.50)
    orders = m.step(AT, [q3, q2], _params(days_to_close=140))[0]
    assert orders == [Order(q2.market, YES, m.STAKE)]


def test_step_skips_missing_signals_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params())[0] == [Order(edge.market, YES, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # yes at 40c
    assert m.step(AT, [c], _params(productivity=0.5))[0] == []
    assert m.step(AT, [c], _params(margin=3.0))[0] == []
    assert m.step(AT, [c], _params(days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(low=0.45))[0] == []
    assert m.step(AT, [c], _params(high=0.35))[0] == []
    assert m.step(AT, [c], _params(stake=0.05))[0] == [Order(c.market, YES, 0.05)]
