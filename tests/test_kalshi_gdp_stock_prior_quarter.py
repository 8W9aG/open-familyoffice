"""Tests for the stock market's prior-quarter side of Kalshi GDP markets (draw-1212113309)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_stock_prior_quarter as m
from open_familyoffice.strategies.kalshi import kalshi_gdp_stock_quarter as family

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2; the prior quarter is Q1


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {family.FIELD: value})


def _index(q1_end: float) -> list[Bar]:
    """Closes: 100 at the end of 2024, ``q1_end`` at the end of Q1 2025, 50 in Q2."""
    return [
        _bar("2024-12-31", 100.0),
        _bar("2025-02-14", 300.0),
        _bar("2025-03-31", q1_end),
        _bar("2025-06-19", 50.0),
    ]


def _params(q1_end: float = 110.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _index(q1_end)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_and_defaults_are_the_familys():
    assert m.SIGNAL is family.SIGNAL
    assert (m.DAYS_TO_CLOSE, m.MOVE, m.LOW, m.HIGH, m.STAKE) == (
        family.DAYS_TO_CLOSE, family.MOVE, family.LOW, family.HIGH, family.STAKE,
    )  # fmt: skip


@pytest.mark.parametrize(
    ("first", "before"),
    [("2025-01-01", "2024-10-01"), ("2025-04-01", "2025-01-01"),
     ("2025-07-01", "2025-04-01"), ("2025-10-01", "2025-07-01")],
)  # fmt: skip
def test_prior_quarter(first, before):
    assert m.prior_quarter(first) == before
    assert family.next_quarter(before) == first


def test_step_buys_yes_after_a_rise_in_the_prior_quarter_not_the_resolved_one():
    # Q1 rose 10%; Q2 so far fell from 110 to 50, which the rule must not read.
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # yes at 40c
        _contract("KXGDP-25JUL30-T3.0", 0.86),  # too dear
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # band bottom, negative threshold
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(110.0), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_after_a_fall_in_the_prior_quarter():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.85)  # no at 15c
    cheap = _contract("KXGDP-25JUL30-T2.5", 0.90)  # no at 10c: too cheap
    assert m.step(AT, [ok, cheap], _params(90.0))[0] == [Order(ok.market, NO, m.STAKE)]


def test_step_skips_small_moves_missing_signals_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(104.0))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: [_bar("2025-03-31", 110.0)]}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))  # exactly 90 days
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params(110.0))[0] == [Order(edge.market, YES, m.STAKE)]


def test_step_buys_at_the_top_of_the_band():
    top = _contract("KXGDP-25JUL30-T2.0", 0.85)  # yes at 85c: band top
    assert m.step(AT, [top], _params(110.0))[0] == [Order(top.market, YES, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)
    assert m.step(AT, [c], _params(110.0, move=0.2))[0] == []
    assert m.step(AT, [c], _params(110.0, days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(110.0, low=0.45))[0] == []
    assert m.step(AT, [c], _params(110.0, high=0.35))[0] == []
    assert m.step(AT, [c], _params(110.0, stake=0.05))[0] == [Order(c.market, YES, 0.05)]
