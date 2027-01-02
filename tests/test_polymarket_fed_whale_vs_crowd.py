"""Tests for polymarket-fed-whale-vs-crowd: large-dollar wallets against the crowd."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_fed_whale_vs_crowd as rule,
)
from open_familyoffice.strategies.polymarket.wallets.polymarket_fed_whale_vs_crowd import (
    step,
)

T0 = datetime(2026, 4, 1, 0, tzinfo=UTC)
DAY = timedelta(days=1)


def _c(market: str, trades: list[Trade], closes: datetime = T0 + 60 * DAY) -> Contract:
    return Contract(market, "S", T0 - 30 * DAY, closes, tuple(trades), None, None)


def _t(days: float, price: float, size: float, yes: bool, wallet: float | None) -> Trade:
    return Trade(T0 - timedelta(days=days), price, size, yes, wallet)


def _crowd_vs_whale(whale_yes: bool, price: float = 0.50, age_days: float = 2.0) -> list[Trade]:
    """Nine small wallets on the crowd side ($10 each) and one whale ($920) on the other."""
    crowd_yes = not whale_yes
    crowd_price = price if crowd_yes else 1.0 - price
    whale_price = price if whale_yes else 1.0 - price
    trades = [
        _t(age_days + 1.0, price, 10.0 / crowd_price, crowd_yes, float(i)) for i in range(1, 10)
    ]
    trades.append(_t(age_days, price, 920.0 / whale_price, whale_yes, 100.0))
    return trades


def test_step_buys_in_band_and_respects_defaults_and_overrides():
    yes_market = _c("Y", _crowd_vs_whale(whale_yes=True, price=0.50))
    no_market = _c("N", _crowd_vs_whale(whale_yes=False, price=0.50))
    orders, state = step(T0, [yes_market, no_market], {}, "keep")
    assert orders == [Order("Y", YES, rule.STAKE), Order("N", NO, rule.STAKE)]
    assert state == "keep"

    # Each parameter override must take effect through step().
    assert step(T0, [yes_market], {"window": 2})[0] == []
    assert step(T0, [yes_market], {"min_wallets": 11})[0] == []
    assert step(T0, [yes_market], {"min_dollars": 2000})[0] == []
    assert step(T0, [yes_market], {"dollar_share": 0.95})[0] == []
    assert step(T0, [yes_market], {"low": 0.51})[0] == []
    assert step(T0, [yes_market], {"high": 0.49})[0] == []
    yes_70 = _c("Y70", _crowd_vs_whale(whale_yes=True, price=0.70))
    assert step(T0, [yes_70], {"low": 0.60, "high": 0.80})[0] == [Order("Y70", YES, rule.STAKE)]

    # Horizon overrides and custom stake.
    near = _c("NEAR", _crowd_vs_whale(True, 0.50), closes=T0 + 20 * DAY)
    far = _c("FAR", _crowd_vs_whale(True, 0.50), closes=T0 + 150 * DAY)
    assert step(T0, [near], {"min_days_to_close": 15, "stake": 0.05})[0] == [
        Order("NEAR", YES, 0.05)
    ]
    assert step(T0, [far], {"days_to_close": 180, "stake": 0.03})[0] == [Order("FAR", YES, 0.03)]


def test_step_enforces_horizon_empty_no_signal_and_price_boundaries():
    base = _crowd_vs_whale(whale_yes=True, price=0.50)
    # Empty open list and contract with no trades.
    assert step(T0, [], {}) == ([], None)
    assert step(T0, [_c("EMPTY", [])], {})[0] == []

    # Exact horizon boundaries: 30 and 120 days included; 29.99 and 120.01 excluded.
    assert (
        step(T0, [_c("TOO_NEAR", base, closes=T0 + 30 * DAY - timedelta(seconds=1))], {})[0] == []
    )
    assert step(T0, [_c("NEAR_EDGE", base, closes=T0 + 30 * DAY)], {})[0] == [
        Order("NEAR_EDGE", YES, rule.STAKE)
    ]
    assert step(T0, [_c("FAR_EDGE", base, closes=T0 + 120 * DAY)], {})[0] == [
        Order("FAR_EDGE", YES, rule.STAKE)
    ]
    assert (
        step(T0, [_c("TOO_FAR", base, closes=T0 + 120 * DAY + timedelta(seconds=1))], {})[0] == []
    )

    # No signal when all trades agree or fall outside the 7-day window.
    agree = [_t(1.0, 0.50, 400.0, True, float(i)) for i in range(1, 11)]
    stale = _crowd_vs_whale(whale_yes=True, price=0.50, age_days=7.0)
    assert step(T0, [_c("AGREE", agree), _c("STALE", stale)], {})[0] == []

    # Price band boundaries: 0.14 out, 0.146 rounds to 0.15 in, 0.85 in, 0.86 out.
    assert step(T0, [_c("LOW_OUT", _crowd_vs_whale(True, 0.14))], {})[0] == []
    assert step(T0, [_c("LOW_ROUND", _crowd_vs_whale(True, 0.146))], {})[0] == [
        Order("LOW_ROUND", YES, rule.STAKE)
    ]
    assert step(T0, [_c("HIGH_IN", _crowd_vs_whale(True, 0.85))], {})[0] == [
        Order("HIGH_IN", YES, rule.STAKE)
    ]
    assert step(T0, [_c("HIGH_OUT", _crowd_vs_whale(True, 0.86))], {})[0] == []

    # Earlier skipped contracts do not stop a valid following contract.
    mixed = [
        _c("EMPTY", []),
        _c("AGREE", agree),
        _c("SKIP", _crowd_vs_whale(True, 0.14)),
        _c("KEEP", base),
    ]
    assert step(T0, mixed, {})[0] == [Order("KEEP", YES, rule.STAKE)]

    # The price band uses the final trade, not an earlier trade.
    late_out = base + [_t(0.5, 0.90, 1.0, True, None)]
    assert step(T0, [_c("LATE_OUT", late_out)], {})[0] == []
