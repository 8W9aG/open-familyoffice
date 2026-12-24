"""Tests for fading a price run-up after the most skilled Polymarket wallets buy."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_wallet_copy_top_runup_fade as m,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)
SETTLED_ = {"S0": 1.0, "S1": 0.0}
PARAMS = {"min_markets": 2, "top": 1, "window": 1, "stake": 0.1}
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


def _rose(market: str, last: float, paid: float = 0.3) -> Contract:
    """Wallet 1 buys yes at ``paid``, then another wallet trades at ``last``."""
    return _c(market, [Trade(_at(9.4), paid, 10.0, True, 1.0),
                       Trade(_at(9.6), last, 5.0, True, 9.0)])  # fmt: skip


def test_it_fades_the_best_wallets_side_only_at_the_premium_or_more():
    contracts = [_rose("HIGH", 0.4), _rose("EXACT", 0.32), _rose("NEAR", 0.319), _rose("DOWN", 0.2)]
    orders, book = m.step(_at(10), contracts, NOW, _book())
    assert book.ranked == {1.0}
    assert orders == [Order("HIGH", NO, 0.1), Order("EXACT", NO, 0.1)]


def test_it_reads_the_last_trade_and_not_an_earlier_one():
    # Yes rises to 40c and falls back to 30c by the decision, so there is no run-up.
    back = _c("B", [Trade(_at(9.4), 0.3, 10.0, True, 1.0), Trade(_at(9.5), 0.4, 5.0, True, 9.0),
                    Trade(_at(9.6), 0.3, 5.0, False, 9.0)])  # fmt: skip
    assert m.step(_at(10), [back], NOW, _book())[0] == []


def test_a_rise_short_of_the_premium_by_a_float_error_still_counts():
    # The rise is 2c less 4e-10 dollars, which rounds to 2c at 9 decimals.
    near = _rose("E", 0.32 - 4e-10)
    assert m.step(_at(10), [near], NOW, _book())[0] == [Order("E", NO, 0.1)]


def test_the_premium_is_a_parameter():
    contracts = [_rose("HIGH", 0.4), _rose("EXACT", 0.32)]
    orders, _ = m.step(_at(10), contracts, NOW | {"premium": 0.05}, _book())
    assert [o.market for o in orders] == ["HIGH"]


def test_it_buys_yes_when_the_wallets_bought_no_and_no_rose():
    # Wallet 1 buys no at 75c (yes = 25c). No rises to 80c (yes = 20c) in R, falls to 70c in F.
    rose = _c("R", [Trade(_at(9.4), 0.25, 10.0, False, 1.0), Trade(_at(9.6), 0.2, 5.0, False, 9.0)])
    fell = _c("F", [Trade(_at(9.4), 0.25, 10.0, False, 1.0), Trade(_at(9.6), 0.3, 5.0, True, 9.0)])
    assert m.step(_at(10), [rose, fell], NOW, _book())[0] == [Order("R", YES, 0.1)]


def test_the_price_ignores_trades_before_the_window():
    # Wallet 1 paid 10c before the window and 30c in it, so 30.5c is no rise of 2c.
    old = _c("O", [Trade(_at(8.9), 0.1, 10.0, True, 1.0), Trade(_at(9.4), 0.3, 10.0, True, 1.0),
                   Trade(_at(9.6), 0.305, 5.0, True, 9.0)])  # fmt: skip
    assert m.step(_at(10), [old], NOW, _book())[0] == []


def test_the_price_band_applies_to_the_opposite_side():
    # Default band is 5c to 95c on the opposite side (NO = 1 - YES).
    default_edge = [
        _rose("NO_LOW_OK", 0.95, 0.90),  # NO = 0.05 (at low)
        _rose("NO_TOO_LOW", 0.96, 0.90),  # NO = 0.04 (below low)
        _rose("NO_HIGH_OK", 0.05, 0.02),  # NO = 0.95 (at high)
        _rose("NO_TOO_HIGH", 0.04, 0.01),  # NO = 0.96 (above high)
    ]
    orders, _ = m.step(_at(10), default_edge, NOW, _book())
    assert [o.market for o in orders] == ["NO_LOW_OK", "NO_HIGH_OK"]

    # Asymmetric band [0.125, 0.375] on the opposite side (exact binary floats):
    # leaders' YES is 0.65 (> 0.375), while opposite NO is 0.35 (inside [0.125, 0.375]).
    asym = [
        _rose("OK", 0.65, 0.60),  # NO = 0.35 (in [0.125, 0.375])
        _rose("AT_LOW", 0.875, 0.80),  # NO = 0.125 (at low)
        _rose("BELOW", 0.88, 0.80),  # NO = 0.12 (below low)
        _rose("AT_HIGH", 0.625, 0.55),  # NO = 0.375 (at high)
        _rose("ABOVE", 0.62, 0.55),  # NO = 0.38 (above high)
    ]
    orders, _ = m.step(_at(10), asym, NOW | {"low": 0.125, "high": 0.375}, _book())
    assert [o.market for o in orders] == ["OK", "AT_LOW", "AT_HIGH"]

    # Leaders' YES is below low=0.60 (0.05 < 0.60), while opposite NO=0.95 is inside [0.60, 0.95].
    low_leader = _rose("LOW_LEADER", 0.05, 0.02)
    assert m.step(_at(10), [low_leader], NOW | {"low": 0.60, "high": 0.95}, _book())[0] == [
        Order("LOW_LEADER", NO, 0.1)
    ]

    # Leaders bought NO (so opposite is YES): YES=0.35 is inside [0.125, 0.375], while NO=0.65
    # is outside. Also use three trades so trades[-1] differs from trades[1].
    no_leader = _c(
        "NO_LEADER",
        [
            Trade(_at(9.4), 0.40, 10.0, False, 1.0),  # leader buys NO at 60c
            Trade(_at(9.5), 0.02, 5.0, False, 9.0),  # trade[1]: YES=2c (outside band)
            Trade(_at(9.6), 0.35, 5.0, False, 9.0),  # trade[-1]: NO=65c (+5c), YES=35c (in band)
        ],
    )
    assert m.step(_at(10), [no_leader], NOW | {"low": 0.125, "high": 0.375}, _book())[0] == [
        Order("NO_LEADER", YES, 0.1)
    ]
