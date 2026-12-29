"""Tests for the volume-surge favourites of Polymarket's daily Bitcoin markets (draw-1229134641)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket.daily import (
    polymarket_btc_daily_volume_surge_favourites as m,
)

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # a Wednesday, at noon in New York in summer time
AT = END - 6 * HOUR
ANY_DAY = {"from_weekday": 0, "stake": 0.05}


def _bar(end: datetime, volume: float) -> Bar:
    """The bar of the hour before ``end``."""
    return Bar((end - HOUR).isoformat(), {"Close": 100.0, "Volume": volume})


def _bars(at: datetime, now: float, past: list[float | None]) -> list[Bar]:
    """Bars with ``now`` in the hour before ``at``, and ``past`` 1, 2, … weeks before.

    A None in ``past`` is a week with no bar in that hour. Other hours have no bars.
    """
    weeks = range(len(past), 0, -1)
    old = [_bar(at - k * m.WEEK, v) for k in weeks if (v := past[k - 1]) is not None]
    return [*old, _bar(at, now)]


def _contract(price: float, before: float) -> Contract:
    """A market whose last trade is at ``price``, and at ``before`` four hours before ``AT``."""
    trades = (Trade(AT - 4 * HOUR, before, 10, True), Trade(AT - HOUR / 2, price, 10, True))
    start = END - timedelta(days=2)
    return Contract("M", "btc-up-or-down-daily", start, END, trades, None, None)


def _orders(c: Contract, bars: list[Bar], **params: float) -> list[Order]:
    signals = {SIGNALS: {m.SIGNAL: bars}}
    orders, state = m.step(AT, [c], {**ANY_DAY, **params, **signals}, "kept")
    assert state == "kept"
    return orders


def test_volume_is_the_bar_that_starts_an_hour_before():
    bars = [_bar(AT - HOUR, 10.0), _bar(AT, 20.0), _bar(AT + HOUR, 30.0)]
    assert m.volume(bars, AT) == 20.0
    assert m.volume(bars, AT - HOUR) == 10.0
    assert m.volume(bars, AT + 2 * HOUR) is None  # after the last bar
    assert m.volume([bars[0], bars[2]], AT) is None  # a gap between two bars
    assert m.volume([], AT) is None


def test_abnormal_is_the_log_ratio_to_the_median_of_the_same_hour():
    bars = _bars(AT, 30.0, [10.0, 20.0, 12.0, 14.0, 99.0, 16.0, 1.0, 18.0])
    assert m.abnormal(bars, AT, 8, 4) == pytest.approx(math.log(30 / 15))
    assert m.abnormal(bars, AT, 3, 3) == pytest.approx(math.log(30 / 12))  # the last 3 weeks only


def test_abnormal_needs_a_volume_now_and_enough_weeks():
    gappy = _bars(AT, 30.0, [10.0, None, 0.0, 10.0, None, 10.0, None, None])
    assert m.abnormal(gappy, AT, 8, 3) == pytest.approx(math.log(3))
    assert m.abnormal(gappy, AT, 8, 4) is None
    assert m.abnormal(_bars(AT, 0.0, [10.0] * 8), AT, 8, 4) is None
    assert m.abnormal(_bars(AT, 30.0, [10.0] * 8)[:-1], AT, 8, 4) is None


def test_buys_the_settled_favourite_only_in_a_surge():
    c = _contract(0.80, 0.75)
    assert _orders(c, _bars(AT, 21.0, [10.0] * 8)) == [Order("M", YES, 0.05)]
    assert _orders(c, _bars(AT, 19.0, [10.0] * 8)) == []
    assert _orders(c, _bars(AT, 19.0, [10.0] * 8), surge=1.5) == [Order("M", YES, 0.05)]
    assert _orders(c, []) == []
    assert m.step(AT, [c], ANY_DAY) == ([], None)  # no signals at all


def test_a_surge_at_the_threshold_counts():
    assert _orders(_contract(0.80, 0.75), _bars(AT, 2.0, [1.0] * 8)) == [Order("M", YES, 0.05)]


def test_the_side_must_have_been_the_favourite_before_the_surge():
    surge = _bars(AT, 30.0, [10.0] * 8)
    assert _orders(_contract(0.20, 0.25), surge) == [Order("M", NO, 0.05)]
    assert _orders(_contract(0.80, 0.55), surge) == []
    assert _orders(_contract(0.80, 0.55), surge, settled=0.25) == [Order("M", YES, 0.05)]


def test_step_reads_weeks_and_min_weeks():
    c = _contract(0.80, 0.75)
    recent = _bars(AT, 30.0, [10.0, 10.0] + [20.0] * 6)  # a surge against 2 weeks only
    assert _orders(c, recent) == []
    assert _orders(c, recent, weeks=2, min_weeks=2) == [Order("M", YES, 0.05)]
    gappy = _bars(AT, 30.0, [10.0, None, None, 10.0, None, 10.0, None, None])
    assert _orders(c, gappy) == []
    assert _orders(c, gappy, min_weeks=3) == [Order("M", YES, 0.05)]
