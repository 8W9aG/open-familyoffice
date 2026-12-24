"""Tests for polymarket-btc-daily-new-wallet-follow: new wallets' large bets, followed."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_new_wallet_follow as rule
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_new_wallet_follow import (
    Newcomers,
    step,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
DAY = timedelta(days=1)
PARAMS = {"burn_in": 0}  # the module's defaults, with no burn-in


def _c(market: str, trades: list[Trade], closes: datetime = T0 + DAY / 2) -> Contract:
    return Contract(market, "S", T0 - DAY, closes, tuple(trades), None, None)


def _t(hours: float, price: float, size: float, yes: bool, wallet: float | None) -> Trade:
    return Trade(T0 - timedelta(hours=hours), price, size, yes, wallet)


def test_newcomers_sum_each_new_wallet_s_dollars_by_side():
    book = Newcomers()
    book.read(
        [
            _c(
                "M",
                [
                    _t(5, 0.40, 1000.0, True, 1.0),  # wallet 1 pays 400 for yes
                    _t(4, 0.40, 500.0, False, 1.0),  # and 300 for no: net +100
                    _t(3, 0.70, 2000.0, False, 2.0),  # wallet 2 pays 600 for no: net -600
                    _t(2, 0.50, 99.0, True, None),  # no wallet: skipped
                ],
            )
        ]
    )
    assert book.nets["M"] == pytest.approx({1.0: 100.0, 2.0: -600.0})
    assert book.first == {1.0: "M", 2.0: "M"} and book.seen == {"M": 4}


def test_a_wallet_is_new_only_in_the_first_market_where_it_was_seen():
    book = Newcomers()
    old = _c("OLD", [_t(30, 0.5, 2000.0, True, 1.0)], closes=T0 - DAY / 2)
    book.read([old])
    book.read([_c("M", [_t(5, 0.5, 2000.0, True, 1.0), _t(4, 0.5, 2000.0, True, 2.0)])])
    assert book.nets == {"M": {2.0: 1000.0}}  # OLD closed, so its sums are dropped


def test_trades_are_read_in_time_order_across_markets_and_only_once():
    book = Newcomers()
    later = _c("A", [_t(1, 0.5, 2000.0, True, 1.0)])
    earlier = _c("B", [_t(9, 0.5, 2000.0, True, 1.0)])
    book.read([later, earlier])  # B's trade came first, so the wallet is new in B
    assert book.first[1.0] == "B" and book.nets == {"B": {1.0: 1000.0}}
    book.read([later, earlier])  # no new trades: nothing doubles
    assert book.nets == {"B": {1.0: 1000.0}}


def test_the_side_counts_only_wallets_at_the_floor_either_way():
    book = Newcomers(nets={"M": {1.0: 499.0, 2.0: -500.0, 3.0: 600.0}})
    assert book.side("M", 500.0) == YES  # 600 - 500; 499 is under the floor
    assert book.side("M", 550.0) == YES
    assert book.side("M", 601.0) is None
    book.nets["M"][4.0] = -100.0  # under the floor: no change
    book.nets["M"][5.0] = -700.0
    assert book.side("M", 500.0) == NO
    book.nets["M"][5.0] = -100.0  # 600 - 500 - 100 under the floor: still yes
    assert book.side("M", 500.0) == YES
    assert Newcomers(nets={"M": {1.0: 500.0, 2.0: -500.0}}).side("M", 500.0) is None
    assert book.side("NONE", 500.0) is None


def test_step_buys_the_side_of_the_large_new_wallets():
    c = _c("M", [_t(5, 0.60, 1000.0, True, 1.0)])  # wallet 1 pays 600 for yes
    orders, book = step(T0, [c], PARAMS)
    assert orders == [Order("M", YES, rule.STAKE)] and isinstance(book, Newcomers)
    no = _c("N", [_t(5, 0.40, 1000.0, False, 2.0)])  # wallet 2 pays 600 for no
    orders, _ = step(T0, [no], {**PARAMS, "stake": 0.1})
    assert orders == [Order("N", NO, 0.1)]


def test_step_waits_out_the_burn_in_from_its_first_decision():
    c = _c("M", [_t(5, 0.60, 1000.0, True, 1.0)])
    orders, book = step(T0 - DAY, [c], {"burn_in": 1})
    assert orders == [] and book.start == T0 - DAY
    orders, book = step(T0 - DAY / 2, [c], {"burn_in": 1}, book)
    assert orders == []
    orders, _ = step(T0, [c], {"burn_in": 1}, book)  # a full day after the first decision
    assert orders == [Order("M", YES, rule.STAKE)]
    orders, _ = step(T0, [c], {}, None)  # the default burn-in: a first decision buys nothing
    assert orders == []


def test_step_skips_markets_far_from_close_without_trades_or_out_of_band():
    big = [_t(5, 0.60, 1000.0, True, 1.0)]
    far = _c("FAR", big, closes=T0 + DAY + timedelta(seconds=1))
    assert step(T0, [far], PARAMS)[0] == []
    edge = _c("EDGE", big, closes=T0 + DAY)  # exactly a day away: in
    assert step(T0, [edge], PARAMS)[0] == [Order("EDGE", YES, rule.STAKE)]
    assert step(T0, [_c("EMPTY", [])], PARAMS)[0] == []
    dear = _c("DEAR", [_t(5, 0.96, 1000.0, True, 1.0)])  # yes last traded above 95c
    assert step(T0, [dear], PARAMS)[0] == []
    at_high = _c("HIGH", [_t(5, 0.95, 1000.0, True, 1.0)])
    assert step(T0, [at_high], PARAMS)[0] == [Order("HIGH", YES, rule.STAKE)]
    cheap = _c("CHEAP", [_t(5, 0.60, 1000.0, True, 1.0), _t(4, 0.04, 1.0, False, 9.0)])
    assert step(T0, [cheap], PARAMS)[0] == []  # yes last traded at 4c, under 5c
    at_low = _c("LOW", [_t(5, 0.60, 1000.0, True, 1.0), _t(4, 0.05, 1.0, False, 9.0)])
    assert step(T0, [at_low], PARAMS)[0] == [Order("LOW", YES, rule.STAKE)]
    small = _c("SMALL", [_t(5, 0.60, 100.0, True, 1.0)])  # 60 dollars: under the floor
    assert step(T0, [small], PARAMS)[0] == []
    assert step(T0, [small], {**PARAMS, "min_dollars": 50})[0] == [Order("SMALL", YES, rule.STAKE)]


def test_a_tie_in_time_goes_to_the_market_named_first():
    book = Newcomers()
    same = [_t(3, 0.5, 2000.0, True, 1.0), _t(3, 0.5, 10.0, True, 2.0)]
    book.read([_c("B", same), _c("A", same)])  # equal times: sorted by market, never by trade
    assert book.first == {1.0: "A", 2.0: "A"}
    assert book.nets == {"A": {1.0: 1000.0, 2.0: 5.0}}


def test_a_trade_with_no_wallet_doesn_t_stop_the_read():
    book = Newcomers()
    book.read([_c("M", [_t(5, 0.5, 9.0, True, None), _t(4, 0.5, 2000.0, False, 1.0)])])
    assert book.nets == {"M": {1.0: -1000.0}}


def test_the_side_counts_a_wallet_at_the_floor_and_any_total_above_0():
    assert Newcomers(nets={"M": {1.0: 500.0}}).side("M", 500.0) == YES
    assert Newcomers(nets={"M": {1.0: 500.5, 2.0: -500.0}}).side("M", 500.0) == YES


def test_step_reads_the_window_and_band_from_its_parameters():
    big = [_t(5, 0.60, 1000.0, True, 1.0)]
    far = _c("FAR", big, closes=T0 + 2 * DAY)
    assert step(T0, [far], {**PARAMS, "days_to_close": 2})[0] == [Order("FAR", YES, rule.STAKE)]
    mid = _c("MID", big)  # yes last traded at 60c, no at 40c
    assert step(T0, [mid], {**PARAMS, "low": 0.5})[0] == [Order("MID", YES, rule.STAKE)]
    assert step(T0, [mid], {**PARAMS, "low": 0.61})[0] == []
    assert step(T0, [mid], {**PARAMS, "high": 0.59})[0] == []


def test_step_goes_on_past_a_market_that_it_skips():
    empty = _c("EMPTY", [])
    big = _c("M", [_t(5, 0.60, 1000.0, True, 1.0)])
    assert step(T0, [empty, big], PARAMS)[0] == [Order("M", YES, rule.STAKE)]
