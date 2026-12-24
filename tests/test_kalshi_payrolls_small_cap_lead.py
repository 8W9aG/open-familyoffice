"""Tests for the Kalshi payrolls rule that reads small caps against large caps (draw-1213111807)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_small_cap_lead as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
LAST = AT - timedelta(days=1)
MARKET = "KXPAYROLLS-25FEB-T150000"


def _bar(day: datetime, close: float) -> Bar:
    return Bar(day.isoformat(), {k.FIELD: close})


def _funds(moved: float, days: int = 28) -> dict:
    """Bars where small caps moved by ``moved`` in log terms against flat large caps."""
    old = LAST - timedelta(days=days)
    small = [_bar(old, 100.0), _bar(LAST, 100.0 * math.exp(moved))]
    large = [_bar(old, 400.0), _bar(LAST, 400.0)]
    return {k.SMALL: small, k.LARGE: large}


def _contract(market: str = MARKET, *prices: float, closes_in: float = 10) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(signals: dict, **more: float) -> dict:
    return {SIGNALS: signals, **more}


def test_ratios_keep_only_the_days_both_funds_have():
    day = datetime(2025, 1, 2, tzinfo=UTC)
    small = [_bar(day, 200.0), _bar(day + timedelta(days=1), 210.0)]
    large = [_bar(day + timedelta(days=1), 420.0), _bar(day + timedelta(days=2), 430.0)]
    assert k.ratios(small, large) == [("2025-01-03", pytest.approx(math.log(0.5)))]
    assert k.ratios(None, large) == []
    assert k.ratios(small, None) == []


def test_relative_move_reads_the_change_of_the_ratio():
    assert k.relative_move(*_funds(0.04).values(), 28) == pytest.approx(0.04)
    assert k.relative_move(*_funds(0.04, days=20).values(), 28) is None  # no day 28 days old
    assert k.relative_move(None, None, 28) is None
    old = LAST - timedelta(days=30)
    small = [_bar(old, 100.0), _bar(LAST - timedelta(days=28), 110.0), _bar(LAST, 121.0)]
    large = [_bar(old, 100.0), _bar(LAST - timedelta(days=28), 110.0), _bar(LAST, 110.0)]
    assert k.relative_move(small, large, 28) == pytest.approx(math.log(1.1))  # the day at 28


def test_step_buys_yes_after_small_caps_lead_and_no_after_they_lag():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_funds(0.031)), "kept")
    assert orders == [Order(MARKET, YES, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_funds(-0.031)))[0] == [Order(MARKET, NO, 0.05)]
    assert k.step(AT, open_, _params(_funds(0.029)))[0] == []
    assert k.step(AT, open_, _params(_funds(-0.029)))[0] == []
    assert k.step(AT, open_, {})[0] == []
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []


def test_step_reads_the_band_on_the_side_it_buys():
    prices = {"A": 0.86, "B": 0.85, "C": 0.15, "D": 0.14}  # no costs 1 less the yes price
    open_ = [_contract(f"KXPAYROLLS-25FEB-{n}", p) for n, p in prices.items()]
    orders, _ = k.step(AT, open_, _params(_funds(-0.05)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    edges = [_contract("KXPAYROLLS-25FEB-L", 0.15), _contract("KXPAYROLLS-25FEB-H", 0.85)]
    orders, _ = k.step(AT, edges, _params(_funds(0.05)))  # yes at exactly each edge
    assert [o.market[-1] for o in orders] == ["L", "H"]


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),  # no trade
        _contract("KXPAYROLLS-25FEB-T1", 0.5, closes_in=15),
        _contract("KXPAYROLLS-25FEB-T2", 0.5, closes_in=14),
    ]
    orders, _ = k.step(AT, open_, _params(_funds(0.05)))
    assert orders == [Order("KXPAYROLLS-25FEB-T2", YES, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.10, closes_in=20)]
    signals = _funds(0.02, days=10)
    given = {"days_to_close": 21, "lookback": 10, "move": 0.015, "low": 0.05, "high": 0.2,
             "stake": 0.01}  # fmt: skip
    assert k.step(AT, open_, _params(signals, **given))[0] == [Order(MARKET, YES, 0.01)]
    for name, value in {"days_to_close": 19, "lookback": 11, "move": 0.025, "low": 0.11,
                        "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, _params(signals, **{**given, name: value}))[0] == []
