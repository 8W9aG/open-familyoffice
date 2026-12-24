"""Tests for the Kalshi CPI rule that reads the 5-year breakeven (draw-1219193848)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_two_year_yield as lead
from open_familyoffice.strategies.kalshi.cpi import kalshi_cpi_breakeven_lead as k

AT = datetime(2025, 3, 10, tzinfo=UTC)
MARKET = "KXCPI-25FEB-T0.3"


def _breakevens(moved: float, days: int = 28) -> list[Bar]:
    last = AT - timedelta(days=1)
    return [Bar((last - timedelta(days=days)).isoformat(), {"value": 2.4}),
            Bar(last.isoformat(), {"value": 2.4 + moved})]  # fmt: skip


def _contract(*prices: float, closes_in: float = 4) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(MARKET, "KXCPI", AT - timedelta(days=30),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def test_step_reads_the_breakeven_and_not_the_two_year_yield():
    open_ = [_contract(0.5)]
    orders, state = k.step(AT, open_, {SIGNALS: {k.SIGNAL: _breakevens(0.12)}}, "kept")
    assert orders == [Order(MARKET, YES, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, {SIGNALS: {k.SIGNAL: _breakevens(-0.12)}})[0] == [
        Order(MARKET, NO, 0.05)
    ]
    assert k.step(AT, open_, {SIGNALS: {k.SIGNAL: _breakevens(0.08)}})[0] == []
    assert k.step(AT, open_, {SIGNALS: {lead.SIGNAL: _breakevens(0.12)}})[0] == []
    assert k.step(AT, open_, {})[0] == []


def test_step_passes_its_parameters_on():
    open_ = [_contract(0.10, closes_in=20)]
    given = {SIGNALS: {k.SIGNAL: _breakevens(0.06, days=10)}, "days_to_close": 21,
             "lookback": 10, "move": 0.05, "low": 0.05, "high": 0.2, "stake": 0.01}  # fmt: skip
    assert k.step(AT, open_, given)[0] == [Order(MARKET, YES, 0.01)]
    assert k.step(AT, open_, {**given, "move": 0.07})[0] == []
