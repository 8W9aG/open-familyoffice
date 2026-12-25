"""Tests for the Kalshi taker-flow fade strategy's daily choice (draw-1203125427)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_taker_flow_fade as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _trade(days_ago: float, price: float, size: float, yes_taker: bool) -> Trade:
    return Trade(AT - timedelta(days=days_ago), price, size, yes_taker)


def _contract(market: str, trades: list[Trade], closes_in: float = 10) -> Contract:
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def test_imbalance_weights_each_side_by_its_contracts():
    flow, volume = k.imbalance([_trade(1, 0.5, 90, True), _trade(1, 0.5, 10, False)])
    assert flow == 0.8
    assert volume == 100
    assert k.imbalance([_trade(1, 0.5, 30, False)]) == (-1.0, 30)
    assert k.imbalance([]) == (0.0, 0.0)
    assert k.imbalance([_trade(1, 0.5, 1, True)]) == (1.0, 1)


def test_side_fades_the_flow_at_and_past_the_edge():
    assert k.side(0.7, 500, 0.5, {}) == NO
    assert k.side(-0.7, 500, 0.5, {}) == YES
    assert k.side(0.69, 500, 0.5, {}) is None
    assert k.side(-0.69, 500, 0.5, {}) is None


def test_side_needs_volume_and_a_price_in_the_band():
    assert k.side(1.0, 499, 0.5, {}) is None
    assert k.side(1.0, 500, 0.15, {}) == NO
    assert k.side(1.0, 500, 0.85, {}) == NO
    assert k.side(1.0, 500, 0.14, {}) is None
    assert k.side(-1.0, 500, 0.86, {}) is None


def test_side_reads_its_thresholds_from_the_parameters():
    params = {"min_volume": 10, "imbalance": 0.5, "low": 0.4, "high": 0.6}
    assert k.side(0.5, 10, 0.4, params) == NO
    assert k.side(0.5, 10, 0.3, params) is None
    assert k.side(0.5, 9, 0.5, params) is None
    assert k.side(0.49, 10, 0.5, params) is None
    assert k.side(0.5, 10, 0.65, params) is None  # above its high, inside the default band


def test_step_reads_only_the_lookback_and_markets_near_their_close():
    heavy_yes = [_trade(1, 0.5, 600, True)]
    open_ = [
        _contract("NONE", []),  # a skipped market doesn't end the day's choice
        _contract("FADE-YES", heavy_yes),
        _contract("FADE-NO", [_trade(2, 0.4, 600, False)], closes_in=30),
        _contract("FAR", heavy_yes, closes_in=31),
        _contract("OLD", [_trade(8, 0.5, 600, True), _trade(1, 0.5, 1, True)]),
        _contract("MIXED", [_trade(1, 0.5, 300, True), _trade(1, 0.5, 300, False)]),
        _contract("EDGE", [_trade(7, 0.5, 600, True)]),  # exactly a lookback ago: not read
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [Order("FADE-YES", NO, k.STAKE), Order("FADE-NO", YES, k.STAKE)]
    assert state == "kept"


def test_step_reads_the_last_price_and_its_parameters():
    # The flow is all yes, but the last trade moved the yes price out of the band.
    late = [_trade(2, 0.5, 600, True), _trade(0.1, 0.9, 1, True)]
    assert k.step(AT, [_contract("DEAR", late)], {})[0] == []
    params = {"days_to_close": 5, "lookback": 3, "stake": 0.05}
    assert k.step(AT, [_contract("FAR", [_trade(1, 0.5, 600, True)])], params)[0] == []
    near = _contract("NEAR", [_trade(2.5, 0.5, 600, True)], closes_in=4)
    assert k.step(AT, [near], params)[0] == [Order("NEAR", NO, 0.05)]
    older = _contract("OLDER", [_trade(4, 0.5, 600, True)], closes_in=4)
    assert k.step(AT, [older], params)[0] == []  # inside the default week, outside 3 days
