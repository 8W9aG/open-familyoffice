"""Tests for the one-sided financial-conditions rule on Kalshi GDP markets (draw-1214020600)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_financial_conditions_downside as m

AT = datetime(2025, 4, 30, tzinfo=UTC)
CLOSES = AT + timedelta(days=45)  # inside the default 90-day window


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value, "known": 0.0})


def _index(moved: float) -> list[Bar]:
    """Five Fridays of the index: 0 for four weeks, then ``moved``."""
    days = ["2025-03-21", "2025-03-28", "2025-04-04", "2025-04-11"]
    return [*(_bar(d, 0.0) for d in days), _bar("2025-04-18", moved)]


def _params(moved: float = 0.12, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _index(moved)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "NFCI")
    assert m.DAYS_TO_CLOSE == 90
    assert m.LOOKBACK == 28
    assert m.MOVE == 0.10
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


def test_step_buys_no_after_a_tightening_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # no at 60c
        _contract("KXGDP-25JUL30-T3.0", 0.14),  # no at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.15),  # no at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.85),  # no at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T4.0", 0.86),  # no at 14c: too cheap
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(0.10), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", NO, m.STAKE),
        Order("KXGDP-25JUL30-T3.5", NO, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", NO, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_nothing_after_a_loosening_or_a_small_rise():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(-0.30))[0] == []  # one-sided: a loosening buys no yes
    assert m.step(AT, [c], _params(0.099))[0] == []
    assert m.step(AT, [c], _params(0.0))[0] == []


def test_step_needs_the_index_and_a_long_enough_history():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    short = {SIGNALS: {m.SIGNAL: _index(0.30)[-2:]}}  # one week: no value 28 days back
    assert m.step(AT, [c], short)[0] == []


def test_step_skips_far_markets():
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params())[0] == [Order(edge.market, NO, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # no at 60c
    assert m.step(AT, [c], _params(0.12, move=0.13))[0] == []
    assert m.step(AT, [c], _params(0.12, lookback=35))[0] == []  # no value 35 days back
    assert m.step(AT, [c], _params(0.12, days_to_close=44))[0] == []
    assert m.step(AT, [c], _params(0.12, low=0.65))[0] == []
    assert m.step(AT, [c], _params(0.12, low=0.6))[0] == [Order(c.market, NO, m.STAKE)]  # edge
    assert m.step(AT, [c], _params(0.12, high=0.55))[0] == []
    assert m.step(AT, [c], _params(0.12, stake=0.05))[0] == [Order(c.market, NO, 0.05)]
