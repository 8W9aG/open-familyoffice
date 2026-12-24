"""Tests for the GDPNow bet on Kalshi's GDP markets (draw-1204115057)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_gdp_nowcast as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, 12, tzinfo=UTC)  # the advance estimate of the second quarter
Q2 = "2025-04-01T00:00:00+00:00"


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def _params(nowcast: float = 2.0, time: str = Q2, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: [Bar(time, {"value": nowcast, "known": 0.0})]}, **extra}


def test_threshold_reads_positive_negative_and_missing_levels():
    assert m.threshold("KXGDP-25JUL30-T3.5") == 3.5
    assert m.threshold("GDP-23OCT26-TN0.6") == -0.6
    assert m.threshold("GDP-24APR25-T-1.6") == -1.6
    assert m.threshold("KXGDP-25JUL30") is None
    assert m.threshold("KXGDP-25JUL30-TX") is None
    assert m.threshold("GDP-TEST-T2.5") == 2.5  # the last -T is the threshold's


def test_quarter_of_is_the_quarter_before_the_close():
    assert m.quarter_of(CLOSES) == "2025-04-01"
    assert m.quarter_of(datetime(2026, 1, 30, tzinfo=UTC)) == "2025-10-01"
    assert m.quarter_of(datetime(2025, 12, 23, tzinfo=UTC)) == "2025-07-01"  # a late release
    assert m.quarter_of(datetime(2025, 4, 1, tzinfo=UTC)) == "2025-01-01"
    assert m.quarter_of(datetime(2025, 3, 31, tzinfo=UTC)) == "2024-10-01"
    assert m.quarter_of(datetime(2025, 10, 30, tzinfo=UTC)) == "2025-07-01"


def test_step_buys_the_side_that_the_nowcast_favours_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T-1.0", None),  # no trade.
        _contract("KXGDP-25JUL30-T1.0", 0.60),  # nowcast 2.0 is 1.0 above: yes at 60c.
        _contract("KXGDP-25JUL30-T3.0", 0.30),  # 1.0 below: no at 70c.
        _contract("KXGDP-25JUL30-T1.5", 0.50),  # 0.5 above: too near.
        _contract("KXGDP-25JUL30-T2.5", 0.50),  # 0.5 below: too near.
        _contract("KXGDP-25JUL30-T0.5", 0.86),  # yes at 86c: too dear.
        _contract("KXGDP-25JUL30-T0.0", 0.85),  # yes at 85c: the band's top.
        _contract("KXGDP-25JUL30-T4.0", 0.875),  # no at 12.5c: inside the band.
        _contract("KXGDP-25JUL30-T5.0", 0.915),  # no at 8.5c: too cheap.
        _contract("KXGDP-25JUL30-T-0.5", 0.10),  # yes at 10c: the band's foot.
        _contract("KXGDP-25JUL30", 0.5),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T1.0", YES, m.STAKE),
        Order("KXGDP-25JUL30-T3.0", NO, m.STAKE),
        Order("KXGDP-25JUL30-T0.0", YES, m.STAKE),
        Order("KXGDP-25JUL30-T4.0", NO, m.STAKE),
        Order("KXGDP-25JUL30-T-0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_reads_only_markets_inside_the_window_with_a_nowcast_of_their_quarter():
    near = _contract("KXGDP-25SEP29-T1.0", 0.6, AT + timedelta(days=90))
    far = _contract("KXGDP-25SEP29B-T1.0", 0.6, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [near, far], _params())[0] == [Order(near.market, YES, m.STAKE)]
    # A nowcast of another quarter is not read.
    assert m.step(AT, [near], _params(time="2025-01-01T00:00:00+00:00"))[0] == []


def test_step_buys_nothing_without_the_nowcast():
    c = _contract("KXGDP-25JUL30-T1.0", 0.6)
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: []}})[0] == []


def test_step_reads_the_latest_nowcast_and_the_last_trade():
    revised = {SIGNALS: {m.SIGNAL: [Bar(Q2, {"value": 9.0}), Bar(Q2, {"value": 2.0})]}}
    c = _contract("KXGDP-25JUL30-T1.0", 0.6)
    assert m.step(AT, [c], revised)[0] == [Order(c.market, YES, m.STAKE)]
    late = Trade(AT - timedelta(minutes=5), 0.95, 5, True)
    moved = Contract(c.market, c.series, c.opened, c.closes, (*c.trades, late), None, None)
    assert m.step(AT, [moved], _params())[0] == []


def test_step_reads_its_window_margin_band_and_stake_from_the_parameters():
    c = _contract("KXGDP-25JUL30-T1.0", 0.6)
    assert m.step(AT, [c], _params(days_to_close=28))[0] == []
    assert m.step(AT, [c], _params(margin=1.5))[0] == []
    assert m.step(AT, [c], _params(low=0.65))[0] == []
    assert m.step(AT, [c], _params(high=0.55))[0] == []
    assert m.step(AT, [c], _params(stake=0.05, margin=0.5))[0] == [Order(c.market, YES, 0.05)]
