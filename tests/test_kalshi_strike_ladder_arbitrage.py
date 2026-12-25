"""Tests for the Kalshi strike-ladder arbitrage's daily choice (draw-1203134608)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_strike_ladder_arbitrage as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, price: float | None, *, closes_in: float = 10,
              age: float = 1 / 24) -> Contract:  # fmt: skip
    trades = () if price is None else (Trade(AT - timedelta(days=age), price, 5, True),)
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_strike_reads_the_event_and_a_signed_strike():
    assert k.strike("KXCPI-25JAN-T0.3") == ("KXCPI-25JAN", 0.3)
    assert k.strike("KXPAYROLLS-24DEC-T-100000") == ("KXPAYROLLS-24DEC", -100000.0)
    assert k.strike("KXFED-27MAR") is None
    assert k.strike("KXCPI-25JAN-Tabc") is None


def test_crossed_takes_the_largest_crossing_of_at_least_the_gap():
    prices = {0.2: ("lo", 0.50), 0.3: ("mid", 0.55), 0.4: ("hi", 0.58)}
    assert k.crossed(prices, 0.05) == ("lo", "hi")
    assert k.crossed(prices, 0.08) == ("lo", "hi")
    assert k.crossed(prices, 0.09) is None
    assert k.crossed({0.2: ("lo", 0.60), 0.3: ("hi", 0.50)}, 0.0) is None
    # A later pair with the same crossing doesn't replace the first.
    tie = {0.1: ("a", 0.40), 0.2: ("b", 0.45), 0.3: ("c", 0.40), 0.4: ("d", 0.45)}
    assert k.crossed(tie, 0.05) == ("a", "b")


def test_crossed_rounds_the_crossing_to_the_cent():
    assert k.crossed({0.2: ("lo", 0.50), 0.3: ("hi", 0.546)}, 0.05) == ("lo", "hi")
    assert k.crossed({0.2: ("lo", 0.50), 0.3: ("hi", 0.544)}, 0.05) is None


def test_step_buys_both_legs_of_each_crossed_event():
    open_ = [
        _contract("KXCPI-25JAN-T0.2", 0.40),
        _contract("KXCPI-25JAN-T0.3", 0.50),
        _contract("KXPAYROLLS-25JAN-T100000", 0.70),
        _contract("KXPAYROLLS-25JAN-T150000", 0.60),
    ]
    orders, state = k.step(AT, open_, {"stake": 0.03}, "kept")
    assert orders == [Order("KXCPI-25JAN-T0.2", YES, 0.03), Order("KXCPI-25JAN-T0.3", NO, 0.03)]
    assert state == "kept"


def test_step_uses_the_defaults():
    open_ = [_contract("KXCPI-25JAN-T0.2", 0.40), _contract("KXCPI-25JAN-T0.3", 0.45)]
    assert k.step(AT, open_, {})[0] == [
        Order("KXCPI-25JAN-T0.2", YES, k.STAKE),
        Order("KXCPI-25JAN-T0.3", NO, k.STAKE),
    ]
    near = [_contract("KXCPI-25JAN-T0.2", 0.40), _contract("KXCPI-25JAN-T0.3", 0.44)]
    assert k.step(AT, near, {})[0] == []


def test_step_skips_far_stale_untraded_and_unstruck_markets():
    low = _contract("KXCPI-25JAN-T0.2", 0.40)
    for high in (
        _contract("KXCPI-25JAN-T0.3", 0.50, closes_in=31),
        _contract("KXCPI-25JAN-T0.3", 0.50, age=1.5),
        _contract("KXCPI-25JAN-T0.3", None),
        _contract("KXCPI-25JAN", 0.50),
    ):
        assert k.step(AT, [low, high], {})[0] == []
    edge = [low, _contract("KXCPI-25JAN-T0.3", 0.50, closes_in=30, age=1)]
    assert len(k.step(AT, edge, {})[0]) == 2
    wide = [low, _contract("KXCPI-25JAN-T0.3", 0.50, closes_in=31, age=1.5)]
    assert len(k.step(AT, wide, {"days_to_close": 31, "fresh": 2})[0]) == 2
    assert k.step(AT, [low, _contract("KXCPI-25JAN-T0.3", 0.50)], {"gap": 0.11})[0] == []


def test_step_reads_the_markets_after_a_skipped_one_and_orders_every_crossed_event():
    pair = [_contract("KXCPI-25JAN-T0.2", 0.40), _contract("KXCPI-25JAN-T0.3", 0.50)]
    for skipped in (_contract("KXCPI-25JAN", 0.50), _contract("KXCPI-25JAN-T0.4", 0.60, age=2)):
        assert len(k.step(AT, [skipped, *pair], {})[0]) == 2
    other = [_contract("KXPAYROLLS-25JAN-T0", 0.40), _contract("KXPAYROLLS-25JAN-T50000", 0.50)]
    markets = [o.market for o in k.step(AT, [*pair, *other], {})[0]]
    assert markets == [
        "KXCPI-25JAN-T0.2",
        "KXCPI-25JAN-T0.3",
        "KXPAYROLLS-25JAN-T0",
        "KXPAYROLLS-25JAN-T50000",
    ]
