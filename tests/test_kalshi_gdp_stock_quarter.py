"""Tests for the stock market's side of Kalshi GDP markets (draw-1210090726)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_stock_quarter as m

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2, inside 90 days of AT


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {m.FIELD: value})


def _index(end: float) -> list[Bar]:
    """Closes: 90 and 100 before Q2 2025, 101 then ``end`` in it, 500 in Q3."""
    return [
        _bar("2025-03-28", 90.0),
        _bar("2025-03-31", 100.0),
        _bar("2025-04-01", 101.0),
        _bar("2025-06-19", end),
        _bar("2025-07-01", 500.0),
    ]


def _params(end: float = 110.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _index(end)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("yahoo-finance", "SPY")
    assert m.FIELD == "Close"
    assert m.DAYS_TO_CLOSE == 90
    assert m.MOVE == 0.05
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


@pytest.mark.parametrize(
    ("first", "after"),
    [("2025-01-01", "2025-04-01"), ("2025-04-01", "2025-07-01"),
     ("2025-07-01", "2025-10-01"), ("2025-10-01", "2026-01-01")],
)  # fmt: skip
def test_next_quarter(first, after):
    assert m.next_quarter(first) == after


def test_quarter_move_runs_from_the_last_close_before_to_the_newest_in_the_quarter():
    assert m.quarter_move(_index(110.0), "2025-04-01") == pytest.approx(math.log(1.1))
    # Q1 2025: from 2024's last close (none here) is unknown.
    assert m.quarter_move(_index(110.0), "2025-01-01") is None
    # Q3 2025: 500 against the 110 of 2025-06-19.
    assert m.quarter_move(_index(110.0), "2025-07-01") == pytest.approx(math.log(500 / 110))


def test_quarter_move_needs_a_close_in_the_quarter_and_one_before():
    assert m.quarter_move(None, "2025-04-01") is None
    assert m.quarter_move([], "2025-04-01") is None
    assert m.quarter_move([_bar("2025-03-31", 100.0)], "2025-04-01") is None
    assert m.quarter_move([_bar("2025-04-01", 100.0)], "2025-04-01") is None


def test_side_of():
    assert m.side_of(None, 0.05) is None
    assert m.side_of(0.05, 0.05) == YES
    assert m.side_of(-0.05, 0.05) == NO
    assert m.side_of(0.0499, 0.05) is None
    assert m.side_of(-0.0499, 0.05) is None


def test_step_buys_yes_after_a_rise_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # yes at 40c
        _contract("KXGDP-25JUL30-T3.0", 0.86),  # yes at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.85),  # yes at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # yes at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T4.0", 0.14),  # yes at 14c: too cheap
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(110.0), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-T3.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_after_a_fall():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.85)  # no at 15c: band bottom
    cheap = _contract("KXGDP-25JUL30-T2.5", 0.90)  # no at 10c: too cheap
    assert m.step(AT, [ok, cheap], _params(90.0))[0] == [Order(ok.market, NO, m.STAKE)]


def test_step_reads_each_markets_own_quarter():
    # A market closing in October 2025 resolves on Q3: 500 against Q2's last close of 102.
    # A market closing in July 2025 resolves on Q2: 102 against 100, too small a move.
    q3 = _contract("KXGDP-25OCT30-T2.0", 0.50, datetime(2025, 10, 30, tzinfo=UTC))
    q2 = _contract("KXGDP-25JUL30-T2.0", 0.50)
    params = _params(102.0, days_to_close=140)
    assert m.step(AT, [q3, q2], params)[0] == [Order(q3.market, YES, m.STAKE)]


def test_step_skips_small_moves_missing_signals_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(104.0))[0] == []
    assert m.step(AT, [c], _params(96.0))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params(110.0))[0] == [Order(edge.market, YES, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # yes at 40c
    assert m.step(AT, [c], _params(110.0, move=0.2))[0] == []
    assert m.step(AT, [c], _params(110.0, days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(110.0, low=0.45))[0] == []
    assert m.step(AT, [c], _params(110.0, high=0.35))[0] == []
    assert m.step(AT, [c], _params(110.0, stake=0.05))[0] == [Order(c.market, YES, 0.05)]
