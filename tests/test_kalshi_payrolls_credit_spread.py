"""Tests for the Kalshi payrolls rule that reads high-yield credit spreads (draw-1222012728)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.payrolls import kalshi_payrolls_credit_spread as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T150000"


def _spreads(*pairs: tuple[int, float]) -> list[Bar]:
    return [Bar((AT - timedelta(days=days)).isoformat(), {"value": value}) for days, value in pairs]


def _moved(moved: float, days: int = 28) -> list[Bar]:
    """Two spread bars separated by ``days``, changing by ``moved`` points."""
    return _spreads((days + 1, 3.50), (1, round(3.50 + moved, 4)))


def _contract(market: str = MARKET, *prices: float, closes_in: float = 5) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=20),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.SIGNAL: bars}, **more}


def test_step_buys_no_on_widening_and_yes_on_tightening():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_moved(0.25)), "kept")
    assert orders == [Order(MARKET, NO, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_moved(-0.25)))[0] == [Order(MARKET, YES, 0.05)]
    assert k.step(AT, open_, _params(_moved(0.24)))[0] == []
    assert k.step(AT, open_, _params(_moved(-0.24)))[0] == []
    assert k.step(AT, open_, _params(_moved(0.25, days=27)))[0] == []
    assert k.step(AT, open_, {})[0] == []
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []


def test_step_reads_the_band_on_the_side_it_buys():
    prices = {"A": 0.14, "B": 0.15, "C": 0.85, "D": 0.86}  # no costs 1 less the yes price
    open_ = [_contract(f"KXPAYROLLS-25FEB-{name}", price) for name, price in prices.items()]
    orders, _ = k.step(AT, open_, _params(_moved(0.25)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    orders, _ = k.step(AT, open_, _params(_moved(-0.25)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    # An asymmetric band distinguishes yes_price from 1 - yes_price on the yes side.
    asym = [_contract(MARKET, 0.20)]
    assert k.step(AT, asym, _params(_moved(-0.25), low=0.10, high=0.30))[0] == [
        Order(MARKET, YES, 0.05)
    ]
    assert k.step(AT, asym, _params(_moved(0.25), low=0.10, high=0.30))[0] == []


def test_step_skips_untraded_and_far_markets():
    open_ = [
        _contract(MARKET),  # no trade
        _contract("KXPAYROLLS-25FEB-T1", 0.5, closes_in=8),
        _contract("KXPAYROLLS-25FEB-T2", 0.5, closes_in=7),
    ]
    orders, _ = k.step(AT, open_, _params(_moved(0.25)))
    assert orders == [Order("KXPAYROLLS-25FEB-T2", NO, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.90, closes_in=10)]
    bars = _moved(0.125, days=14)
    given = {
        "days_to_close": 10,
        "lookback": 14,
        "move": 0.125,
        "low": 0.05,
        "high": 0.20,
        "stake": 0.02,
    }
    assert k.step(AT, open_, _params(bars, **given))[0] == [Order(MARKET, NO, 0.02)]
    for name, value in {
        "days_to_close": 9,
        "lookback": 15,
        "move": 0.13,
        "low": 0.11,
        "high": 0.09,
    }.items():
        assert k.step(AT, open_, _params(bars, **{**given, name: value}))[0] == []
