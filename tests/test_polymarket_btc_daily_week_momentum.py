"""Tests for Polymarket's daily Bitcoin markets after a week's move in Bitcoin (draw-1209115242)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_week_momentum as m

DAY = timedelta(days=1)
AT = datetime(2025, 7, 2, tzinfo=UTC)  # the decision, at 00:00 UTC
CLOSES = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York on the same day


def _bars(change: float, at: datetime = AT, count: int = 8) -> list[Bar]:
    """Daily closes at 100 up to the last, which is ``change`` above them in logs."""
    closes = [100.0] * (count - 1) + [100.0 * math.exp(change)]
    return [Bar((at - (count - k) * DAY).isoformat(), {"Close": c}) for k, c in enumerate(closes)]


def _contract(price: float | None, closes: datetime = CLOSES, market: str = "M") -> Contract:
    trades = () if price is None else (Trade(AT - DAY, 0.5, 5, True),
                                       Trade(AT - DAY / 2, price, 5, True))  # fmt: skip
    return Contract(market, "btc-up-or-down-daily", CLOSES - DAY, closes, trades, None, None)


def _orders(contracts: list[Contract], bars: list[Bar], **params: float) -> list[Order]:
    orders, state = m.step(AT, contracts, {**params, SIGNALS: {m.SIGNAL: bars}}, "kept")
    assert state == "kept"
    return orders


def test_week_return_is_the_log_change_from_the_close_a_lookback_before_the_last():
    assert m.week_return(_bars(0.06), AT, 7) == pytest.approx(0.06)
    # A longer history: only the close 7 days before the last counts.
    bars = [Bar((AT - 9 * DAY).isoformat(), {"Close": 1.0}), *_bars(-0.02)]
    assert m.week_return(bars, AT, 7) == pytest.approx(-0.02)
    assert m.week_return(_bars(0.06, count=4), AT, 3) == pytest.approx(0.06)


def test_week_return_is_unknown_without_the_last_or_the_first_close():
    bars = _bars(0.06)
    assert m.week_return(bars[1:], AT, 7) is None  # no close 7 days before the last
    assert m.week_return(bars[:-1], AT, 7) is None  # yesterday's close isn't known
    assert m.week_return([], AT, 7) is None


def test_direction_needs_a_move_of_at_least_the_threshold():
    assert m.direction(0.05, 0.05) == YES
    assert m.direction(-0.05, 0.05) == NO
    assert m.direction(0.049, 0.05) is None
    assert m.direction(-0.049, 0.05) is None


def test_step_buys_the_side_of_the_move_in_the_band():
    assert _orders([_contract(0.55)], _bars(0.06)) == [Order("M", YES, m.STAKE)]
    # After a fall, it buys Down, whose price is 1 less the Up price.
    assert _orders([_contract(0.55)], _bars(-0.06)) == [Order("M", NO, m.STAKE)]
    assert _orders([_contract(0.30)], _bars(0.06)) == [Order("M", YES, m.STAKE)]
    assert _orders([_contract(0.70)], _bars(0.06)) == [Order("M", YES, m.STAKE)]
    assert _orders([_contract(0.29)], _bars(0.06)) == []
    assert _orders([_contract(0.71)], _bars(0.06)) == []
    assert _orders([_contract(0.75)], _bars(-0.06)) == []  # Down at 25c is below the band


def test_step_skips_other_days_and_markets_with_no_trade_and_goes_on():
    later = _contract(0.5, CLOSES + DAY, "LATER")
    empty = _contract(None, market="EMPTY")
    today = _contract(0.5, market="TODAY")
    assert _orders([later, empty, today], _bars(0.06)) == [Order("TODAY", YES, m.STAKE)]


def test_step_buys_nothing_after_a_small_move_or_with_no_signal():
    assert _orders([_contract(0.5)], _bars(0.04)) == []
    assert _orders([_contract(0.5)], _bars(0.06)[1:]) == []
    orders, state = m.step(AT, [_contract(0.5)], {}, None)
    assert (orders, state) == ([], None)


def test_step_reads_its_parameters():
    params = {"lookback": 3, "move": 0.02, "low": 0.6, "high": 0.65, "stake": 0.1}
    assert _orders([_contract(0.62)], _bars(0.03, count=4), **params) == [Order("M", YES, 0.1)]
    assert _orders([_contract(0.55)], _bars(0.03, count=4), **params) == []
    assert _orders([_contract(0.62)], _bars(0.01, count=4), **params) == []
    assert _orders([_contract(0.62)], _bars(0.03, count=4)) == []  # lookback 7 needs 8 closes


def test_step_reads_the_high_of_the_band():
    assert _orders([_contract(0.68)], _bars(0.06)) == [Order("M", YES, m.STAKE)]
    assert _orders([_contract(0.68)], _bars(0.06), high=0.65) == []


def test_step_reads_the_last_trade():
    old = _contract(0.5)
    c = Contract("M", old.series, old.opened, old.closes,
                 (*old.trades, Trade(AT - DAY / 4, 0.9, 5, True)), None, None)  # fmt: skip
    assert _orders([c], _bars(0.06)) == []  # the last trade, at 90c, is above the band
