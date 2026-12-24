"""Tests for the copy of the most skilled Polymarket wallets at a price below theirs."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_wallet_copy_top_discount as m,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)
SETTLED_ = {"S0": 1.0, "S1": 0.0}
PARAMS = {"min_markets": 2, "top": 1, "window": 1, "low": 0.05, "high": 0.95, "stake": 0.1}
NOW = PARAMS | {SETTLED: SETTLED_}


def _at(hours: float) -> datetime:
    return T0 + hours * HOUR


def _c(market: str, trades: list[Trade]) -> Contract:
    return Contract(market, "S", T0, _at(48), tuple(trades), None, None)


def _book():
    """Two settled markets: wallet 1 won both, and wallet 2 lost both."""
    old = []
    for k, payout in enumerate(SETTLED_.values()):
        yes = payout == 1.0
        old.append(_c(f"S{k}", [
            Trade(_at(k), 0.5, 10.0, yes, 1.0), Trade(_at(k + 0.1), 0.4, 10.0, yes, 1.0),
            Trade(_at(k), 0.5, 10.0, not yes, 2.0), Trade(_at(k + 0.1), 0.6, 10.0, not yes, 2.0),
        ]))  # fmt: skip
    return m.step(_at(1.5), old, PARAMS)[1]


def _fell(market: str, last: float) -> Contract:
    """Wallet 1 buys yes at 30c, then another wallet trades at ``last``."""
    return _c(market, [Trade(_at(9.4), 0.3, 10.0, True, 1.0),
                       Trade(_at(9.6), last, 5.0, False, 9.0)])  # fmt: skip


def test_it_buys_the_best_wallets_side_only_at_the_discount_or_more():
    contracts = [_fell("DEEP", 0.2), _fell("EXACT", 0.28), _fell("NEAR", 0.281), _fell("UP", 0.4)]
    orders, book = m.step(_at(10), contracts, NOW, _book())
    assert book.ranked == {1.0}
    assert orders == [Order("DEEP", YES, 0.1), Order("EXACT", YES, 0.1)]


def test_it_reads_the_last_trade_and_not_an_earlier_one():
    # Yes falls to 20c and comes back to 30c by the decision, so there is no discount.
    back = _c("B", [Trade(_at(9.4), 0.3, 10.0, True, 1.0), Trade(_at(9.5), 0.2, 5.0, False, 9.0),
                    Trade(_at(9.6), 0.3, 5.0, True, 9.0)])  # fmt: skip
    assert m.step(_at(10), [back], NOW, _book())[0] == []


def test_a_fall_short_of_the_discount_by_a_float_error_still_counts():
    # The fall is 2c less 4e-10 dollars, which rounds to 2c at 9 decimals.
    near = _fell("E", 0.28 + 4e-10)
    assert m.step(_at(10), [near], NOW, _book())[0] == [Order("E", YES, 0.1)]


def test_the_discount_is_a_parameter():
    contracts = [_fell("DEEP", 0.2), _fell("EXACT", 0.28)]
    orders, _ = m.step(_at(10), contracts, NOW | {"discount": 0.05}, _book())
    assert [o.market for o in orders] == ["DEEP"]


def test_it_compares_the_no_price_when_the_wallets_bought_no():
    # Wallet 1 buys no at 75c. No falls to 70c in one market, and rises to 80c in the other.
    fell = _c("F", [Trade(_at(9.4), 0.25, 10.0, False, 1.0), Trade(_at(9.6), 0.3, 5.0, True, 9.0)])
    rose = _c("R", [Trade(_at(9.4), 0.25, 10.0, False, 1.0), Trade(_at(9.6), 0.2, 5.0, True, 9.0)])
    assert m.step(_at(10), [fell, rose], NOW, _book())[0] == [Order("F", NO, 0.1)]


def test_the_price_ignores_trades_before_the_window():
    # Wallet 1 paid 60c before the window and 30c in it, so 29.5c is no discount of 2c.
    old = _c("O", [Trade(_at(8.9), 0.6, 10.0, True, 1.0), Trade(_at(9.4), 0.3, 10.0, True, 1.0),
                   Trade(_at(9.6), 0.295, 5.0, False, 9.0)])  # fmt: skip
    assert m.step(_at(10), [old], NOW, _book())[0] == []


def test_the_paid_price_is_weighted_by_contracts_and_reads_one_side_of_the_wallets():
    c = _c("P", [
        Trade(_at(1), 0.9, 10.0, True, 1.0),  # at the start of the window: not after it
        Trade(_at(2), 0.2, 30.0, True, 1.0), Trade(_at(3), 0.6, 10.0, True, 2.0),
        Trade(_at(4), 0.7, 5.0, False, 1.0),  # the other side
        Trade(_at(5), 0.8, 50.0, True, 9.0), Trade(_at(6), 0.8, 50.0, True),  # not followed
    ])  # fmt: skip
    wallets = frozenset({1.0, 2.0})
    assert m.paid_price(c, YES, wallets, _at(1)) == pytest.approx(0.3)
    assert m.paid_price(c, NO, wallets, _at(1)) == pytest.approx(0.3)
    assert m.paid_price(c, YES, wallets, _at(3)) is None
