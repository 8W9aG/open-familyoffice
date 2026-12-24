"""Tests for the Kalshi ladder arbitrage strategy's daily choice (draw-1203133945)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_ladder_arbitrage as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(
    market: str,
    price: float | None,
    closes_in: float = 30,
    days_ago: float = 1,
    series: str = "KXFED",
) -> Contract:
    trades = () if price is None else (Trade(AT - timedelta(days=days_ago), price, 10, True),)
    return Contract(market, series, AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_threshold_reads_the_id():
    assert k.threshold("KXFED-25DEC-T4.25") == 4.25
    assert k.threshold("PROLLS-23MAR-T100000") == 100000
    assert k.threshold("CPI-21AUG-TN0.1") == -0.1
    assert k.threshold("KXCPI-26DEC-B0.2") is None
    assert k.threshold("KXFED-25DEC-T") is None


def test_pairs_takes_gaps_at_and_past_the_edge():
    ladder = [(1.0, "A", 0.40), (2.0, "B", 0.45)]
    assert k.pairs(ladder, 0.05) == [("A", "B")]  # 0.45 − 0.40 is 0.05 after rounding
    assert k.pairs([(1.0, "A", 0.40), (2.0, "B", 0.44)], 0.05) == []
    assert k.pairs([(1.0, "A", 0.45), (2.0, "B", 0.40)], 0.05) == []  # in order
    assert k.pairs([(2.0, "B", 0.45), (1.0, "A", 0.40)], 0.05) == [("A", "B")]  # any order in


def test_pairs_needs_two_thresholds():
    assert k.pairs([(1.0, "A", 0.40), (1.0, "B", 0.60)], 0.05) == []


def test_pairs_takes_the_largest_gap_first_and_each_market_once():
    # D−A is the largest gap, at 0.45, so A and D go first; C−B, at 0.1, is next.
    ladder = [(1.0, "A", 0.30), (2.0, "B", 0.50), (3.0, "C", 0.60), (4.0, "D", 0.75)]
    assert k.pairs(ladder, 0.05) == [("A", "D"), ("B", "C")]
    # B's gap with A is the larger, so C, which only B could pair, is left out.
    assert k.pairs([(1.0, "A", 0.30), (2.0, "B", 0.50), (3.0, "C", 0.45)], 0.05) == [("A", "B")]


def test_step_pairs_within_each_ladder_near_its_close():
    open_ = [
        _contract("FED-T1", 0.40),
        _contract("FED-T2", 0.50),
        _contract("NOID", 0.90),  # no threshold in its id
        _contract("FED-T3", None),  # no trade yet
        _contract("FAR-T1", 0.40, closes_in=93),
        _contract("FAR-T2", 0.50, closes_in=93),
        _contract("EDGE-T1", 0.40, closes_in=92),
        _contract("EDGE-T2", 0.50, closes_in=92),
        _contract("CPI-T2", 0.60, series="KXCPI"),  # another series' ladder: not paired with FED
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("FED-T1", YES, k.STAKE), Order("FED-T2", NO, k.STAKE),
        Order("EDGE-T1", YES, k.STAKE), Order("EDGE-T2", NO, k.STAKE),
    ]  # fmt: skip
    assert state == "kept"


def test_step_reads_only_fresh_prices():
    stale = [_contract("S-T1", 0.40, days_ago=3.5), _contract("S-T2", 0.50)]
    assert k.step(AT, stale, {})[0] == []
    edge = [_contract("E-T1", 0.40, days_ago=3), _contract("E-T2", 0.50)]
    assert k.step(AT, edge, {})[0] == [Order("E-T1", YES, k.STAKE), Order("E-T2", NO, k.STAKE)]


def test_step_reads_its_parameters():
    open_ = [
        _contract("P-T1", 0.40, closes_in=20, days_ago=1.5),
        _contract("P-T2", 0.50, closes_in=20),
    ]
    assert k.step(AT, open_, {"gap": 0.11})[0] == []
    assert k.step(AT, open_, {"fresh": 1})[0] == []
    assert k.step(AT, open_, {"days_to_close": 10})[0] == []
    assert k.step(AT, open_, {"stake": 0.05})[0] == [
        Order("P-T1", YES, 0.05),
        Order("P-T2", NO, 0.05),
    ]
