"""Tests for the quiet-hour jump fade that sells three hours later (draw-1227063549)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_quiet_jump_fade as base
from open_familyoffice.strategies.polymarket.trading import (
    polymarket_btc_daily_quiet_jump_fade_early_exit as m,
)

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
AT = END - 8 * HOUR
COUNT = 7 * 24 + 1  # the bars that the default volatility reads


def _bars() -> list[Bar]:
    """Bitcoin's closes, which repeat each 3 hours, so a 3-hour move is 0."""
    return [Bar((AT - (COUNT - k) * HOUR).isoformat(), {"Close": 100 * math.exp(0.01 * (k % 3))})
            for k in range(COUNT)]  # fmt: skip


def _contract(now: float) -> Contract:
    """A market that traded Up at 50c two hours before ``AT``, then at ``now``."""
    trades = (Trade(AT - 2 * HOUR, 0.5, 10, True), Trade(AT - HOUR / 2, now, 10, True))
    return Contract("M", "btc-up-or-down-daily", END - 25 * HOUR, END, trades, None, None)


def _step(now: float, **params: float):
    return m.step(AT, [_contract(now)], {**params, SIGNALS: {base.SIGNAL: _bars()}}, "kept")


@pytest.mark.parametrize(("now", "side"), [(0.40, YES), (0.60, NO)])
def test_step_buys_the_side_that_fell_and_sells_it_three_hours_later(now: float, side: str):
    assert _step(now) == ([Order("M", side, base.STAKE, hold=3 / 24)], "kept")


def test_step_reads_the_exit_and_passes_the_base_parameters_on():
    assert _step(0.40, exit_hours=12, stake=0.1) == ([Order("M", YES, 0.1, hold=0.5)], "kept")
    assert _step(0.45, move=0.05)[0] == [Order("M", YES, base.STAKE, hold=3 / 24)]


def test_step_buys_nothing_when_the_base_rule_does_not():
    assert _step(0.45) == ([], "kept")
