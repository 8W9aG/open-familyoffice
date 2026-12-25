"""Tests for the Kalshi CPI momentum rule with the nowcast's gap filter (draw-1208232948)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_nowcast_gap as k

AT = datetime(2025, 3, 20, tzinfo=UTC)


def _contract(market: str, before: float, now: float, *, closes_in: float = 10,
              before_age: float = 8, now_age: float = 1 / 24) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=before_age), before, 5, True),
              Trade(AT - timedelta(days=3), 0.5, 5, True),
              Trade(AT - timedelta(days=now_age), now, 5, True))  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _params(value: float | None, **more: float) -> dict:
    bars = [] if value is None else [Bar("2025-03-18T00:00:00+00:00", {"value": value})]
    return {SIGNALS: {k.NOWCAST: bars}, **more}


UP = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
DOWN = _contract("KXCPI-25MAR-T0.3", 0.60, 0.40)


def test_chance_allows_for_the_rounding_of_the_published_change():
    assert k.chance(0.35, 0.3, 0.14) == pytest.approx(0.5)
    assert k.chance(0.49, 0.3, 0.14) == pytest.approx(0.841345, abs=1e-6)  # one error above
    assert k.chance(0.07, 0.3, 0.14) == pytest.approx(0.022750, abs=1e-6)  # two errors below


def test_step_buys_yes_after_a_rise_while_the_price_trails_the_chance():
    orders, state = k.step(AT, [UP], _params(0.49), "kept")  # the chance of yes is 0.84
    assert orders == [Order(UP.market, YES, k.STAKE)]
    assert state == "kept"
    assert k.step(AT, [UP], _params(0.35))[0] == []  # the chance is 0.50, under the price


def test_step_buys_no_after_a_fall_while_the_price_trails_the_chance():
    assert k.step(AT, [DOWN], _params(0.21))[0] == [Order(DOWN.market, NO, k.STAKE)]
    assert k.step(AT, [DOWN], _params(0.35))[0] == []  # no costs 0.60 and its chance is 0.50


def test_step_never_trades_against_the_move():
    assert k.step(AT, [DOWN], _params(0.9))[0] == []
    assert k.step(AT, [UP], _params(-0.9))[0] == []


def test_step_takes_a_gap_at_the_edge():
    even = _contract(UP.market, 0.25, 0.45)  # at 0.35 the chance is 0.50, a gap of 0.05
    assert k.step(AT, [even], _params(0.35))[0] == [Order(UP.market, YES, k.STAKE)]
    assert k.step(AT, [even], _params(0.349))[0] == []


def test_step_skips_markets_that_it_cannot_judge_and_goes_on():
    open_ = [
        Contract("KXCPI-25MAR-T0.3", "KXCPI", AT, AT + timedelta(days=5), (), None, None),
        _contract("KXCPI-25MAR-T0.1", 0.40, 0.60, closes_in=31),
        _contract("KXCPI-25MAR-T0.1", 0.40, 0.60, now_age=2),
        _contract("KXCPI-25MAR-T0.1", 0.40, 0.60, before_age=6),
        _contract("KXCPI-25MAR-T0.1", 0.50, 0.55),  # a small move
        _contract("KXCPI-T0.1", 0.40, 0.60),  # no month
        _contract("KXCPI-25MAR", 0.40, 0.60),  # no threshold
        _contract("KXCPI-25APR-T0.1", 0.40, 0.60),  # no nowcast of April yet
        UP,
    ]
    assert k.step(AT, open_, _params(0.49))[0] == [Order(UP.market, YES, k.STAKE)]


def test_step_buys_nothing_with_no_nowcast():
    assert k.step(AT, [UP], _params(None))[0] == []
    assert k.step(AT, [UP], {})[0] == []


def test_step_includes_the_edges_of_its_windows():
    edge = _contract(UP.market, 0.40, 0.55, closes_in=30, before_age=7, now_age=1)
    assert k.step(AT, [edge], _params(0.49))[0] == [Order(UP.market, YES, k.STAKE)]


def test_step_reads_its_parameters():
    open_ = [_contract(UP.market, 0.40, 0.50, closes_in=40, before_age=5, now_age=2)]
    params = _params(0.45, days_to_close=45, lookback=5, fresh=3, move=0.1, cap=0.5,
                     stake=0.05, error=0.1, gap=0.34)  # fmt: skip
    assert k.step(AT, open_, params)[0] == [Order(UP.market, YES, 0.05)]  # the chance is 0.84
    for name, value in {"days_to_close": 39, "lookback": 6, "fresh": 1, "move": 0.11,
                        "cap": 0.49, "error": 0.11, "gap": 0.35}.items():  # fmt: skip
        assert k.step(AT, open_, {**params, name: value})[0] == [], name
