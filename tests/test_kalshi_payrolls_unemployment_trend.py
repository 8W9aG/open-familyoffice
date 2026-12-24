"""Tests for the Kalshi payrolls rule that reads the unemployment rate's trend (draw-1216203138)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.payrolls import kalshi_payrolls_unemployment_trend as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T150000"


def _rates(*values: float) -> list[Bar]:
    return [Bar((AT - timedelta(days=31 * (len(values) - i))).isoformat(), {"value": v})
            for i, v in enumerate(values)]  # fmt: skip


def _moved(moved: float) -> list[Bar]:
    """Six months whose last three average ``moved`` above the three before."""
    return _rates(9.9, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0 + 3 * moved)


def _contract(market: str = MARKET, *prices: float, closes_in: float = 20) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.SIGNAL: bars}, **more}


def test_trend_compares_the_last_means():
    assert k.trend(_rates(1.0, 3.6, 3.7, 3.8, 3.9, 4.0, 4.2), 3) == 0.333333333
    assert k.trend(_rates(3.6, 3.7, 3.8, 3.9), 2) == 0.2
    assert k.trend(_rates(3.6, 3.7, 3.8), 2) is None
    assert k.trend([], 3) is None
    assert k.trend(None, 3) is None


def test_side_of_reads_the_move_both_ways():
    assert k.side_of(0.1, 0.1) == NO
    assert k.side_of(-0.1, 0.1) == YES
    assert k.side_of(0.09, 0.1) is None
    assert k.side_of(-0.09, 0.1) is None
    assert k.side_of(None, 0.1) is None


def test_step_buys_no_after_a_rise_and_yes_after_a_fall():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_moved(0.1)), "kept")
    assert orders == [Order(MARKET, NO, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_moved(-0.1)))[0] == [Order(MARKET, YES, 0.05)]
    assert k.step(AT, open_, _params(_moved(0.0)))[0] == []
    assert k.step(AT, open_, _params(_rates(4.0, 4.0, 4.0, 4.0, 4.3)))[0] == []  # too few
    assert k.step(AT, open_, {})[0] == []
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []


def test_step_reads_the_band_on_the_side_it_buys():
    prices = {"A": 0.14, "B": 0.15, "C": 0.85, "D": 0.86}  # no costs 1 less the yes price
    open_ = [_contract(f"KXPAYROLLS-25FEB-{n}", p) for n, p in prices.items()]
    orders, _ = k.step(AT, open_, _params(_moved(0.1)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    orders, _ = k.step(AT, open_, _params(_moved(-0.1)))
    assert [o.market[-1] for o in orders] == ["B", "C"]


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),  # no trade
        _contract("KXPAYROLLS-25FEB-T1", 0.5, closes_in=31),
        _contract("KXPAYROLLS-25FEB-T2", 0.5, closes_in=30),
    ]
    orders, _ = k.step(AT, open_, _params(_moved(0.1)))
    assert orders == [Order("KXPAYROLLS-25FEB-T2", NO, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.90, closes_in=20)]
    bars = _rates(4.0, 4.0, 4.06, 4.0)  # the last two average 0.03 above the two before
    given = {"days_to_close": 21, "months": 2, "move": 0.03, "low": 0.05, "high": 0.2,
             "stake": 0.01}  # fmt: skip
    assert k.step(AT, open_, _params(bars, **given))[0] == [Order(MARKET, NO, 0.01)]
    for name, value in {"days_to_close": 19, "months": 1, "move": 0.04, "low": 0.11,
                        "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, _params(bars, **{**given, name: value}))[0] == []
