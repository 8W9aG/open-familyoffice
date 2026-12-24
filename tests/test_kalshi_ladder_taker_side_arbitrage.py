"""Tests for the Kalshi ladder taker-side arbitrage strategy's daily orders (draw-1224120752)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_ladder_taker_side_arbitrage as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
PARAMS = {"days_to_close": 92, "fresh": 3, "gap": 0.05, "stake": 0.02}


def _contract(market: str, *trades: tuple[float, float, bool], days: float = 30) -> Contract:
    """A contract with ``(days before AT, yes price, yes taker)`` trades, in time order."""
    made = tuple(Trade(AT - timedelta(days=d), p, 10, yes) for d, p, yes in trades)
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=days),
                    made, None, None)  # fmt: skip


def _quote(level: float, ask: float | None, bid: float | None) -> k.Quote:
    return k.Quote(level, f"T{level}", ask, bid)


def test_sided_reads_the_last_trade_of_that_taker():
    c = _contract("CPI-T0.2", (2.5, 0.10, True), (2, 0.40, True), (1, 0.30, False))
    oldest = AT - timedelta(days=3)
    assert k.sided(c, True, oldest) == 0.40
    assert k.sided(c, False, oldest) == 0.30


@pytest.mark.parametrize(("age", "price"), [(3, 0.40), (3.01, None)])
def test_sided_counts_a_trade_at_the_oldest_time_but_none_before(age, price):
    c = _contract("CPI-T0.2", (age, 0.40, True), (1, 0.30, False))
    assert k.sided(c, True, AT - timedelta(days=3)) == price


def test_sided_is_none_with_no_trade_of_that_taker():
    c = _contract("CPI-T0.2", (1, 0.30, False))
    assert k.sided(c, True, AT - timedelta(days=3)) is None


def test_pairs_compare_the_lower_ask_with_the_higher_bid():
    assert k.pairs([_quote(0.2, 0.40, 0.10), _quote(0.3, 0.90, 0.45)], 0.05) == [("T0.2", "T0.3")]
    # The lower bid and the higher ask cross, but no taker of this pair could pay them.
    assert k.pairs([_quote(0.2, 0.40, 0.10), _quote(0.3, 0.90, 0.44)], 0.05) == []


def test_pairs_need_both_sides_and_two_thresholds():
    assert k.pairs([_quote(0.2, None, 0.10), _quote(0.3, 0.90, 0.99)], 0.05) == []
    assert k.pairs([_quote(0.2, 0.01, 0.10), _quote(0.3, 0.90, None)], 0.05) == []
    # A lone threshold whose own bid is above its ask is no pair.
    assert k.pairs([_quote(0.2, 0.10, 0.90)], 0.05) == []


def test_pairs_take_the_largest_gap_first_and_use_each_market_once():
    ladder = [
        _quote(0.1, 0.30, None),
        _quote(0.2, 0.20, 0.50),
        _quote(0.3, 0.35, 0.60),
        _quote(0.4, None, 0.45),
    ]
    assert k.pairs(ladder, 0.05) == [("T0.2", "T0.3"), ("T0.1", "T0.4")]


def test_step_buys_yes_on_the_lower_and_no_on_the_higher():
    open_ = [
        _contract("CPI-T0.3", (2, 0.55, False), (1, 0.70, True)),
        _contract("CPI-T0.2", (2, 0.40, True), (1, 0.20, False)),
        _contract("CPI-OTHER", (1, 0.01, True)),  # no threshold in its id
    ]
    orders, state = k.step(AT, open_, PARAMS, "kept")
    assert orders == [Order("CPI-T0.2", YES, 0.02), Order("CPI-T0.3", NO, 0.02)]
    assert state == "kept"


def test_step_ignores_a_gap_that_is_only_the_spreads():
    # The last trades, 0.40 and 0.55, are a 15c gap, but on the wrong side of each book.
    open_ = [_contract("CPI-T0.2", (1, 0.40, False)), _contract("CPI-T0.3", (1, 0.55, True))]
    assert k.step(AT, open_, PARAMS) == ([], None)


@pytest.mark.parametrize(("days", "count"), [(92, 2), (92.5, 0)])
def test_step_trades_only_ladders_that_close_in_the_window(days, count):
    open_ = [
        _contract("CPI-T0.2", (1, 0.40, True), days=days),
        _contract("CPI-T0.3", (1, 0.55, False), days=days),
    ]
    assert len(k.step(AT, open_, PARAMS)[0]) == count


def test_step_does_not_pair_two_ladders():
    open_ = [
        _contract("A-T0.2", (1, 0.40, True), days=30),
        _contract("B-T0.3", (1, 0.55, False), days=60),
    ]
    assert k.step(AT, open_, PARAMS) == ([], None)


def test_step_orders_a_pair_in_each_ladder():
    open_ = [
        _contract(f"{name}-T{level}", trade, days=days)
        for name, days in (("A", 30), ("B", 60))
        for level, trade in ((0.2, (1, 0.40, True)), (0.3, (1, 0.55, False)))
    ]
    assert k.step(AT, open_, PARAMS)[0] == [
        Order("A-T0.2", YES, 0.02),
        Order("A-T0.3", NO, 0.02),
        Order("B-T0.2", YES, 0.02),
        Order("B-T0.3", NO, 0.02),
    ]
