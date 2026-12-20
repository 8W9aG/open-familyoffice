"""Tests for the bet on a lower Fed rate after a sell-off that the 2-year yield joins."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_growth_selloff as m
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_stock_selloff as selloff

AT = datetime(2024, 8, 10, tzinfo=UTC)
CLOSES = AT + timedelta(days=30)  # inside the window of 60 days
LAST = AT - timedelta(days=1)


def _spy(moved: float) -> list[Bar]:
    """SPY at 500 14 days before the last bar, and at 500 * exp(``moved``) at the last bar."""
    return [Bar((LAST - timedelta(days=14)).isoformat(), {selloff.FIELD: 500.0}),
            Bar(LAST.isoformat(), {selloff.FIELD: 500.0 * math.exp(moved)})]  # fmt: skip


def _yield(moved: float) -> list[Bar]:
    """The yield at 4.40 21 days back, 4.30 14 days back, and 4.30 + ``moved`` at the last bar."""
    return [Bar((LAST - timedelta(days=21)).isoformat(), {"value": 4.40}),
            Bar((LAST - timedelta(days=14)).isoformat(), {"value": 4.30}),
            Bar(LAST.isoformat(), {"value": 4.30 + moved})]  # fmt: skip


def _params(spy: float = -0.08, two: float | None = -0.30) -> dict:
    signals = {selloff.SIGNAL: _spy(spy)}
    if two is not None:
        signals[m.YIELD] = _yield(two)
    return {SIGNALS: signals}


def _contract(market: str, price: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=90), CLOSES, trades, None, None)


def test_step_buys_no_after_a_fall_that_the_yield_joins():
    doubt = _contract("KXFED-24SEP-T5.25", 0.50)
    orders, state = m.step(AT, [doubt], _params(), "kept")
    assert orders == [Order(doubt.market, NO, selloff.STAKE)]
    assert state == "kept"


def test_step_needs_the_yield_to_fall_past_yield_move():
    c = _contract("KXFED-24SEP-T5.25", 0.50)
    assert m.step(AT, [c], _params(two=-0.16))[0] == [Order(c.market, NO, selloff.STAKE)]
    assert m.step(AT, [c], _params(two=-0.14))[0] == []
    assert m.step(AT, [c], _params(two=0.20))[0] == []  # a sell-off on inflation news
    params = _params(two=-0.14) | {"yield_move": 0.10}
    assert m.step(AT, [c], params)[0] == [Order(c.market, NO, selloff.STAKE)]


def test_step_needs_the_stock_fall_too():
    c = _contract("KXFED-24SEP-T5.25", 0.50)
    assert m.step(AT, [c], _params(spy=-0.04))[0] == []


def test_step_buys_nothing_without_the_yield():
    c = _contract("KXFED-24SEP-T5.25", 0.50)
    assert m.step(AT, [c], _params(two=None))[0] == []
    assert m.step(AT, [c], {})[0] == []


def test_step_buys_when_the_yield_falls_by_exactly_yield_move():
    c = _contract("KXFED-24SEP-T5.25", 0.50)
    two = [Bar((LAST - timedelta(days=14)).isoformat(), {"value": 4.50}),
           Bar(LAST.isoformat(), {"value": 4.25})]  # fmt: skip
    params = {SIGNALS: {selloff.SIGNAL: _spy(-0.08), m.YIELD: two}, "yield_move": 0.25}
    assert m.step(AT, [c], params)[0] == [Order(c.market, NO, selloff.STAKE)]


def test_step_reads_the_yield_over_lookback_days():
    c = _contract("KXFED-24SEP-T5.25", 0.50)
    spy = [Bar((LAST - timedelta(days=21)).isoformat(), {selloff.FIELD: 500.0}),
           *_spy(-0.08)]  # fmt: skip
    # The yield falls 0.10 over 14 days, too little, and 0.20 over 21 days, enough.
    params = {SIGNALS: {selloff.SIGNAL: spy, m.YIELD: _yield(-0.10)}}
    assert m.step(AT, [c], params)[0] == []
    assert m.step(AT, [c], params | {"lookback": 21})[0] == [Order(c.market, NO, selloff.STAKE)]
