"""Tests for the Kalshi payrolls rule that reads a month's move in the S&P 500 (draw-1223030427)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.payrolls import kalshi_payrolls_stock_month as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T150000"


def _moved(moved: float, days: int = 28) -> list[Bar]:
    """Two closes ``days`` days apart, with a log change of ``moved``."""
    older, newer = AT - timedelta(days=days + 1), AT - timedelta(days=1)
    return [
        Bar(older.isoformat(), {"Close": 500.0}),
        Bar(newer.isoformat(), {"Close": 500.0 * math.exp(moved)}),
    ]


def _contract(market: str = MARKET, *prices: float, closes_in: float = 5) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=20),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.SIGNAL: bars}, **more}


def test_step_buys_yes_after_a_rise_and_no_after_a_fall():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_moved(0.0301)), "kept")
    assert orders == [Order(MARKET, YES, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_moved(-0.0301)))[0] == [Order(MARKET, NO, 0.05)]
    assert k.step(AT, open_, _params(_moved(0.0299)), "kept") == ([], "kept")
    assert k.step(AT, open_, _params(_moved(-0.0299)))[0] == []


def test_step_buys_nothing_without_a_close_a_month_old():
    open_ = [_contract(MARKET, 0.5)]
    assert k.step(AT, open_, _params(_moved(0.05, days=27)))[0] == []
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []
    assert k.step(AT, open_, {})[0] == []


def test_step_reads_the_band_on_the_side_it_buys():
    prices = {"A": 0.14, "B": 0.15, "C": 0.85, "D": 0.86}
    open_ = [_contract(f"KXPAYROLLS-25FEB-{name}", price) for name, price in prices.items()]
    for moved in (0.05, -0.05):
        orders, _ = k.step(AT, open_, _params(_moved(moved)))
        assert [o.market[-1] for o in orders] == ["B", "C"]
    # At a yes price of 20c, only the yes side is from 10c to 30c.
    cheap = [_contract(MARKET, 0.20)]
    band = {"low": 0.10, "high": 0.30}
    assert k.step(AT, cheap, _params(_moved(0.05), **band))[0] == [Order(MARKET, YES, 0.05)]
    assert k.step(AT, cheap, _params(_moved(-0.05), **band))[0] == []


def test_step_skips_untraded_and_far_markets():
    open_ = [
        _contract(MARKET),  # no trade
        _contract("KXPAYROLLS-25FEB-T1", 0.5, closes_in=8),
        _contract("KXPAYROLLS-25FEB-T2", 0.5, closes_in=7),
    ]
    orders, _ = k.step(AT, open_, _params(_moved(0.05)))
    assert orders == [Order("KXPAYROLLS-25FEB-T2", YES, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.90, closes_in=10)]
    bars = _moved(-0.02, days=14)
    given = {"days_to_close": 10, "lookback": 14, "move": 0.019,
             "low": 0.05, "high": 0.20, "stake": 0.02}  # fmt: skip
    assert k.step(AT, open_, _params(bars, **given))[0] == [Order(MARKET, NO, 0.02)]
    for name, value in {"days_to_close": 9, "lookback": 15, "move": 0.021,
                        "low": 0.11, "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, _params(bars, **{**given, name: value}))[0] == []
