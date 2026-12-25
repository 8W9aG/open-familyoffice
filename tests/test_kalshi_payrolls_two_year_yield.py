"""Tests for the Kalshi payrolls rule that reads the 2-year Treasury yield (draw-1212154958)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_two_year_yield as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T150000"


def _yields(moved: float, days: int = 28) -> list[Bar]:
    last = AT - timedelta(days=1)
    return [Bar((last - timedelta(days=days)).isoformat(), {"value": 4.0}),
            Bar(last.isoformat(), {"value": 4.0 + moved})]  # fmt: skip


def _contract(market: str = MARKET, *prices: float, closes_in: float = 4) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.SIGNAL: bars}, **more}


def test_step_buys_yes_after_a_rise_and_no_after_a_fall():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_yields(0.12)), "kept")
    assert orders == [Order(MARKET, YES, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_yields(-0.12)))[0] == [Order(MARKET, NO, 0.05)]
    assert k.step(AT, open_, _params(_yields(0.08)))[0] == []
    assert k.step(AT, open_, _params(_yields(-0.08)))[0] == []
    assert k.step(AT, open_, _params(_yields(0.12, days=20)))[0] == []  # no value 28 days old
    assert k.step(AT, open_, {})[0] == []
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []


def test_step_reads_the_band_on_the_side_it_buys():
    prices = {"A": 0.86, "B": 0.85, "C": 0.15, "D": 0.14}  # no costs 1 less the yes price
    open_ = [_contract(f"KXPAYROLLS-25FEB-{n}", p) for n, p in prices.items()]
    orders, _ = k.step(AT, open_, _params(_yields(-0.12)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    edges = [_contract("KXPAYROLLS-25FEB-L", 0.15), _contract("KXPAYROLLS-25FEB-H", 0.85)]
    orders, _ = k.step(AT, edges, _params(_yields(0.12)))  # yes at exactly each edge
    assert [o.market[-1] for o in orders] == ["L", "H"]


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),  # no trade
        _contract("KXPAYROLLS-25FEB-T1", 0.5, closes_in=8),
        _contract("KXPAYROLLS-25FEB-T2", 0.5, closes_in=7),
    ]
    orders, _ = k.step(AT, open_, _params(_yields(0.12)))
    assert orders == [Order("KXPAYROLLS-25FEB-T2", YES, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.10, closes_in=20)]
    bars = _yields(0.06, days=10)
    given = {"days_to_close": 21, "lookback": 10, "move": 0.05, "low": 0.05, "high": 0.2,
             "stake": 0.01}  # fmt: skip
    assert k.step(AT, open_, _params(bars, **given))[0] == [Order(MARKET, YES, 0.01)]
    for name, value in {"days_to_close": 19, "lookback": 11, "move": 0.07, "low": 0.11,
                        "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, _params(bars, **{**given, name: value}))[0] == []
