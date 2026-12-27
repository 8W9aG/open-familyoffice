"""Tests for the bet on the side that a stock move and its link to yields imply."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_stock_move_yield_regime as m

AT = datetime(2025, 4, 10, tzinfo=UTC)
CLOSES = AT + timedelta(days=30)  # inside the window of 60 days
DAYS = 80  # the days of history, more than the 63 changes of the default window


def _signals(moved: float, sign: int, days: int = DAYS) -> dict:
    """SPY that moves by ``moved`` over its last 14 days, and a yield tied to it by ``sign``.

    SPY also alternates by 1% a day, so that both series change every day. The yield's change
    is ``sign`` times SPY's log change. The last day is even, as is the day 14 days before, so
    the alternation adds nothing to the 14-day move.
    """
    logs = [0.01 * (i % 2) + (moved * (14 - i) / 14 if i < 14 else 0.0) for i in range(days)][::-1]
    times = [AT - timedelta(days=i + 1) for i in range(days)][::-1]
    stocks = [Bar(t.replace(hour=21).isoformat(), {"Close": 500 * math.exp(x)})
              for t, x in zip(times, logs, strict=True)]  # fmt: skip
    yields = [Bar(t.isoformat(), {"value": 4.0 + sign * x})
              for t, x in zip(times, logs, strict=True)]  # fmt: skip
    return {m.STOCKS: stocks, m.YIELD: yields}


def _params(moved: float = -0.08, sign: int = 1, **extra: float) -> dict:
    return {SIGNALS: _signals(moved, sign), **extra}


def _contract(market: str, price: float, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None)


def _series(stocks: list[float], yields: list[float | None]) -> tuple[list[Bar], list[Bar]]:
    """Daily bars of both series from the same day; a None yield leaves that day out."""
    times = [(AT + timedelta(days=i)).isoformat() for i in range(len(stocks))]
    return ([Bar(t, {"Close": s}) for t, s in zip(times, stocks, strict=True)],
            [Bar(t, {"value": y}) for t, y in zip(times, yields, strict=True)
             if y is not None])  # fmt: skip


def test_link_is_the_correlation_of_log_changes_with_yield_changes():
    e = math.exp
    stocks, yields = _series([e(0), e(1), e(1), e(3)], [0.0, 1.0, 3.0, 4.0])
    # Changes of 1, 0, 2 in stocks and 1, 2, 1 in the yield.
    assert m.link(stocks, yields, 3) == pytest.approx(-math.sqrt(3) / 2)


def test_link_reads_only_the_last_window_of_changes():
    e = math.exp
    stocks, yields = _series([e(0), e(5), e(6), e(6), e(8)], [9.0, 0.0, 1.0, 3.0, 4.0])
    assert m.link(stocks, yields, 3) == pytest.approx(-math.sqrt(3) / 2)
    assert m.link(stocks, yields, 4) != pytest.approx(-math.sqrt(3) / 2)


def test_link_joins_the_days_that_both_have():
    e = math.exp
    stocks, yields = _series([e(0), e(1), e(9), e(1), e(3)], [0.0, 1.0, None, 3.0, 4.0])
    assert m.link(stocks, yields, 3) == pytest.approx(-math.sqrt(3) / 2)
    assert m.link(stocks, yields, 4) is None  # only three changes in common


def test_link_is_unknown_without_enough_days_or_any_change():
    stocks, yields = _series([1.0, 2.0, 3.0], [1.0, 2.0, 1.0])
    assert m.link(stocks, yields, 2) is not None
    assert m.link(stocks, yields, 3) is None
    assert m.link(None, yields, 2) is None
    assert m.link(stocks, None, 2) is None
    assert m.link(*_series([1.0, 2.0, 3.0], [1.0, 1.0, 1.0]), 2) is None


@pytest.mark.parametrize(
    ("moved", "sign", "side"),
    [(-0.08, 1, NO), (0.08, 1, YES), (-0.08, -1, YES), (0.08, -1, NO)],
)
def test_implied_side_joins_the_move_with_the_sign_of_the_link(moved, sign, side):
    assert m.implied_side(_params(moved, sign)) == side


def test_implied_side_needs_the_least_move_either_way():
    for moved in (-0.049, 0.049):
        assert m.implied_side(_params(moved)) is None
    for moved in (-0.051, 0.051):
        assert m.implied_side(_params(moved)) is not None
    exact = abs(m.log_change(_signals(0.06, 1)[m.STOCKS], 14))
    assert m.implied_side(_params(0.06, move=exact)) == YES


def test_implied_side_is_none_when_a_series_is_missing_or_the_link_is_zero():
    signals = _signals(-0.08, 1)
    assert m.implied_side({}) is None
    assert m.implied_side({SIGNALS: {m.YIELD: signals[m.YIELD]}}) is None
    assert m.implied_side({SIGNALS: {m.STOCKS: signals[m.STOCKS]}}) is None
    e = math.exp
    stocks, yields = _series([e(0), e(1), e(0), e(1), e(0)], [0.0, 1.0, 2.0, 1.0, 0.0])
    zero = {SIGNALS: {m.STOCKS: stocks, m.YIELD: yields}, "window": 4, "lookback": 1}
    assert m.link(stocks, yields, 4) == 0
    assert m.implied_side(zero) is None


def test_implied_side_reads_its_parameters():
    assert m.implied_side(_params(move=0.1)) is None
    assert m.implied_side(_params(lookback=DAYS)) is None  # no bar that old
    assert m.implied_side(_params(window=DAYS)) is None  # one change too few
    assert m.implied_side({SIGNALS: _signals(-0.08, 1, 64)}) == NO  # 63 changes
    assert m.implied_side({SIGNALS: _signals(-0.08, 1, 63)}) is None


def test_step_buys_the_implied_side_of_the_threshold_in_doubt():
    doubt = _contract("KXFED-25MAY-T4.25", 0.55)
    sure = _contract("KXFED-25MAY-T4.50", 0.05)
    orders, state = m.step(AT, [doubt, sure], _params(), "kept")
    assert (orders, state) == ([Order(doubt.market, NO, m.STAKE)], "kept")
    assert m.step(AT, [doubt, sure], _params(sign=-1))[0] == [Order(doubt.market, YES, m.STAKE)]
    assert m.step(AT, [doubt], {}, "kept") == ([], "kept")


def test_step_keeps_the_side_inside_the_band_rounded_to_the_cent():
    def bought(price: float, sign: int) -> bool:
        return bool(m.step(AT, [_contract("X-T4.25", price)], _params(sign=sign))[0])

    assert bought(0.85, 1) and bought(0.1451, 1)  # no at 15c, and at 85.49c
    assert not bought(0.86, 1) and not bought(0.14, 1)
    assert bought(0.15, -1) and bought(0.8549, -1)
    assert not bought(0.14, -1) and not bought(0.86, -1)


def test_step_reads_its_parameters():
    c = _contract("KXFED-25MAY-T4.25", 0.30)  # no at 70c
    assert m.step(AT, [c], _params(low=0.75))[0] == []
    assert m.step(AT, [c], _params(high=0.65))[0] == []
    assert m.step(AT, [c], _params(days_to_close=20))[0] == []
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, NO, 0.02)]
    near = _contract("KXFED-25JUN-T4.25", 0.50, AT + timedelta(days=60))
    far = _contract("KXFED-25JUL-T4.25", 0.50, AT + timedelta(days=61))
    assert m.step(AT, [near, far], _params())[0] == [Order(near.market, NO, m.STAKE)]
