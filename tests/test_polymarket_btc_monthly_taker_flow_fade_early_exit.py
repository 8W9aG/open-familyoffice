"""Tests for the monthly taker-flow fade that sells a week later (draw-1230081350)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.trading import (
    polymarket_btc_monthly_taker_flow_fade_early_exit as m,
)

DAY = timedelta(days=1)
AT = datetime(2025, 7, 12, tzinfo=UTC)
STAKE = 0.02  # the base rule's default


def _step(*, yes_taker: bool, size: float = 600, **params: float):
    trades = (Trade(AT - DAY, 0.5, size, yes_taker),)
    contract = Contract("M", "bitcoin-hit-price-monthly", AT - 11 * DAY, AT + 19 * DAY, trades,
                        None, None)  # fmt: skip
    return m.step(AT, [contract], params, "kept")


@pytest.mark.parametrize(("yes_taker", "side"), [(True, NO), (False, YES)])
def test_step_buys_against_the_takers_and_sells_a_week_later(yes_taker: bool, side: str):
    assert _step(yes_taker=yes_taker) == ([Order("M", side, STAKE, hold=7.0)], "kept")


def test_step_reads_the_exit_and_passes_the_base_parameters_on():
    assert _step(yes_taker=True, exit_days=3, stake=0.1)[0] == [Order("M", NO, 0.1, hold=3.0)]
    assert _step(yes_taker=True, size=400, min_volume=300)[0] == [Order("M", NO, STAKE, hold=7.0)]


def test_step_buys_nothing_when_the_base_rule_does_not():
    assert _step(yes_taker=True, size=400) == ([], "kept")
