"""Tests for the Kalshi hourly dip-buy strategy's hourly choice (draw-1203144410)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as k

AT = datetime(2025, 3, 1, 14, tzinfo=UTC)
HOUR = timedelta(hours=1)
LOOKBACK = timedelta(days=5)


def _contract(market: str, earlier: list[tuple[float, float]], now: float | None, *,
              closes_in: float = 10, now_age: float = 0.5) -> Contract:  # fmt: skip
    """A contract with trades at (hours before AT, yes price), then one ``now_age`` hours ago."""
    trades = [Trade(AT - timedelta(hours=h), p, 5, True) for h, p in earlier]
    if now is not None:
        trades.append(Trade(AT - timedelta(hours=now_age), now, 5, True))
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def test_dip_finds_the_side_at_its_low_in_the_window():
    assert k.dip(_contract("M", [(30, 0.50), (5, 0.45)], 0.40), AT, LOOKBACK, HOUR) == YES
    assert k.dip(_contract("M", [(30, 0.50), (5, 0.45)], 0.45), AT, LOOKBACK, HOUR) == YES
    assert k.dip(_contract("M", [(30, 0.50), (5, 0.45)], 0.46), AT, LOOKBACK, HOUR) is None
    assert k.dip(_contract("M", [(30, 0.50), (5, 0.45)], 0.50), AT, LOOKBACK, HOUR) == NO
    assert k.dip(_contract("M", [(30, 0.50), (5, 0.45)], 0.49), AT, LOOKBACK, HOUR) is None
    # A flat window is at both its low and its high: yes is taken.
    assert k.dip(_contract("M", [(30, 0.50)], 0.50), AT, LOOKBACK, HOUR) == YES


def test_dip_rounds_prices_to_the_cent():
    assert k.dip(_contract("M", [(30, 0.454)], 0.446), AT, LOOKBACK, HOUR) == YES


def test_dip_reads_only_the_window_from_lookback_to_fresh_before():
    # A low older than the lookback is not read; one at its start is.
    assert k.dip(_contract("M", [(121, 0.30), (5, 0.45)], 0.40), AT, LOOKBACK, HOUR) == YES
    assert k.dip(_contract("M", [(120, 0.30), (5, 0.45)], 0.40), AT, LOOKBACK, HOUR) is None
    # A trade in the last hour, or at an hour, is not part of the window; one before is.
    assert k.dip(_contract("M", [(0.9, 0.30)], 0.40, now_age=0.1), AT, LOOKBACK, HOUR) is None
    assert k.dip(_contract("M", [(1, 0.50)], 0.40, now_age=0.1), AT, LOOKBACK, HOUR) is None
    assert k.dip(_contract("M", [(1.01, 0.50)], 0.40, now_age=0.1), AT, LOOKBACK, HOUR) == YES
    # The last trade, an hour old, is never its own low.
    assert k.dip(_contract("M", [], 0.40, now_age=1), AT, LOOKBACK, HOUR) is None


def test_dip_needs_a_fresh_last_trade():
    assert k.dip(_contract("M", [(30, 0.50)], 0.40, now_age=1), AT, LOOKBACK, HOUR) == YES
    assert k.dip(_contract("M", [(30, 0.50)], 0.40, now_age=1.1), AT, LOOKBACK, HOUR) is None
    assert k.dip(_contract("M", [], None), AT, LOOKBACK, HOUR) is None


def test_step_orders_each_dip_in_the_band_by_default():
    open_ = [
        _contract("YES-DIP", [(30, 0.50)], 0.40),
        _contract("NO-DIP", [(30, 0.50)], 0.60),
        _contract("NO-DIP-AT-HIGH", [(30, 0.50)], 0.85),
        _contract("NO-DIP-TOO-CHEAP", [(30, 0.50)], 0.86),
        _contract("YES-AT-LOW", [(30, 0.50)], 0.15),
        _contract("YES-TOO-CHEAP", [(30, 0.50)], 0.14),
        _contract("YES-AT-HIGH", [(30, 0.90)], 0.85),
        _contract("YES-TOO-DEAR", [(30, 0.90)], 0.86),
        _contract("NO-AT-LOW", [(30, 0.10)], 0.85),
        _contract("NOT-A-DIP", [(30, 0.50), (20, 0.40)], 0.45),
        _contract("FAR", [(30, 0.50)], 0.40, closes_in=30.1),
        _contract("LAST-DAY-OF-WINDOW", [(30, 0.50)], 0.40, closes_in=30),
        _contract("NO-TRADE", [], None),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("YES-DIP", YES, k.STAKE),
        Order("NO-DIP", NO, k.STAKE),
        Order("NO-DIP-AT-HIGH", NO, k.STAKE),
        Order("YES-AT-LOW", YES, k.STAKE),
        Order("YES-AT-HIGH", YES, k.STAKE),
        Order("NO-AT-LOW", NO, k.STAKE),
        Order("LAST-DAY-OF-WINDOW", YES, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_its_parameters():
    open_ = [_contract("M", [(30, 0.50)], 0.40, closes_in=5, now_age=2)]
    assert k.step(AT, open_, {}, None)[0] == []
    params = {"days_to_close": 4, "lookback": 5, "fresh": 2, "low": 0.1, "high": 0.9,
              "stake": 0.05}  # fmt: skip
    assert k.step(AT, open_, params, None)[0] == []
    params["days_to_close"] = 5
    assert k.step(AT, open_, params, None)[0] == [Order("M", YES, 0.05)]
    assert k.step(AT, open_, {**params, "high": 0.39}, None)[0] == []
    assert k.step(AT, open_, {**params, "low": 0.41}, None)[0] == []
    assert k.step(AT, open_, {**params, "fresh": 1.9}, None)[0] == []
    assert k.step(AT, open_, {**params, "lookback": 1}, None)[0] == []


def test_dip_and_step_round_each_price_to_the_cent():
    # The last price rounds to a tie with the low; to the tenth of a cent it would be above it.
    assert k.dip(_contract("M", [(30, 0.45)], 0.4549), AT, LOOKBACK, HOUR) == YES
    # The low rounds to a tie with the last price; to the tenth of a cent it would be below it.
    assert k.dip(_contract("M", [(30, 0.4451)], 0.45), AT, LOOKBACK, HOUR) == YES
    # The high rounds to a tie with the last price.
    assert k.dip(_contract("M", [(30, 0.30), (20, 0.5549)], 0.55), AT, LOOKBACK, HOUR) == NO
    # The band reads the last trade's price, rounded to the cent.
    edge = _contract("EDGE", [(30, 0.90)], 0.8549)
    assert k.step(AT, [edge], {}, None)[0] == [Order("EDGE", YES, k.STAKE)]
    second = _contract("SECOND", [(30, 0.50), (20, 0.90)], 0.40)
    assert k.step(AT, [second], {}, None)[0] == [Order("SECOND", YES, k.STAKE)]
