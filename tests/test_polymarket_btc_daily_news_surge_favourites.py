"""Tests for the news-surge favourites of Polymarket's daily Bitcoin markets (draw-1214031032)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_daily_news_surge_favourites as m,
)

HOUR = timedelta(hours=1)
QUARTER = timedelta(minutes=15)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
START = END - timedelta(days=1)
AT = END - 4 * HOUR


def _hour(end: datetime, articles: float, batches: int = 4) -> list[Bar]:
    """The bars of the hour before ``end``, each batch with ``articles`` / 4 articles."""
    return [Bar((end - HOUR + k * QUARTER).isoformat(), {"articles": articles / 4, "words": 1.0})
            for k in range(batches)]  # fmt: skip


def _bars(at: datetime, now: float, past: list[float | None]) -> list[Bar]:
    """GDELT bars with ``now`` articles in the hour before ``at``, and ``past`` weeks before.

    A None in ``past`` is a week with no bars in that hour. Other hours have no bars.
    """
    bars = []
    for k in range(len(past), 0, -1):
        if past[k - 1] is not None:
            bars += _hour(at - k * m.WEEK, past[k - 1])
    return bars + _hour(at, now)


def _contract(price: float, last: datetime, closes: datetime = END) -> Contract:
    """A market whose last trade, at ``last``, was at a yes price of ``price``."""
    trades = (Trade(last - 6 * HOUR, 0.5, 10, True), Trade(last, price, 10, True))
    return Contract("M", "btc-up-or-down-daily", START - HOUR, closes, trades, None, None)


SURGE = _bars(AT, 1500.0, [1000.0] * 8)  # log(1.5) = 0.41 above the median


def _orders(c: Contract, at: datetime = AT, bars: list[Bar] = SURGE, **params: float) -> list:
    orders, state = m.step(at, [c], {**params, SIGNALS: {m.SIGNAL: bars}}, "kept")
    assert state == "kept"
    return orders


def test_news_sums_the_four_batches_of_the_hour_before():
    bars = _hour(AT - HOUR, 100.0) + _hour(AT, 2000.0) + _hour(AT + HOUR, 300.0)
    assert m.news(bars, AT) == 2000.0
    assert m.news(bars, AT - HOUR) == 100.0
    assert m.news(bars, AT + 2 * HOUR) is None
    assert m.news(_hour(AT, 2000.0, batches=3), AT) is None
    assert m.news([], AT) is None


def test_abnormal_is_the_log_ratio_to_the_median_of_the_same_hour():
    bars = _bars(AT, 1500.0, [1000.0, 900.0, 1100.0, 1000.0, 5000.0, 1000.0, 10.0, 1000.0])
    assert m.abnormal(bars, AT, 8, 4) == pytest.approx(math.log(1.5))
    # Only the last ``weeks`` weeks count: here 1000, 900 and 1100, median 1000.
    assert m.abnormal(bars, AT, 3, 3) == pytest.approx(math.log(1.5))
    assert m.abnormal(bars, AT, 2, 2) == pytest.approx(math.log(1500 / 950))


def test_abnormal_needs_the_hour_and_enough_weeks():
    gappy = _bars(AT, 1500.0, [1000.0, None, None, 1000.0, None, 1000.0, None, None])
    assert m.abnormal(gappy, AT, 8, 4) is None
    assert m.abnormal(gappy, AT, 8, 3) == pytest.approx(math.log(1.5))
    zeros = _bars(AT, 1500.0, [0.0, 0.0, 0.0, 0.0, 1000.0, 1000.0, 1000.0, 1000.0])
    assert m.abnormal(zeros, AT, 8, 4) == pytest.approx(math.log(1.5))
    assert m.abnormal(zeros, AT, 8, 5) is None
    assert m.abnormal(_bars(AT, 0.0, [1000.0] * 8), AT, 8, 4) is None
    assert m.abnormal(_bars(AT, 1500.0, [1000.0] * 8)[:-1], AT, 8, 4) is None


def test_buys_the_favourite_only_in_a_surge():
    assert _orders(_contract(0.80, AT - HOUR / 2)) == [Order("M", YES, m.STAKE)]
    calm = _bars(AT, 1100.0, [1000.0] * 8)  # log(1.1) = 0.095, under the surge
    assert _orders(_contract(0.80, AT - HOUR / 2), bars=calm) == []
    assert _orders(_contract(0.80, AT - HOUR / 2), bars=calm, surge=0.09) == [
        Order("M", YES, m.STAKE)
    ]
    assert _orders(_contract(0.80, AT - HOUR / 2), surge=0.5) == []
    assert _orders(_contract(0.80, AT - HOUR / 2), bars=[]) == []
    orders, _ = m.step(AT, [_contract(0.80, AT - HOUR / 2)], {})
    assert orders == []


def test_buys_down_when_up_is_the_longshot_and_nothing_outside_the_band():
    assert _orders(_contract(0.20, AT - HOUR / 2), stake=0.1) == [Order("M", NO, 0.1)]
    assert _orders(_contract(0.70, AT)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.95, AT)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.50, AT)) == []
    assert _orders(_contract(0.97, AT)) == []
    assert _orders(_contract(0.60, AT), low=0.6) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.97, AT), high=0.98) == [Order("M", YES, m.STAKE)]


def test_acts_from_an_hour_after_the_first_noon_to_an_hour_before_the_second():
    for at in (START + HOUR, END - HOUR):
        bars = _bars(at, 1500.0, [1000.0] * 8)
        assert _orders(_contract(0.80, at), at, bars) == [Order("M", YES, m.STAKE)]
    for at in (START, END):
        bars = _bars(at, 1500.0, [1000.0] * 8)
        assert _orders(_contract(0.80, at), at, bars) == []


def test_skips_a_stale_price_no_trades_and_an_unclear_close():
    assert _orders(_contract(0.80, AT - HOUR)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.80, AT - 2 * HOUR)) == []
    assert _orders(_contract(0.80, AT - 2 * HOUR), fresh=2) == [Order("M", YES, m.STAKE)]
    empty = Contract("M", "btc-up-or-down-daily", START, END, (), None, None)
    assert _orders(empty) == []
    early = datetime(2025, 7, 2, 11, tzinfo=UTC)  # before 12:00 UTC, so the date isn't clear
    bars = _bars(early - 2 * HOUR, 1500.0, [1000.0] * 8)
    assert _orders(_contract(0.80, early - 3 * HOUR, closes=early), early - 2 * HOUR, bars) == []


def test_a_skipped_market_doesnt_stop_the_others():
    stale = _contract(0.80, AT - 3 * HOUR)
    outside = _contract(0.80, AT, closes=END + timedelta(days=1))
    middle = _contract(0.50, AT)
    bought = Contract("B", "btc-up-or-down-daily", START, END, _contract(0.80, AT).trades, None,
                      None)  # fmt: skip
    for first in (stale, outside, middle):
        orders, _ = m.step(AT, [first, bought], {SIGNALS: {m.SIGNAL: SURGE}})
        assert orders == [Order("B", YES, m.STAKE)]


def test_step_reads_weeks_and_min_weeks():
    c = _contract(0.80, AT - HOUR / 2)
    recent = _bars(AT, 1500.0, [1000.0, 1000.0] + [2000.0] * 6)  # a surge on 2 weeks only
    assert _orders(c, bars=recent) == []
    assert _orders(c, bars=recent, weeks=2, min_weeks=2) == [Order("M", YES, m.STAKE)]
    gappy = _bars(AT, 1500.0, [1000.0, None, None, 1000.0, None, 1000.0, None, None])
    assert _orders(c, bars=gappy) == []
    assert _orders(c, bars=gappy, min_weeks=3) == [Order("M", YES, m.STAKE)]


def test_reads_the_last_trade_of_several():
    trades = (Trade(AT - 3 * HOUR, 0.5, 10, True), Trade(AT - 2 * HOUR, 0.80, 10, True),
              Trade(AT - HOUR / 2, 0.50, 10, True))  # fmt: skip
    c = Contract("M", "btc-up-or-down-daily", START, END, trades, None, None)
    assert _orders(c) == []
    stale = (Trade(AT - 3 * HOUR, 0.5, 10, True), Trade(AT - HOUR / 2, 0.80, 10, True),
             Trade(AT - 2 * HOUR, 0.80, 10, True))  # fmt: skip
    c = Contract("M", "btc-up-or-down-daily", START, END, stale, None, None)
    assert _orders(c) == []
