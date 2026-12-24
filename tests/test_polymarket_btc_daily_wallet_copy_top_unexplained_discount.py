"""Tests for the copy of the most skilled Polymarket wallets at a discount not from Bitcoin."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import (
    NO,
    SETTLED,
    SIGNALS,
    YES,
    Contract,
    Order,
    Trade,
)
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket.polymarket_btc_daily_fair_value import SIGNAL
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_wallet_copy_top_unexplained_discount as m,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)
SETTLED_ = {"S0": 1.0, "S1": 0.0}
PARAMS = {"min_markets": 2, "top": 1, "window": 1, "low": 0.05, "high": 0.95, "stake": 0.1}


def _at(hours: float) -> datetime:
    return T0 + hours * HOUR


def _bars(closes: dict[int, float]) -> list[Bar]:
    """Hourly bars, each with its start's hour after T0 and its close."""
    return [Bar(_at(h).isoformat(), {"Close": c}) for h, c in closes.items()]


def _now(closes: dict[int, float]) -> dict:
    return PARAMS | {SETTLED: SETTLED_, SIGNALS: {SIGNAL: _bars(closes)}}


def _c(market: str, trades: list[Trade]) -> Contract:
    return Contract(market, "S", T0, _at(48), tuple(trades), None, None)


def _book():
    """Two settled markets, both won by wallet 1."""
    old = [
        _c(f"S{k}", [Trade(_at(k), 0.5, 10.0, payout == 1.0, 1.0)])
        for k, payout in enumerate(SETTLED_.values())
    ]
    return m.step(_at(1.5), old, PARAMS)[1]


# Wallet 1 pays 30c for yes in UP and 75c for no in DOWN. Each side then falls by 5c.
UP = _c("UP", [Trade(_at(9.4), 0.3, 10.0, True, 1.0), Trade(_at(9.6), 0.25, 5.0, False, 9.0)])
DOWN = _c("DOWN", [Trade(_at(9.4), 0.25, 10.0, False, 1.0), Trade(_at(9.6), 0.3, 5.0, True, 9.0)])
BUY_UP, BUY_DOWN = Order("UP", YES, 0.1), Order("DOWN", NO, 0.1)


@pytest.mark.parametrize(("close", "orders"), [
    (100.5, [BUY_UP]), (100.0, [BUY_UP, BUY_DOWN]), (99.5, [BUY_DOWN]),
])  # fmt: skip
def test_it_buys_a_fallen_side_only_when_bitcoin_did_not_move_against_it(close, orders):
    found, book = m.step(_at(10), [UP, DOWN], _now({8: 100.0, 9: close}), _book())
    assert found == orders
    assert book.ranked == {1.0}


def test_a_side_with_no_discount_is_not_bought_when_bitcoin_agrees():
    level = _c("L", [Trade(_at(9.4), 0.3, 10.0, True, 1.0)])
    assert m.step(_at(10), [level], _now({8: 100.0, 9: 101.0}), _book())[0] == []


@pytest.mark.parametrize("closes", [{}, {8: 100.0}, {9: 101.0}, {7: 100.0, 9: 101.0}])
def test_it_buys_nothing_without_both_closes_and_keeps_the_book(closes):
    book = _book()
    assert m.step(_at(10), [UP], _now(closes), book) == ([], book)
    assert book.seen["UP"] == 2


def test_with_no_signals_it_buys_nothing():
    assert m.step(_at(10), [UP], PARAMS | {SETTLED: SETTLED_}, _book())[0] == []


def test_the_move_is_over_the_window():
    bars = _bars({6: 90.0, 7: 100.0, 8: 103.0, 9: 101.0})
    assert m.move(bars, _at(10), HOUR) == -2.0
    assert m.move(bars, _at(10), 2 * HOUR) == 1.0
    assert m.move(bars, _at(10), 4 * HOUR) is None


def test_the_step_reads_the_window_from_the_parameters():
    closes = _now({7: 100.0, 8: 103.0, 9: 101.0})
    assert m.step(_at(10), [UP], closes, _book())[0] == []
    assert m.step(_at(10), [UP], closes | {"window": 2}, _book())[0] == [BUY_UP]
