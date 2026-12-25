"""Tests for industrial production's side of Kalshi GDP markets (draw-1217111052)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_industrial_production as m

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2, inside 90 days of AT


def _bar(month: str, value: float) -> Bar:
    return Bar(f"{month}-01T00:00:00+00:00", {m.FIELD: value})


def _index(end: float) -> list[Bar]:
    """Months: 90 and 100 before Q2 2025, 100.5 then ``end`` in it, 500 in Q3."""
    return [
        _bar("2025-02", 90.0),
        _bar("2025-03", 100.0),
        _bar("2025-04", 100.5),
        _bar("2025-05", end),
        _bar("2025-07", 500.0),
    ]


def _params(end: float = 102.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _index(end)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "INDPRO")
    assert m.FIELD == "value"
    assert m.DAYS_TO_CLOSE == 90
    assert m.MOVE == 0.01
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


def test_quarter_change_runs_from_the_last_month_before_to_the_newest_in_the_quarter():
    assert m.quarter_change(_index(102.0), "2025-04-01") == pytest.approx(math.log(1.02))
    # Q1 2025: no month of 2024 is known, so the change is unknown.
    assert m.quarter_change(_index(102.0), "2025-01-01") is None
    # Q3 2025: 500 against May's 102, the last month before the quarter.
    assert m.quarter_change(_index(102.0), "2025-07-01") == pytest.approx(math.log(500 / 102))


def test_quarter_change_needs_a_month_in_the_quarter_and_one_before():
    assert m.quarter_change(None, "2025-04-01") is None
    assert m.quarter_change([], "2025-04-01") is None
    assert m.quarter_change([_bar("2025-03", 100.0)], "2025-04-01") is None
    assert m.quarter_change([_bar("2025-04", 100.0)], "2025-04-01") is None


def test_step_buys_yes_after_a_rise_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # yes at 40c
        _contract("KXGDP-25JUL30-T3.0", 0.86),  # yes at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.85),  # yes at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # yes at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T4.0", 0.14),  # yes at 14c: too cheap
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(102.0), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-T3.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_after_a_fall():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.85)  # no at 15c: band bottom
    cheap = _contract("KXGDP-25JUL30-T2.5", 0.90)  # no at 10c: too cheap
    assert m.step(AT, [ok, cheap], _params(98.0))[0] == [Order(ok.market, NO, m.STAKE)]


def test_step_reads_each_markets_own_quarter():
    # A market closing in October 2025 resolves on Q3: 500 against May's 100.5.
    # A market closing in July 2025 resolves on Q2: 100.5 against 100, too small a change.
    q3 = _contract("KXGDP-25OCT30-T2.0", 0.50, datetime(2025, 10, 30, tzinfo=UTC))
    q2 = _contract("KXGDP-25JUL30-T2.0", 0.50)
    params = _params(100.5, days_to_close=140)
    assert m.step(AT, [q3, q2], params)[0] == [Order(q3.market, YES, m.STAKE)]


def test_step_skips_small_changes_missing_signals_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(100.9))[0] == []
    assert m.step(AT, [c], _params(99.1))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params(102.0))[0] == [Order(edge.market, YES, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # yes at 40c
    assert m.step(AT, [c], _params(102.0, move=0.03))[0] == []
    assert m.step(AT, [c], _params(102.0, days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(102.0, low=0.45))[0] == []
    assert m.step(AT, [c], _params(102.0, high=0.35))[0] == []
    assert m.step(AT, [c], _params(102.0, stake=0.05))[0] == [Order(c.market, YES, 0.05)]
