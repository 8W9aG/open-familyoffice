"""Tests for the weekend favourites that have held, of Polymarket's daily Bitcoin markets."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_weekend_settled_favourites as m,
)

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 5, 16, tzinfo=UTC)  # noon in New York on a Saturday, in summer time
START = END - timedelta(days=1)
SATURDAY = datetime(2025, 7, 5, tzinfo=UTC)


def _contract(
    price: float, last: datetime, closes: datetime = END, before: float | None = None
) -> Contract:
    """A market whose last trade, at ``last``, was at a yes price of ``price``.

    Its trade 6 hours before was at ``before``, or at ``price`` when ``before`` is None.
    """
    earlier = price if before is None else before
    trades = (Trade(last - 6 * HOUR, earlier, 10, True), Trade(last, price, 10, True))
    return Contract("M", "btc-up-or-down-daily", START - HOUR, closes, trades, None, None)


def _orders(c: Contract, at: datetime, **params: float) -> list[Order]:
    orders, state = m.step(at, [c], params, "kept")
    assert state == "kept"
    return orders


def test_buys_on_weekend_mornings_only():
    for at in (SATURDAY, SATURDAY + 12 * HOUR):
        assert _orders(_contract(0.80, at - HOUR / 2), at) == [Order("M", YES, m.STAKE)], at
    for at in (START + HOUR, END - 3 * HOUR, END - HOUR):
        assert _orders(_contract(0.80, at - HOUR / 2), at) == [], at
    # Sunday's market opens at Saturday's noon, and is read from the hour after it.
    sunday = END + timedelta(days=1)
    for at, bought in ((END, False), (END + HOUR, True)):
        c = _contract(0.80, at - HOUR / 2, closes=sunday)
        assert _orders(c, at) == ([Order("M", YES, m.STAKE)] if bought else []), at
    at = END - 3 * HOUR
    assert _orders(_contract(0.80, at - HOUR / 2), at, before=3) == [Order("M", YES, m.STAKE)]


def test_buys_nothing_before_the_first_weekday():
    friday_end = END - timedelta(days=1)
    at = SATURDAY - timedelta(days=1)  # Friday 00:00 UTC
    c = Contract("M", "btc-up-or-down-daily", START - timedelta(days=1), friday_end,
                 _contract(0.80, at - HOUR / 2).trades, None, None)  # fmt: skip
    assert _orders(c, at) == []
    assert _orders(c, at, from_weekday=4) == [Order("M", YES, m.STAKE)]
    sunday = SATURDAY + timedelta(days=1)
    c = Contract("M", "btc-up-or-down-daily", START + timedelta(days=1), END + timedelta(days=1),
                 _contract(0.80, sunday - HOUR / 2).trades, None, None)  # fmt: skip
    assert _orders(c, sunday) == [Order("M", YES, m.STAKE)]
    assert _orders(c, sunday, from_weekday=7) == []


def test_buys_down_when_up_is_the_longshot_and_nothing_outside_the_band():
    at = SATURDAY + 2 * HOUR
    assert _orders(_contract(0.20, at - HOUR / 2), at, stake=0.2) == [Order("M", NO, 0.2)]
    assert _orders(_contract(0.70, at), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.95, at), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.50, at), at) == []
    assert _orders(_contract(0.97, at), at) == []
    assert _orders(_contract(0.03, at), at) == []
    assert _orders(_contract(0.60, at), at, low=0.6) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.97, at), at, high=0.98) == [Order("M", YES, m.STAKE)]


def test_skips_a_stale_price_no_trades_and_an_unclear_close():
    at = SATURDAY + 2 * HOUR
    assert _orders(_contract(0.80, at - HOUR), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.80, at - 2 * HOUR), at) == []
    assert _orders(_contract(0.80, at - 2 * HOUR), at, fresh=2) == [Order("M", YES, m.STAKE)]
    empty = Contract("M", "btc-up-or-down-daily", START, END, (), None, None)
    assert _orders(empty, at) == []
    early = datetime(2025, 7, 5, 11, tzinfo=UTC)  # before 12:00 UTC, so the date isn't clear
    assert _orders(_contract(0.80, at - HOUR / 2, closes=early), at) == []


def test_a_skipped_market_doesnt_stop_the_others():
    at = SATURDAY + 2 * HOUR
    stale = _contract(0.80, at - 3 * HOUR)
    later = _contract(0.80, at, closes=END + timedelta(days=1))
    middle = _contract(0.50, at)
    bought = Contract("B", "btc-up-or-down-daily", START, END, _contract(0.80, at).trades, None,
                      None)  # fmt: skip
    for first in (stale, later, middle):
        orders, _ = m.step(at, [first, bought], {})
        assert orders == [Order("B", YES, m.STAKE)]


def test_reads_the_last_trade_of_several():
    at = SATURDAY + 2 * HOUR
    old = (Trade(at - 3 * HOUR, 0.5, 10, True), Trade(at - 2 * HOUR, 0.80, 10, True),
           Trade(at - HOUR / 2, 0.50, 10, True))  # fmt: skip
    c = Contract("M", "btc-up-or-down-daily", START, END, old, None, None)
    assert _orders(c, at) == []
    stale = (Trade(at - 3 * HOUR, 0.80, 10, True), Trade(at - HOUR / 2, 0.80, 10, True),
             Trade(at - 3 * HOUR, 0.80, 10, True))  # fmt: skip
    c = Contract("M", "btc-up-or-down-daily", START, END, stale, None, None)
    assert _orders(c, at) == []


def test_buys_only_a_side_that_was_the_favourite_hours_before():
    at = SATURDAY + 6 * HOUR
    # The trade 6.5 hours before is the last at or before 3 hours before the decision.
    assert _orders(_contract(0.80, at - HOUR / 2, before=0.50), at) == []
    assert _orders(_contract(0.80, at - HOUR / 2, before=0.20), at) == []
    assert _orders(_contract(0.80, at - HOUR / 2, before=0.97), at) == []
    assert _orders(_contract(0.80, at - HOUR / 2, before=0.72), at) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.20, at - HOUR / 2, before=0.25), at) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(0.20, at - HOUR / 2, before=0.75), at) == []
    # With settled=7, no trade is at or before 7 hours before the decision.
    assert _orders(_contract(0.80, at - HOUR / 2), at, settled=7) == []
    assert _orders(_contract(0.80, at - HOUR / 2, before=0.50), at, settled=0.25) == [
        Order("M", YES, m.STAKE)
    ]


def test_reads_the_last_trade_at_or_before_the_settled_time():
    at = SATURDAY + 6 * HOUR
    prices = ((5 * HOUR, 0.50), (3 * HOUR, 0.80), (2 * HOUR, 0.50), (HOUR / 2, 0.80))
    trades = tuple(Trade(at - ago, price, 10, True) for ago, price in prices)
    c = Contract("M", "btc-up-or-down-daily", START, END, trades, None, None)
    assert _orders(c, at) == [Order("M", YES, m.STAKE)]
    assert _orders(c, at, settled=4) == []
    assert _orders(c, at, settled=1.5) == []
    assert _orders(c, at, settled=2.5) == [Order("M", YES, m.STAKE)]


def test_reads_the_price_now_from_the_last_trade_not_a_middle_one():
    at = SATURDAY + 6 * HOUR
    prices = ((4 * HOUR, 0.80), (2 * HOUR, 0.50), (HOUR / 2, 0.80))
    trades = tuple(Trade(at - ago, price, 10, True) for ago, price in prices)
    c = Contract("M", "btc-up-or-down-daily", START, END, trades, None, None)
    assert _orders(c, at) == [Order("M", YES, m.STAKE)]
