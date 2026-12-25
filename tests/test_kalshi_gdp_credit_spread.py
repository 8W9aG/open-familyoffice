"""Tests for the high-yield credit-spread lead on Kalshi GDP markets (draw-1207161600)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_gdp_credit_spread as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
CLOSES = AT + timedelta(days=45)  # inside the default 90-day quarterly window


def _bar(day: datetime, value: float) -> Bar:
    return Bar(day.isoformat(), {"value": value, "known": 0.0})


def _spreads(moved: float, days: int = 28) -> list[Bar]:
    """High-yield OAS at 4.0 ``days`` days before the last bar, and 4.0 + ``moved`` at the end."""
    last = AT - timedelta(days=1)
    return [_bar(last - timedelta(days=days), 4.0), _bar(last, 4.0 + moved)]


def _params(moved: float = 0.60, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _spreads(moved)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "BAMLH0A0HYM2")
    assert m.DAYS_TO_CLOSE == 90
    assert m.LOOKBACK == 28
    assert m.MOVE == 0.50
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


def test_side_of_inverts_credit_spread_moves_and_skips_small_ones():
    assert m.side_of(0.50, 0.50) == NO
    assert m.side_of(-0.50, 0.50) == YES
    assert m.side_of(0.499, 0.50) is None
    assert m.side_of(-0.499, 0.50) is None
    assert m.side_of(None, 0.50) is None


def test_step_buys_no_after_spread_widening_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # no at 60c
        _contract("KXGDP-25JUL30-T3.0", 0.14),  # no at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.15),  # no at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.85),  # no at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T4.0", 0.86),  # no at 14c: too cheap
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(0.60), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", NO, m.STAKE),
        Order("KXGDP-25JUL30-T3.5", NO, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", NO, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_yes_after_spread_tightening():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.15)  # yes at 15c: exact band bottom
    dear = _contract("KXGDP-25JUL30-T2.5", 0.90)  # yes at 90c: too dear
    assert m.step(AT, [ok, dear], _params(-0.60))[0] == [Order(ok.market, YES, m.STAKE)]
    # Asymmetric band proves YES uses price rather than 1 - price (NO).
    mid = _contract("KXGDP-25JUL30-T3.0", 0.40)  # yes 40c in [15c, 50c], no 60c outside
    assert m.step(AT, [mid], _params(-0.60, high=0.50))[0] == [Order(mid.market, YES, m.STAKE)]


def test_step_skips_small_moves_missing_signals_and_far_contracts():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(0.49))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: []}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params(0.60))[0] == [Order(edge.market, NO, m.STAKE)]


def test_step_honours_all_parameter_overrides():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # no at 60c
    assert m.step(AT, [c], _params(0.60, move=0.70))[0] == []
    assert m.step(AT, [c], _params(0.60, lookback=40))[0] == []
    assert m.step(AT, [c], _params(0.60, days_to_close=44))[0] == []
    assert m.step(AT, [c], _params(0.60, low=0.65))[0] == []
    assert m.step(AT, [c], _params(0.60, high=0.55))[0] == []
    assert m.step(AT, [c], _params(0.60, stake=0.05))[0] == [Order(c.market, NO, 0.05)]
