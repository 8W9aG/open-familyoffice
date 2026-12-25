"""Tests for the Kalshi dip bid that sells five days later (draw-1204213705)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_dip_bounce as k
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as parent

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, earlier: float, last: float, closes_in: float = 20) -> Contract:
    """A contract with a yes trade at ``earlier`` two days ago and one at ``last`` just now."""
    trades = (
        Trade(AT - timedelta(days=2), earlier, 100, True),
        Trade(AT - timedelta(minutes=30), last, 100, False),
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_bids_at_the_low_of_each_side_and_sells_after_hold_by_default():
    open_ = [
        _contract("YES-LOW", 0.50, 0.40),
        _contract("NO-LOW", 0.40, 0.70),
        _contract("FAR", 0.50, 0.40, closes_in=31),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("YES-LOW", YES, parent.STAKE, limit=0.40, hold=k.HOLD),
        Order("NO-LOW", NO, parent.STAKE, limit=0.30, hold=k.HOLD),
    ]
    assert state == "kept"


def test_step_reads_hold_and_the_parent_parameters():
    open_ = [_contract("A", 0.50, 0.40), _contract("B", 0.50, 0.10)]
    orders, _ = k.step(AT, open_, {"hold": 2, "stake": 0.05, "low": 0.05})
    assert orders == [
        Order("A", YES, 0.05, limit=0.40, hold=2.0),
        Order("B", YES, 0.05, limit=0.10, hold=2.0),
    ]


def test_step_skips_a_contract_with_no_trades():
    empty = Contract("EMPTY", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=20),
                     (), None, None)  # fmt: skip
    assert k.step(AT, [empty], {})[0] == []


def test_step_bids_at_the_last_trade_in_whole_cents():
    trades = (
        Trade(AT - timedelta(days=3), 0.50, 100, True),
        Trade(AT - timedelta(days=2), 0.45, 100, True),
        Trade(AT - timedelta(minutes=30), 0.4049, 100, False),
    )
    c = Contract("THREE", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=20),
                 trades, None, None)  # fmt: skip
    assert k.step(AT, [c], {})[0] == [Order("THREE", YES, parent.STAKE, limit=0.40, hold=k.HOLD)]
