"""Tests for the favourite-only maker bid in four Kalshi macro series."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import (
    kalshi_four_series_favourite_vwap_maker as four,
)

AT = datetime(2025, 3, 1, tzinfo=UTC)
FALLEN = Contract(
    "KXGDP-25APR30-T2.0",
    "KXGDP",
    AT - timedelta(days=60),
    AT + timedelta(days=10),
    (
        Trade(AT - timedelta(days=1.5), 0.70, 100, True),
        Trade(AT - timedelta(days=0.5), 0.55, 100, True),
    ),
    None,
    None,
)
BID = Order(FALLEN.market, YES, 0.05, limit=0.55, until=AT + timedelta(hours=24))


def _orders(released: datetime, **params: float) -> tuple[list[Order], object]:
    bar = Bar(released.isoformat(), {"released": 1.0})
    signals = {four.GDP_RELEASE: [bar]}
    return four.step(AT, [FALLEN], {SIGNALS: signals, "stake": 0.05, **params}, "kept")


def test_a_fallen_gdp_favourite_gets_a_bid_with_no_release_known():
    assert four.step(AT, [FALLEN], {"stake": 0.05}, "kept") == ([BID], "kept")


@pytest.mark.parametrize(
    ("released", "expected"),
    [
        (AT - timedelta(days=2), [BID]),  # the start of the spans is not in them
        (AT - timedelta(days=2) + timedelta(seconds=1), []),
        (AT, []),  # the decision is in them
        (AT + timedelta(seconds=1), [BID]),
    ],
)
def test_a_gdp_release_in_the_two_spans_stops_every_bid(released, expected):
    assert _orders(released) == (expected, "kept")


def test_the_spans_follow_the_lookback():
    # Three days ago is outside the default spans of one day each, and inside spans of two days.
    released = AT - timedelta(days=3)
    assert _orders(released) == ([BID], "kept")
    assert _orders(released, lookback=2) == ([], "kept")


def test_a_shorter_lookback_shortens_the_spans():
    trades = (
        Trade(AT - timedelta(days=0.75), 0.70, 100, True),
        Trade(AT - timedelta(days=0.25), 0.55, 100, True),
    )
    bar = Bar((AT - timedelta(days=1.5)).isoformat(), {"released": 1.0})
    params = {SIGNALS: {four.GDP_RELEASE: [bar]}, "stake": 0.05, "lookback": 0.5}
    assert four.step(AT, [replace(FALLEN, trades=trades)], params, "kept") == ([BID], "kept")
