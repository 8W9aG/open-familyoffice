"""Tests for polymarket-btc-daily-whale-vs-crowd: large-dollar wallets against the crowd."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_btc_daily_whale_vs_crowd as rule,
)
from open_familyoffice.strategies.polymarket.wallets.polymarket_btc_daily_whale_vs_crowd import (
    signal,
    step,
)

T0 = datetime(2026, 4, 1, 12, tzinfo=UTC)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)


def _c(market: str, trades: list[Trade], closes: datetime = T0 + DAY / 2) -> Contract:
    return Contract(market, "S", T0 - DAY, closes, tuple(trades), None, None)


def _t(hours: float, price: float, size: float, yes: bool, wallet: float | None) -> Trade:
    return Trade(T0 - timedelta(hours=hours), price, size, yes, wallet)


def _crowd_vs_whale(whale_yes: bool, price: float = 0.50) -> list[Trade]:
    """Nine small wallets on the crowd side ($10 each) and one whale ($920) on the other."""
    crowd_yes = not whale_yes
    crowd_price = price if crowd_yes else 1.0 - price
    whale_price = price if whale_yes else 1.0 - price
    trades = [_t(2.0, price, 10.0 / crowd_price, crowd_yes, float(i)) for i in range(1, 10)]
    trades.append(_t(1.0, price, 920.0 / whale_price, whale_yes, 100.0))
    return trades


def test_signal_picks_yes_when_whales_buy_yes_and_crowd_buys_no():
    trades = _crowd_vs_whale(whale_yes=True)
    assert signal(trades, T0 - 3 * HOUR, 10, 1000.0, 0.70) == YES


def test_signal_picks_no_when_whales_buy_no_and_crowd_buys_yes():
    trades = _crowd_vs_whale(whale_yes=False)
    assert signal(trades, T0 - 3 * HOUR, 10, 1000.0, 0.70) == NO


def test_signal_ignores_old_trades_missing_wallets_and_zero_net_wallets():
    trades = [
        _t(3.0, 0.50, 5000.0, True, 99.0),  # exactly at window boundary: excluded
        _t(2.0, 0.50, 5000.0, True, None),  # no wallet: excluded
        _t(2.0, 0.50, 100.0, True, 50.0),  # +50 for wallet 50
        _t(1.0, 0.50, 100.0, False, 50.0),  # -50 for wallet 50: nets to 0, excluded
    ] + _crowd_vs_whale(whale_yes=True)
    assert signal(trades, T0 - 3 * HOUR, 10, 1000.0, 0.70) == YES
    # Without one crowd wallet, only 9 directional wallets remain (zero-net wallet 50 excluded).
    assert signal(trades[:-10] + trades[-9:], T0 - 3 * HOUR, 10, 1000.0, 0.70) is None


def test_signal_respects_wallet_dollar_share_and_disagreement_thresholds():
    # Exact threshold: 10 wallets (7 NO @ $42.857 each ~= $300, 3 YES @ $233.333 each = $700).
    exact_yes = [_t(2.0, 0.50, 300.0 / 7 / 0.50, False, float(i)) for i in range(1, 8)] + [
        _t(1.0, 0.50, 700.0 / 3 / 0.50, True, float(10 + i)) for i in range(3)
    ]
    assert signal(exact_yes, T0 - 3 * HOUR, 10, 1000.0, 0.70) == YES
    assert signal(exact_yes, T0 - 3 * HOUR, 11, 1000.0, 0.70) is None
    assert signal(exact_yes, T0 - 3 * HOUR, 10, 1000.01, 0.70) is None
    assert signal(exact_yes, T0 - 3 * HOUR, 10, 1000.0, 0.701) is None

    # Exact NO threshold: 7 YES ($300) and 3 NO ($700).
    exact_no = [_t(2.0, 0.50, 300.0 / 7 / 0.50, True, float(i)) for i in range(1, 8)] + [
        _t(1.0, 0.50, 700.0 / 3 / 0.50, False, float(10 + i)) for i in range(3)
    ]
    assert signal(exact_no, T0 - 3 * HOUR, 10, 1000.0, 0.70) == NO
    assert signal(exact_no, T0 - 3 * HOUR, 10, 1000.0, 0.701) is None

    # Equal wallet split (5 vs 5): no crowd majority, so no trade.
    tied_yes = [_t(2.0, 0.50, 100.0, False, float(i)) for i in range(1, 6)] + [
        _t(1.0, 0.50, 400.0, True, float(10 + i)) for i in range(5)
    ]
    assert signal(tied_yes, T0 - 3 * HOUR, 10, 1000.0, 0.70) is None

    # Dollars and wallet counts agree on YES: no disagreement, so no trade.
    agree = [_t(1.0, 0.50, 400.0, True, float(i)) for i in range(1, 11)]
    assert signal(agree, T0 - 3 * HOUR, 10, 1000.0, 0.70) is None


def test_step_buys_in_band_and_uses_defaults_and_overrides():
    yes_market = _c("Y", _crowd_vs_whale(whale_yes=True, price=0.50))
    no_market = _c("N", _crowd_vs_whale(whale_yes=False, price=0.50))
    orders, state = step(T0, [yes_market, no_market], {}, "keep")
    assert orders == [Order("Y", YES, rule.STAKE), Order("N", NO, rule.STAKE)]
    assert state == "keep"

    # Parameter overrides: each parameter must take effect through step().
    assert step(T0, [yes_market], {"window": 1})[0] == []
    assert step(T0, [yes_market], {"min_wallets": 11})[0] == []
    assert step(T0, [yes_market], {"min_dollars": 2000})[0] == []
    assert step(T0, [yes_market], {"dollar_share": 0.95})[0] == []
    assert step(T0, [yes_market], {"low": 0.51})[0] == []
    assert step(T0, [yes_market], {"high": 0.49})[0] == []
    # Asymmetric band kills side_price(None), which returns 1 - price = 0.30 instead of 0.70.
    yes_70 = _c("Y70", _crowd_vs_whale(whale_yes=True, price=0.70))
    assert step(T0, [yes_70], {"low": 0.60, "high": 0.80})[0] == [Order("Y70", YES, rule.STAKE)]
    far_ok = _c("F", _crowd_vs_whale(whale_yes=True, price=0.50), closes=T0 + timedelta(days=1.5))
    assert step(T0, [far_ok], {"days_to_close": 2, "stake": 0.02})[0] == [Order("F", YES, 0.02)]


def test_step_skips_empty_far_out_of_band_and_no_signal_markets():
    base = _crowd_vs_whale(whale_yes=True, price=0.50)
    assert step(T0, [_c("EMPTY", [])], {})[0] == []
    assert step(T0, [_c("FAR", base, closes=T0 + DAY + timedelta(seconds=1))], {})[0] == []
    assert step(T0, [_c("EDGE", base, closes=T0 + DAY)], {})[0] == [Order("EDGE", YES, rule.STAKE)]

    # Price band boundaries: 0.14 excluded, 0.146 rounds to 0.15 (included), 0.85 in, 0.86 out.
    assert step(T0, [_c("LOW_OUT", _crowd_vs_whale(True, 0.14))], {})[0] == []
    assert step(T0, [_c("LOW_ROUND", _crowd_vs_whale(True, 0.146))], {})[0] == [
        Order("LOW_ROUND", YES, rule.STAKE)
    ]
    assert step(T0, [_c("HIGH_IN", _crowd_vs_whale(True, 0.85))], {})[0] == [
        Order("HIGH_IN", YES, rule.STAKE)
    ]
    assert step(T0, [_c("HIGH_OUT", _crowd_vs_whale(True, 0.86))], {})[0] == []

    # Uses the last trade's price, not an earlier trade's price.
    moved_out = _c("MOVED_OUT", _crowd_vs_whale(True, 0.50) + [_t(0.5, 0.90, 1.0, True, None)])
    assert step(T0, [moved_out], {})[0] == []

    # No disagreement -> skipped, and later markets in the batch are still processed.
    agree = _c("AGREE", [_t(1.0, 0.50, 400.0, True, float(i)) for i in range(1, 11)])
    assert step(T0, [agree, _c("NEXT", base)], {})[0] == [Order("NEXT", YES, rule.STAKE)]
