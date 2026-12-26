"""Tests for consumer spending's side of Kalshi GDP markets (draw-1226194609)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_consumer_spending as m

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2, inside 90 days of AT
Q2 = "2025-04-01"
FLAT = {"2025-01": 100.0, "2025-02": 100.0, "2025-03": 100.0}  # the quarter before


def _bars(**months: float) -> list[Bar]:
    """The quarter before at 100, then ``apr``, ``may`` and ``jun`` where given."""
    names = {"apr": "2025-04", "may": "2025-05", "jun": "2025-06"}
    values = FLAT | {names[k]: v for k, v in months.items()}
    return [Bar(f"{month}-01T00:00:00+00:00", {m.FIELD: v}) for month, v in values.items()]


def _params(apr: float = 101.0, **extra: float) -> dict:
    """Spending at ``apr`` in the quarter: 101 is a yearly rate of 4.06%."""
    return {SIGNALS: {m.SIGNAL: _bars(apr=apr)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "PCEC96")
    assert m.FIELD == "value"
    assert m.DAYS_TO_CLOSE == 90
    assert m.MARGIN == 1.0
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


def test_quarter_months_cross_the_year():
    assert m.quarter_months("2025-01-01") == [
        "2024-10",
        "2024-11",
        "2024-12",
        "2025-01",
        "2025-02",
        "2025-03",
    ]
    assert m.quarter_months("2025-10-01")[-1] == "2025-12"


def test_quarter_growth_compares_the_means_of_the_quarters():
    bars = _bars(apr=100.0, may=101.0, jun=102.0)
    assert m.quarter_growth(bars, Q2) == pytest.approx(100 * (1.01**4 - 1))


def test_quarter_growth_carries_the_newest_month_forward():
    # April at 100 and May at 101.5 give June 101.5, so the mean is 101.
    two = _bars(apr=100.0, may=101.5)
    assert m.quarter_growth(two, Q2) == pytest.approx(100 * (1.01**4 - 1))
    assert m.quarter_growth(_bars(apr=99.0), Q2) == pytest.approx(100 * (0.99**4 - 1))


def test_quarter_growth_needs_the_quarter_before_and_a_month_of_the_quarter():
    assert m.quarter_growth(None, Q2) is None
    assert m.quarter_growth([], Q2) is None
    assert m.quarter_growth(_bars(), Q2) is None
    assert m.quarter_growth(_bars(apr=101.0)[1:], Q2) is None


def test_step_buys_yes_below_the_growth_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # yes at 40c
        _contract("KXGDP-25JUL30-T1.0", 0.86),  # yes at 86c: too dear
        _contract("KXGDP-25JUL30-T1.5", 0.85),  # yes at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # yes at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T3.0", 0.14),  # yes at 14c: too cheap
        _contract("KXGDP-25JUL30-T3.5", 0.50),  # 0.56 points from the growth: too near
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-T1.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_above_the_growth():
    ok = _contract("KXGDP-25JUL30-T5.5", 0.85)  # no at 15c: band bottom
    cheap = _contract("KXGDP-25JUL30-T6.0", 0.90)  # no at 10c: too cheap
    near = _contract("KXGDP-25JUL30-T5.0", 0.50)  # 0.94 points from the growth: too near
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
    assert m.step(AT, [c], _params(margin=3.0))[0] == []
    assert m.step(AT, [c], _params(days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(low=0.45))[0] == []
    assert m.step(AT, [c], _params(high=0.35))[0] == []
    assert m.step(AT, [c], _params(stake=0.05))[0] == [Order(c.market, YES, 0.05)]
