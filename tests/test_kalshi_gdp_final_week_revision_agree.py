"""Tests for the final-week GDPNow revision past the threshold (draw-1214085602)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_final_week_revision as parent
from open_familyoffice.strategies.kalshi import kalshi_gdp_final_week_revision_agree as m

AT = datetime(2025, 7, 25, tzinfo=UTC)
WEEK_AGO = AT - timedelta(days=7)
CLOSES = datetime(2025, 7, 30, 12, tzinfo=UTC)  # the advance estimate of the second quarter
Q2 = "2025-04-01"


def _contract(market: str, price: float | None) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=60), CLOSES, trades, None, None)


def _params(nowcast: float, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: [Bar(f"{Q2}T00:00:00+00:00", {"value": nowcast})]}, **extra}


def _history(value: float) -> parent.History:
    return {Q2: [(WEEK_AGO, value)]}


@pytest.mark.parametrize(
    ("side", "nowcast", "level", "expected"),
    [
        (YES, 2.5, 2.0, True),  # exactly the margin above the threshold
        (YES, 2.49, 2.0, False),
        (YES, 1.5, 2.0, False),
        (NO, 1.5, 2.0, True),  # exactly the margin below the threshold
        (NO, 1.51, 2.0, False),
        (NO, 2.5, 2.0, False),
        (YES, 2.29999994, 1.8, True),  # rounded to six decimals
    ],
)
def test_agrees_reads_the_distance_on_the_sides_side(side, nowcast, level, expected):
    assert m.agrees(side, nowcast, level, m.MARGIN) is expected


def test_a_rise_buys_yes_only_where_the_nowcast_is_past_the_threshold():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", 0.50),  # nowcast 2.6: 0.6 past, kept.
        _contract("KXGDP-25JUL30-T2.5", 0.50),  # 0.1 past: dropped.
        _contract("KXGDP-25JUL30-T3.0", 0.30),  # below the threshold: dropped.
        _contract("KXGDP-25JUL30-T1.0", 0.90),  # 1.6 past, but out of the band.
    ]
    orders, state = m.step(AT, open_, _params(2.6), _history(2.0))
    assert orders == [Order("KXGDP-25JUL30-T2.0", YES, parent.STAKE, until=CLOSES)]
    assert state == {Q2: [(WEEK_AGO, 2.0), (AT, 2.6)]}


def test_a_fall_buys_no_only_where_the_nowcast_is_past_the_threshold():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", 0.40),  # nowcast 1.4: 0.6 below, kept.
        _contract("KXGDP-25JUL30-T1.5", 0.40),  # 0.1 below: dropped.
    ]
    orders, _ = m.step(AT, open_, _params(1.4), _history(2.0))
    assert orders == [Order("KXGDP-25JUL30-T2.0", NO, parent.STAKE, until=CLOSES)]


def test_the_margin_can_be_set():
    open_ = [_contract("KXGDP-25JUL30-T2.5", 0.50)]
    assert m.step(AT, open_, _params(2.6), _history(2.0))[0] == []
    assert m.step(AT, open_, _params(2.6, margin=0.1), _history(2.0))[0] == [
        Order("KXGDP-25JUL30-T2.5", YES, parent.STAKE, until=CLOSES)
    ]


def test_no_revision_buys_nothing_however_far_the_nowcast():
    open_ = [_contract("KXGDP-25JUL30-T1.0", 0.50)]
    assert m.step(AT, open_, _params(3.0), _history(2.9))[0] == []


def test_no_signal_buys_nothing_and_notes_nothing():
    open_ = [_contract("KXGDP-25JUL30-T1.0", 0.50)]
    assert m.step(AT, open_, {}, None) == ([], {})
