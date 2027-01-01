"""Tests for polymarket_btc_daily_wallet_copy_top_consensus (#5141)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.wallet_book import Book
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_wallet_copy_top_consensus as m,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)


def _at(hours: float) -> datetime:
    return T0 + hours * HOUR


def _c(market: str, trades: list[Trade]) -> Contract:
    return Contract(market, "S", T0, _at(48), tuple(trades), None, None)


def _seeded_book() -> tuple[Book, dict[str, float]]:
    """Build a book with four settled markets: wallets 1-4 have t > 0 and wallet 5 has t < 0."""
    # Each of wallets 1..4 wins 3 of 4 settled markets with low variance (t > 0, below 3.0).
    # Wallet 5 loses 3 of 4 settled markets (t < 0), so skill_rank excludes it.
    settled: dict[str, float] = {}
    contracts: list[Contract] = []
    outcomes = [1.0, 1.0, 1.0, 0.0]
    for i, payout in enumerate(outcomes):
        name = f"S{i}"
        settled[name] = payout
        trades = [
            Trade(_at(i), 0.50, 10.0, True, 1.0),
            Trade(_at(i), 0.50, 10.0, True, 2.0),
            Trade(_at(i), 0.50, 10.0, True, 3.0),
            Trade(_at(i), 0.50, 10.0, True, 4.0),
            Trade(_at(i), 0.50, 10.0, False, 5.0),
        ]
        contracts.append(_c(name, trades))
    _, book = m.step(_at(5), contracts, {"min_markets": 4, "top": 20, SETTLED: {}})
    return book, settled


def test_default_consensus_requires_three_top_wallets_within_24_hours():
    book, settled = _seeded_book()
    base_params = {"min_markets": 4, "top": 20, SETTLED: settled}

    # Only two top wallets bought YES: below default agree=3, so no order.
    two_only = _c(
        "M_TWO",
        [
            Trade(_at(20), 0.55, 10.0, True, 1.0),
            Trade(_at(21), 0.55, 10.0, True, 2.0),
        ],
    )
    orders, book = m.step(_at(30), [two_only], base_params, book)
    assert orders == []

    # Three top wallets bought YES within the 24-hour window (hours 7, 20, 29 at hour 30):
    # hour 7 is 23 hours before hour 30, so it is inside the 24-hour default window.
    three_in_24h = _c(
        "M_YES",
        [
            Trade(_at(7), 0.55, 10.0, True, 1.0),
            Trade(_at(20), 0.55, 10.0, True, 2.0),
            Trade(_at(29), 0.55, 10.0, True, 3.0),
        ],
    )
    orders, book = m.step(_at(30), [three_in_24h], base_params, book)
    assert orders == [Order("M_YES", YES, 0.05)]

    # Trade at hour 6 is exactly 24 hours old at hour 30, so it drops out of the 24-hour window.
    stale = _c(
        "M_STALE",
        [
            Trade(_at(6), 0.55, 10.0, True, 1.0),
            Trade(_at(20), 0.55, 10.0, True, 2.0),
            Trade(_at(29), 0.55, 10.0, True, 3.0),
        ],
    )
    orders, book = m.step(_at(30), [stale], base_params, book)
    assert orders == []


def test_disagreement_blocks_order_and_unranked_wallet_is_ignored():
    book, settled = _seeded_book()
    base_params = {"min_markets": 4, "top": 20, SETTLED: settled}

    # Three top wallets buy YES, but fourth top wallet buys NO: unanimity fails.
    split = _c(
        "M_SPLIT",
        [
            Trade(_at(20), 0.50, 10.0, True, 1.0),
            Trade(_at(21), 0.50, 10.0, True, 2.0),
            Trade(_at(22), 0.50, 10.0, True, 3.0),
            Trade(_at(23), 0.50, 10.0, False, 4.0),
        ],
    )
    orders, book = m.step(_at(30), [split], base_params, book)
    assert orders == []

    # Three top wallets buy NO; negative-skill wallet 5 buys YES and is ignored.
    no_consensus = _c(
        "M_NO",
        [
            Trade(_at(20), 0.45, 10.0, False, 1.0),
            Trade(_at(21), 0.45, 10.0, False, 2.0),
            Trade(_at(22), 0.45, 10.0, False, 3.0),
            Trade(_at(23), 0.45, 10.0, True, 5.0),
        ],
    )
    orders, book = m.step(_at(30), [no_consensus], base_params, book)
    assert orders == [Order("M_NO", NO, 0.05)]


def test_params_override_defaults_and_empty_open_returns_no_orders():
    book, settled = _seeded_book()

    # Empty open list returns no orders and keeps state.
    orders, book = m.step(_at(30), [], {"min_markets": 4, "top": 20, SETTLED: settled}, book)
    assert orders == []

    # Explicit agree=2 and window=2 override the defaults (3 and 24).
    two_recent = _c(
        "M_OVR",
        [
            Trade(_at(29), 0.50, 10.0, True, 1.0),
            Trade(_at(29.5), 0.50, 10.0, True, 2.0),
        ],
    )
    orders, book = m.step(
        _at(30),
        [two_recent],
        {"min_markets": 4, "top": 20, "agree": 2, "window": 2, "stake": 0.10, SETTLED: settled},
        book,
    )
    assert orders == [Order("M_OVR", YES, 0.10)]
