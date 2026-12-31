"""Tests for polymarket-fed-lone-wallet-jump-fade: fade a jump that one wallet made."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.wallets import (
    polymarket_fed_lone_wallet_jump_fade as rule,
)

T0 = datetime(2026, 4, 1, 12, tzinfo=UTC)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)
UNIT = "polymarket-fed-lone-wallet-jump-fade"


def _t(hours: float, price: float, size: float, yes: bool, wallet: float | None) -> Trade:
    return Trade(T0 - hours * HOUR, price, size, yes, wallet)


def _c(trades: list[Trade], closes: datetime = T0 + 30 * DAY) -> Contract:
    return Contract("m", "S", T0 - 9 * DAY, closes, tuple(trades), None, None)


def _pushed(up: bool = True, wallet: float | None = 1.0) -> list[Trade]:
    """A price of 50c, then one wallet spends about $550 to move it by 5c."""
    return [_t(2, 0.50, 10, up, 9.0), _t(0.5, 0.55 if up else 0.45, 1000, up, wallet)]


@pytest.mark.parametrize(("up", "side"), [(True, NO), (False, YES)])
def test_step_buys_the_side_that_fell(up: bool, side: str):
    assert rule.step(T0, [_c(_pushed(up))], {}, "kept") == ([Order("m", side, 0.02)], "kept")


@pytest.mark.parametrize(
    ("closes", "ordered"),
    [
        (T0 + DAY, True),
        (T0 + DAY - HOUR, False),
        (T0 + 90 * DAY, True),
        (T0 + 90 * DAY + HOUR, False),
    ],
)
def test_step_reads_only_markets_in_the_window_before_the_close(closes: datetime, ordered: bool):
    assert bool(rule.step(T0, [_c(_pushed(), closes)], {})[0]) is ordered


def test_step_skips_a_market_with_no_jump_and_continues():
    calm = _c([_t(2, 0.50, 10, True, 9.0), _t(0.5, 0.54, 1000, True, 1.0)])
    assert [o.side for o in rule.step(T0, [calm, _c([]), _c(_pushed())], {})[0]] == [NO]


def test_step_holds_the_price_band_at_both_ends():
    # After the push, no costs 45c.
    assert rule.step(T0, [_c(_pushed())], {"low": 0.45, "high": 0.45})[0]
    assert not rule.step(T0, [_c(_pushed())], {"low": 0.46})[0]
    assert not rule.step(T0, [_c(_pushed())], {"high": 0.44})[0]


def test_step_reads_the_last_trades_price_for_the_band():
    three = _c([_t(3, 0.20, 10, True, 9.0), *_pushed()])
    assert rule.step(T0, [three], {"low": 0.45, "high": 0.45})[0]


def test_step_skips_a_jump_that_many_wallets_made():
    crowd = [_t(2, 0.50, 10, True, 9.0)] + [_t(0.5, 0.55, 300, True, float(i)) for i in range(4)]
    assert rule.step(T0, [_c(crowd)], {})[0] == []


def test_step_passes_each_parameter():
    c = [_c(_pushed())]
    for changed in (
        {"min_days_to_close": 31},
        {"days_to_close": 29},
        {"fresh": 0.25},
        {"base": 1.5},
        {"move": 0.06},
        {"min_dollars": 551},
    ):
        assert rule.step(T0, c, changed)[0] == [], changed
    assert rule.step(T0, c, {"stake": 0.5})[0][0].stake == 0.5
    mixed = _c([*_pushed(), _t(0.4, 0.55, 500, True, 2.0)])  # the first wallet has two thirds
    assert rule.step(T0, [mixed], {})[0] == []
    assert rule.step(T0, [mixed], {"share": 0.66})[0]


def test_lone_push_reads_only_the_side_and_the_window():
    trades = [
        _t(1.5, 0.50, 9000, True, 2.0),  # before the window
        _t(1, 0.25, 400, True, 1.0),  # at the window's start, 100 dollars
        _t(0.5, 0.50, 9000, False, 3.0),  # the other side
    ]
    assert rule.lone_push(_c(trades), YES, T0 - HOUR, 1.0, 100.0)
    assert not rule.lone_push(_c(trades), YES, T0 - HOUR, 1.0, 100.01)


def test_lone_push_adds_one_wallets_trades_and_meets_the_share_exactly():
    trades = [
        _t(0.9, 0.50, 400, False, 1.0),
        _t(0.8, 0.50, 400, False, 1.0),
        _t(0.7, 0.50, 200, False, 2.0),
    ]
    assert rule.lone_push(_c(trades), NO, T0 - HOUR, 0.8, 400.0)
    assert not rule.lone_push(_c(trades), NO, T0 - HOUR, 0.81, 0.0)


def test_lone_push_never_takes_unnamed_dollars_for_one_wallet():
    assert not rule.lone_push(_c(_pushed(wallet=None)), YES, T0 - HOUR, 0.8, 0.0)
    named = [*_pushed(wallet=None), _t(0.4, 0.55, 1000, True, 1.0)]
    assert not rule.lone_push(_c(named), YES, T0 - HOUR, 0.8, 0.0)  # half of the dollars


def test_lone_push_takes_under_a_dollar_when_the_limit_is_zero():
    assert rule.lone_push(_c([_t(0.5, 0.50, 1, True, 1.0)]), YES, T0 - HOUR, 0.8, 0.0)


def test_lone_push_is_false_with_no_buying_of_the_side():
    assert not rule.lone_push(_c([]), YES, T0 - HOUR, 0.8, 0.0)


def test_the_spec_gives_the_modules_defaults():
    unit = units.load().strategies[UNIT]
    names = ("min_days_to_close", "days_to_close", "fresh", "base", "move", "share")
    names += ("min_dollars", "low", "high", "stake")
    assert dict(unit.parameters) == {n: getattr(rule, n.upper()) for n in names}
    assert unit.family == "kalshi-hourly-jump-fade"
