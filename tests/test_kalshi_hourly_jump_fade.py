"""Tests for the Kalshi hourly jump-fade strategy's hourly choice (draw-1203175104)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_jump_fade as k

AT = datetime(2025, 3, 1, 14, tzinfo=UTC)
HOUR = timedelta(hours=1)
BASE = timedelta(hours=24)


def _contract(market: str, earlier: list[tuple[float, float]], now: float | None, *,
              closes_in: float = 10, now_age: float = 0.5) -> Contract:  # fmt: skip
    """A contract with trades at (hours before AT, yes price), then one ``now_age`` hours ago."""
    trades = [Trade(AT - timedelta(hours=h), p, 5, True) for h, p in earlier]
    if now is not None:
        trades.append(Trade(AT - timedelta(hours=now_age), now, 5, True))
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def _jump(c: Contract, move: float = 0.10) -> str | None:
    return k.jump(c, AT, HOUR, BASE, move)


def test_jump_finds_the_side_that_fell_by_the_move():
    assert _jump(_contract("M", [(2, 0.50)], 0.40)) == YES
    assert _jump(_contract("M", [(2, 0.50)], 0.41)) is None
    assert _jump(_contract("M", [(2, 0.50)], 0.60)) == NO
    assert _jump(_contract("M", [(2, 0.50)], 0.59)) is None
    assert _jump(_contract("M", [(2, 0.50)], 0.50)) is None
    assert _jump(_contract("M", [(2, 0.50)], 0.45), move=0.05) == YES
    assert _jump(_contract("M", [(2, 0.80)], 0.20), move=0.60) == YES


def test_jump_reads_the_last_trade_at_or_before_fresh_as_the_price_before():
    # The last trade over an hour old is the price before; a later one is not.
    assert _jump(_contract("M", [(3, 0.30), (1.01, 0.50), (1, 0.40)], 0.40, now_age=0.1)) == YES
    assert _jump(_contract("M", [(3, 0.50), (1.01, 0.40)], 0.40)) is None
    # A trade in the last hour alone gives no price before.
    assert _jump(_contract("M", [(0.9, 0.50)], 0.40, now_age=0.1)) is None


def test_jump_needs_a_price_before_from_the_last_base_hours():
    assert _jump(_contract("M", [(24, 0.50)], 0.40)) == YES
    assert _jump(_contract("M", [(24.1, 0.50)], 0.40)) is None


def test_jump_needs_a_fresh_last_trade():
    assert _jump(_contract("M", [(2, 0.50)], 0.40, now_age=1)) == YES
    # The last trade, an hour old, is never its own price before.
    assert _jump(_contract("M", [], 0.40, now_age=1)) is None
    assert _jump(_contract("M", [(2, 0.50)], 0.40, now_age=1.1)) is None
    assert _jump(_contract("M", [], None)) is None


def test_jump_rounds_prices_to_the_cent():
    # To the tenth of a cent each move is under 10c; in cents it is 10c.
    assert _jump(_contract("M", [(2, 0.4951)], 0.4049)) == YES
    assert _jump(_contract("M", [(2, 0.5049)], 0.5951)) == NO
    # A float difference such as 0.3 - 0.2 is read as exactly 10c.
    assert _jump(_contract("M", [(2, 0.2)], 0.3)) == NO


def test_step_orders_each_jump_in_the_band_by_default():
    open_ = [
        _contract("YES-FELL", [(2, 0.50)], 0.40),
        _contract("NO-FELL", [(2, 0.50)], 0.60),
        _contract("YES-AT-LOW", [(2, 0.30)], 0.15),
        _contract("YES-TOO-CHEAP", [(2, 0.30)], 0.14),
        _contract("YES-AT-HIGH", [(2, 0.95)], 0.85),
        _contract("YES-TOO-DEAR", [(2, 0.97)], 0.86),
        _contract("NO-AT-HIGH", [(2, 0.05)], 0.15),
        _contract("NO-TOO-DEAR", [(2, 0.03)], 0.14),
        _contract("NO-AT-LOW", [(2, 0.70)], 0.85),
        _contract("NO-TOO-CHEAP", [(2, 0.70)], 0.86),
        _contract("SMALL", [(2, 0.50)], 0.45),
        _contract("FAR", [(2, 0.50)], 0.40, closes_in=30.1),
        _contract("LAST-DAY-OF-WINDOW", [(2, 0.50)], 0.40, closes_in=30),
        _contract("NO-TRADE", [], None),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("YES-FELL", YES, k.STAKE),
        Order("NO-FELL", NO, k.STAKE),
        Order("YES-AT-LOW", YES, k.STAKE),
        Order("YES-AT-HIGH", YES, k.STAKE),
        Order("NO-AT-HIGH", NO, k.STAKE),
        Order("NO-AT-LOW", NO, k.STAKE),
        Order("LAST-DAY-OF-WINDOW", YES, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_its_parameters():
    open_ = [_contract("M", [(3, 0.50)], 0.42, closes_in=5, now_age=1.5)]
    assert k.step(AT, open_, {}, None)[0] == []
    params = {"days_to_close": 4, "fresh": 2, "base": 3, "move": 0.08, "low": 0.1,
              "high": 0.9, "stake": 0.05}  # fmt: skip
    assert k.step(AT, open_, params, None)[0] == []
    params["days_to_close"] = 5
    assert k.step(AT, open_, params, None)[0] == [Order("M", YES, 0.05)]
    assert k.step(AT, open_, {**params, "high": 0.41}, None)[0] == []
    assert k.step(AT, open_, {**params, "low": 0.43}, None)[0] == []
    assert k.step(AT, open_, {**params, "fresh": 1.4}, None)[0] == []
    assert k.step(AT, open_, {**params, "base": 2.9}, None)[0] == []
    assert k.step(AT, open_, {**params, "move": 0.09}, None)[0] == []


def test_step_reads_the_band_at_the_last_price_rounded_to_the_cent():
    edge = _contract("EDGE", [(2, 0.97)], 0.8549)
    assert k.step(AT, [edge], {}, None)[0] == [Order("EDGE", YES, k.STAKE)]


def test_step_reads_the_band_at_the_last_of_several_trades():
    # The first trades are in the band; only the last one, at 14c, is read, and it is not.
    late = _contract("LATE", [(5, 0.50), (2, 0.30)], 0.14)
    assert k.step(AT, [late], {}, None)[0] == []
    inside = _contract("INSIDE", [(5, 0.10), (2, 0.30)], 0.15)
    assert k.step(AT, [inside], {}, None)[0] == [Order("INSIDE", YES, k.STAKE)]
