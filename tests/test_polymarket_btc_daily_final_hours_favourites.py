"""Tests for the final-hours favourites of Polymarket's daily Bitcoin markets (draw-1210125548)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_daily_final_hours_favourites as m,
)

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
START = END - timedelta(days=1)


def _contract(price: float, last: datetime, closes: datetime = END) -> Contract:
    """A market whose last trade, at ``last``, was at a yes price of ``price``."""
    trades = (Trade(last - 6 * HOUR, 0.5, 10, True), Trade(last - 5 * HOUR, 0.5, 10, True),
              Trade(last, price, 10, True))  # fmt: skip
    return Contract("M", "btc-up-or-down-daily", START - HOUR, closes, trades, None, None)


def _orders(c: Contract, at: datetime, **params: float) -> list[Order]:
    orders, state = m.step(at, [c], params, "kept")
    assert state == "kept"
    return orders


def test_buys_the_favourite_in_the_last_hours_only():
    for k in (3, 2, 1):
        at = END - k * HOUR
        assert _orders(_contract(0.80, at - HOUR / 2), at) == [Order("M", YES, m.STAKE)]
    for k in (4, 0):
        at = END - k * HOUR
        assert _orders(_contract(0.80, at - HOUR / 2), at) == []
    at = END - 4 * HOUR
    assert _orders(_contract(0.80, at - HOUR / 2), at, hours=4) == [Order("M", YES, m.STAKE)]


def test_buys_down_when_up_is_the_longshot_and_nothing_outside_the_band():
    at = END - 2 * HOUR
    assert _orders(_contract(0.20, at - HOUR / 2), at, stake=0.1) == [Order("M", NO, 0.1)]
    assert _orders(_contract(0.70, at), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.95, at), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.50, at), at) == []
    assert _orders(_contract(0.97, at), at) == []
    assert _orders(_contract(0.03, at), at) == []
    assert _orders(_contract(0.60, at), at, low=0.6) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.97, at), at, high=0.98) == [Order("M", YES, m.STAKE)]


def test_skips_a_stale_price_no_trades_and_an_unclear_close():
    at = END - 2 * HOUR
    assert _orders(_contract(0.80, at - HOUR), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.80, at - 2 * HOUR), at) == []
    assert _orders(_contract(0.80, at - 2 * HOUR), at, fresh=2) == [Order("M", YES, m.STAKE)]
    empty = Contract("M", "btc-up-or-down-daily", START, END, (), None, None)
    assert _orders(empty, at) == []
    early = datetime(2025, 7, 2, 11, tzinfo=UTC)  # before 12:00 UTC, so the date isn't clear
    assert _orders(_contract(0.80, early - 3 * HOUR, closes=early), early - 2 * HOUR) == []


def test_a_skipped_market_doesnt_stop_the_others():
    at = END - 2 * HOUR
    stale = _contract(0.80, at - 3 * HOUR)
    outside = _contract(0.80, at, closes=END + timedelta(days=1))
    middle = _contract(0.50, at)
    bought = Contract("B", "btc-up-or-down-daily", START, END, _contract(0.80, at).trades, None,
                      None)  # fmt: skip
    for first in (stale, outside, middle):
        orders, _ = m.step(at, [first, bought], {})
        assert orders == [Order("B", YES, m.STAKE)]


def test_reads_the_last_trade_of_several():
    at = END - 2 * HOUR
    old = (Trade(at - 3 * HOUR, 0.5, 10, True), Trade(at - 2 * HOUR, 0.80, 10, True),
           Trade(at - HOUR / 2, 0.50, 10, True))  # fmt: skip
    c = Contract("M", "btc-up-or-down-daily", START, END, old, None, None)
    assert _orders(c, at) == []
    stale = (Trade(at - 3 * HOUR, 0.80, 10, True), Trade(at - HOUR / 2, 0.80, 10, True),
             Trade(at - 3 * HOUR, 0.80, 10, True))  # fmt: skip
    c = Contract("M", "btc-up-or-down-daily", START, END, stale, None, None)
    assert _orders(c, at) == []
