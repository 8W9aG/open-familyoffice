"""Tests for the maker's copy of the most skilled wallets in Polymarket's daily Bitcoin markets."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_daily_wallet_copy_top_maker as m,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)
PARAMS = {"min_markets": 2, "top": 1, "window": 1, "low": 0.05, "high": 0.95, "stake": 0.1}
SETTLED_ = {"S0": 1.0, "S1": 0.0}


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


def test_it_bids_for_the_best_wallets_side_at_its_last_price():
    params = PARAMS | {SETTLED: SETTLED_}
    # Wallet 1 buys yes at 30c, then another wallet buys no at yes 25c: yes last at 25c.
    yes = _c("Y", [Trade(_at(9.4), 0.3, 10.0, True, 1.0), Trade(_at(9.6), 0.25, 5.0, False, 9.0)])
    # Wallet 1 buys no at yes 25c, so no last traded at 75c.
    no = _c("N", [Trade(_at(9.5), 0.25, 10.0, False, 1.0)])
    orders, book = m.step(_at(10), [yes, no, _c("E", [])], params, _book())
    assert book.ranked == {1.0}
    assert orders == [Order("Y", YES, 0.1, limit=0.25), Order("N", NO, 0.1, limit=0.75)]


def test_it_bids_for_nothing_that_the_best_wallets_did_not_buy():
    params = PARAMS | {SETTLED: SETTLED_}
    worst = _c("W", [Trade(_at(9.5), 0.3, 10.0, True, 2.0)])  # the losing wallet buys yes
    assert m.step(_at(10), [worst], params, _book())[0] == []
