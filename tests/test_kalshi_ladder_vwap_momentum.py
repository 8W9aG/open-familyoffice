"""Tests for the Kalshi weekly momentum that its ladder confirms (draw-1216233811)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_ladder_vwap_momentum as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _trade(age: float, price: float, size: float = 100) -> Trade:
    return Trade(AT - timedelta(days=age), price, size, True)


def _contract(market: str, before: float, now: float, *, closes_in: float = 10,
              size: float = 100) -> Contract:  # fmt: skip
    trades = (_trade(10, before, size), _trade(3, now, size))
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_ladder_takes_the_threshold_off_the_id():
    assert k.ladder("KXFED-25DEC-T4.25") == "KXFED-25DEC"
    assert k.ladder("KXCPI-25JAN-TN0.1") == "KXCPI-25JAN"
    assert k.ladder("KXCPI-25JAN-B0.3") is None


def test_step_follows_a_move_only_when_the_rest_of_its_ladder_agrees():
    open_ = [
        # Ladder A rose: its large rise is followed.
        _contract("A-T1", 0.40, 0.60),
        _contract("A-T2", 0.20, 0.25),
        _contract("A-T3", 0.70, 0.68),
        # Ladder B fell on the whole: its fall is followed, its rise is not.
        _contract("B-T1", 0.60, 0.40),
        _contract("B-T2", 0.30, 0.05),
        _contract("B-T3", 0.40, 0.55),
        # Ladder H rose on the whole: its large fall is not followed.
        _contract("H-T1", 0.70, 0.50),
        _contract("H-T2", 0.20, 0.30),
        _contract("H-T3", 0.30, 0.35),
        # Ladder C: the others' mean change is 0 to the digit, so neither side is bought.
        _contract("C-T1", 0.40, 0.60),
        _contract("C-T2", 0.30, 0.40),
        _contract("C-T3", 0.50, 0.40),
        # Ladder D: the only other market traded too little, so it isn't read.
        _contract("D-T1", 0.40, 0.60),
        _contract("D-T2", 0.30, 0.40, size=99),
        # A market alone in its ladder, and one with no threshold, are not bought.
        _contract("E-T1", 0.40, 0.60),
        _contract("F-B1", 0.40, 0.60),
        _contract("F-T1", 0.30, 0.40),
        # Ladder G: a far market isn't bought, but its change counts for one in the window.
        _contract("G-T2", 0.40, 0.60, closes_in=30.1),
        _contract("G-T1", 0.40, 0.60, closes_in=30),  # the last day of the window
        # Ladder J: the others' mean change is 0, so a fall isn't followed either.
        _contract("J-T1", 0.60, 0.40),
        _contract("J-T2", 0.30, 0.40),
        _contract("J-T3", 0.50, 0.40),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("A-T1", YES, k.STAKE),
        Order("B-T1", NO, k.STAKE),
        Order("G-T1", YES, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_each_parameter():
    open_ = [
        _contract("A-T1", 0.40, 0.55, closes_in=50, size=10),
        _contract("A-T2", 0.20, 0.25, closes_in=50, size=10),
    ]
    params = {"days_to_close": 60, "lookback": 7, "min_contracts": 10, "move": 0.15,
              "cap": 0.90, "stake": 0.05}  # fmt: skip
    assert k.step(AT, open_, params) == ([Order("A-T1", YES, 0.05)], None)
    assert k.step(AT, open_, {**params, "min_contracts": 11}) == ([], None)
    assert k.step(AT, open_, {**params, "move": 0.16}) == ([], None)
    assert k.step(AT, open_, {**params, "cap": 0.50}) == ([], None)
    assert k.step(AT, open_, {**params, "days_to_close": 40}) == ([], None)
    assert k.step(AT, open_, {**params, "lookback": 2}) == ([], None)


def test_step_reads_the_week_before_from_its_own_span_only():
    # A trade 16 days old is before both spans, so the move is only +0.10.
    trades = (_trade(16, 0.10, 1000), _trade(10, 0.50), _trade(3, 0.60))
    old = Contract("I-T1", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10),
                   trades, None, None)  # fmt: skip
    assert k.step(AT, [old, _contract("I-T2", 0.20, 0.25)], {}) == ([], None)
