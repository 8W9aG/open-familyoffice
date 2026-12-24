"""Tests for the Kalshi large-taker follow strategy's daily choice (draw-1203162624)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_large_taker_follow as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _trade(days_ago: float, price: float, size: float, yes_taker: bool) -> Trade:
    return Trade(AT - timedelta(days=days_ago), price, size, yes_taker)


def _contract(market: str, trades: list[Trade], closes_in: float = 10) -> Contract:
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def test_notional_prices_the_side_the_taker_bought():
    assert k.notional(_trade(0.5, 0.25, 100, True)) == 25.0
    assert k.notional(_trade(0.5, 0.25, 100, False)) == 75.0


def test_large_side_adds_only_the_large_trades_of_each_side():
    # 2,000 yes contracts at 50c and 1,000 no contracts at 50c: both large, yes is larger.
    assert k.large_side([_trade(0.5, 0.5, 2000, True), _trade(0.5, 0.5, 2000, False),
                         _trade(0.5, 0.5, 2001, True)], 1000) == YES  # fmt: skip
    assert k.large_side([_trade(0.5, 0.5, 2000, True), _trade(0.5, 0.5, 2001, False)], 1000) == NO
    # Each side adds all of its large trades: two of $1,000 outweigh one of $1,500.
    two_yes = [_trade(0.5, 0.5, 2000, True), _trade(0.5, 0.5, 2000, True)]
    assert k.large_side([*two_yes, _trade(0.5, 0.5, 3000, False)], 1000) == YES
    two_no = [_trade(0.5, 0.5, 2000, False), _trade(0.5, 0.5, 2000, False)]
    assert k.large_side([*two_no, _trade(0.5, 0.5, 3000, True)], 1000) == NO
    # Many small yes trades don't outweigh one large no trade.
    small = [_trade(0.5, 0.5, 1998, True)] * 10
    assert k.large_side([*small, _trade(0.5, 0.5, 2000, False)], 1000) == NO
    # A trade at exactly the threshold is large; one a cent under is not.
    assert k.large_side([_trade(0.5, 0.5, 2000, True)], 1000) == YES
    assert k.large_side([_trade(0.5, 0.5, 1999, True)], 1000) is None
    # A no taker's notional is read at the no price.
    assert k.large_side([_trade(0.5, 0.2, 1250, False)], 1000) == NO
    assert k.large_side([_trade(0.5, 0.2, 1250, True)], 1000) is None


def test_large_side_is_none_on_a_tie_or_no_trade():
    assert k.large_side([_trade(0.5, 0.5, 2000, True), _trade(0.5, 0.5, 2000, False)], 1000) is None
    assert k.large_side([], 1000) is None


def test_step_reads_only_the_lookback_and_markets_near_their_close():
    big_yes = [_trade(0.5, 0.5, 4000, True)]
    open_ = [
        _contract("NONE", []),  # a skipped market doesn't end the day's choice
        _contract("SMALL-FIRST", [_trade(0.5, 0.5, 100, True)]),  # no signal doesn't end it
        _contract("FOLLOW-YES", big_yes),
        _contract("FOLLOW-NO", [_trade(0.5, 0.4, 4000, False)], closes_in=30),
        _contract("FAR", big_yes, closes_in=31),
        _contract("OLD", [_trade(2, 0.5, 4000, True), _trade(0.5, 0.5, 1, True)]),
        _contract("EDGE", [_trade(1, 0.5, 4000, True)]),  # exactly a lookback ago: not read
        _contract("SMALL", [_trade(0.5, 0.5, 100, True)]),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [Order("FOLLOW-YES", YES, k.STAKE), Order("FOLLOW-NO", NO, k.STAKE)]
    assert state == "kept"


def test_step_reads_the_bought_sides_last_price_in_the_band():
    def last(price: float, yes: bool = True) -> Contract:
        return _contract("M", [_trade(0.5, 0.5, 4000, yes), _trade(0.1, price, 1, True)])

    assert k.step(AT, [last(0.15)], {})[0] == [Order("M", YES, k.STAKE)]
    assert k.step(AT, [last(0.85)], {})[0] == [Order("M", YES, k.STAKE)]
    assert k.step(AT, [last(0.14)], {})[0] == []
    assert k.step(AT, [last(0.86)], {})[0] == []
    # For no, the band is read at the no price: a yes price of 0.9 is a no price of 0.1.
    assert k.step(AT, [last(0.9, yes=False)], {})[0] == []
    assert k.step(AT, [last(0.8, yes=False)], {})[0] == [Order("M", NO, k.STAKE)]
    # The price is rounded to the cent before the band is read.
    assert k.step(AT, [last(0.8549)], {})[0] == [Order("M", YES, k.STAKE)]
    # A band that isn't symmetric reads the yes price for yes, not the no price.
    assert k.step(AT, [last(0.3)], {"low": 0.2, "high": 0.5})[0] == [Order("M", YES, k.STAKE)]


def test_step_reads_its_parameters():
    params = {"days_to_close": 5, "lookback": 3, "large": 50, "low": 0.4, "high": 0.6,
              "stake": 0.05}  # fmt: skip
    assert k.step(AT, [_contract("FAR", [_trade(1, 0.5, 200, True)])], params)[0] == []
    near = _contract("NEAR", [_trade(2.5, 0.5, 200, True)], closes_in=4)
    assert k.step(AT, [near], params)[0] == [Order("NEAR", YES, 0.05)]
    older = _contract("OLDER", [_trade(4, 0.5, 200, True)], closes_in=4)
    assert k.step(AT, [older], params)[0] == []
    small = _contract("SMALL", [_trade(1, 0.5, 99, True)], closes_in=4)
    assert k.step(AT, [small], params)[0] == []
    dear = _contract("DEAR", [_trade(1, 0.65, 200, True)], closes_in=4)
    assert k.step(AT, [dear], params)[0] == []
    cheap = _contract("CHEAP", [_trade(1, 0.35, 200, True)], closes_in=4)
    assert k.step(AT, [cheap], params)[0] == []
