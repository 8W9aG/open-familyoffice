"""Tests for the fade of a Kalshi threshold's move that its neighbours did not share."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading import kalshi_lone_rung_vwap_reversal as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(
    market: str, before: float, now: float, *, size: float = 100, ages: tuple = (1.5, 0.5)
) -> Contract:
    trades = tuple(
        Trade(AT - timedelta(days=age), price, size, True)
        for age, price in zip(ages, (before, now), strict=True)
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10),
                    trades, None, None)  # fmt: skip


def _markets(*open_: Contract, **params: object) -> list[str]:
    return [o.market for o in k.step(AT, open_, params)[0]]


def test_neighbours_are_the_nearest_rung_on_each_side():
    rungs = {0.1: 1.0, 0.2: 2.0, 0.3: 3.0, 0.4: 4.0, 0.5: 5.0}
    assert k.neighbours(rungs, 0.3) == [2.0, 4.0]
    assert k.neighbours(rungs, 0.1) == [2.0]
    assert k.neighbours(rungs, 0.5) == [4.0]
    assert k.neighbours({0.3: 3.0}, 0.3) == []


def test_step_keeps_a_lone_move_in_each_direction():
    rise = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    fall = _contract("KXCPI-25APR-T0.3", 0.60, 0.40)
    still = [_contract("KXCPI-25MAR-T0.2", 0.80, 0.82), _contract("KXCPI-25APR-T0.4", 0.2, 0.2)]
    assert k.step(AT, [rise, fall, *still], {"stake": 0.05}, "kept") == (
        [Order(rise.market, NO, 0.05), Order(fall.market, YES, 0.05)],
        "kept",
    )


def test_step_drops_a_move_that_the_neighbours_share():
    own = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    # The share is the mean change of the two neighbours over the market's own change.
    assert _markets(own, _contract("KXCPI-25MAR-T0.2", 0.70, 0.79)) == [own.market]
    assert _markets(own, _contract("KXCPI-25MAR-T0.2", 0.70, 0.80)) == []
    pair = [_contract("KXCPI-25MAR-T0.2", 0.70, 0.88), _contract("KXCPI-25MAR-T0.4", 0.10, 0.10)]
    assert _markets(own, *pair) == [own.market]
    assert _markets(own, *pair, shared=0.45) == []
    # Neighbours that moved the other way did not share the move.
    assert _markets(own, _contract("KXCPI-25MAR-T0.2", 0.80, 0.75)) == [own.market]


def test_step_needs_a_priced_neighbour_on_the_same_ladder():
    own = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    assert _markets(own) == []
    assert _markets(own, _contract("KXCPI-25APR-T0.2", 0.80, 0.80)) == []
    thin = _contract("KXCPI-25MAR-T0.2", 0.80, 0.80, size=99)
    assert _markets(own, thin) == []
    assert _markets(own, thin, min_contracts=99) == [own.market]
    assert _markets(own, _contract("KXCPI-25MAR-T0.2", 0.8, 0.8, ages=(2.5, 0.5))) == []
    assert _markets(own, _contract("KXCPI-25MAR-T0.2", 0.8, 0.8, ages=(1.5, 1.2))) == []


def test_step_skips_a_market_with_no_threshold():
    no_rung = _contract("KXFED-25MAR-HOLD", 0.40, 0.60)
    own = _contract("KXFED-25MAR-T4.25", 0.40, 0.60)
    # The market with no threshold comes first, and the rule still reads the next order.
    assert _markets(no_rung, own, _contract("KXFED-25MAR-T4.50", 0.2, 0.2)) == [own.market]


def test_step_reads_the_lookback():
    ages = (3, 1)
    own = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60, ages=ages)
    other = _contract("KXCPI-25MAR-T0.2", 0.80, 0.80, ages=ages)
    assert _markets(own, other) == []
    assert _markets(own, other, lookback=2) == [own.market]


def test_step_gives_no_order_after_a_release():
    own = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    still = _contract("KXCPI-25MAR-T0.2", 0.80, 0.80)
    bar = Bar((AT - timedelta(days=1)).isoformat(), {"released": 1.0})
    params = {SIGNALS: {k.parent.RELEASES[0]: [bar]}}
    assert k.step(AT, [own, still], params, "kept") == ([], "kept")
