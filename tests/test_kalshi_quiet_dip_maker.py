"""Tests for the favourite Kalshi dip maker between releases (draw-1208034031)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_quiet_dip_maker as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, earlier: float, last: float, closes_in: float = 20) -> Contract:
    """A contract with a yes trade at ``earlier`` two days ago and one at ``last`` just now."""
    trades = (
        Trade(AT - timedelta(days=2), earlier, 100, True),
        Trade(AT - timedelta(minutes=30), last, 100, False),
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_bids_only_on_favourites_between_releases_and_caps_until_by_default():
    open_ = [
        _contract("LAST-WEEK", 0.70, 0.60, closes_in=6.9),
        _contract("AT-MIN-DAYS", 0.70, 0.60, closes_in=7.0),
        _contract("NEAR-MIN-DAYS", 0.70, 0.60, closes_in=7.5),
        _contract("YES-FAV", 0.70, 0.50, closes_in=20),
        _contract("YES-LONGSHOT", 0.60, 0.49, closes_in=20),
        _contract("NO-FAV", 0.30, 0.40, closes_in=20),
        _contract("NO-LONGSHOT", 0.45, 0.51, closes_in=20),
        _contract("FAR", 0.70, 0.60, closes_in=30.1),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("NEAR-MIN-DAYS", YES, k.STAKE, limit=0.60, until=AT + timedelta(hours=12)),
        Order("YES-FAV", YES, k.STAKE, limit=0.50, until=AT + timedelta(hours=k.REST)),
        Order("NO-FAV", NO, k.STAKE, limit=0.60, until=AT + timedelta(hours=k.REST)),
    ]
    assert state == "kept"


def test_step_reads_overrides_and_rounds_limit_to_whole_cents():
    three_trades = Contract(
        "ROUNDED",
        "KXCPI",
        AT - timedelta(days=60),
        AT + timedelta(days=5),
        (
            Trade(AT - timedelta(days=3), 0.70, 100, True),
            Trade(AT - timedelta(days=2), 0.65, 100, True),
            Trade(AT - timedelta(minutes=30), 0.6049, 100, False),
        ),
        None,
        None,
    )
    open_ = [
        three_trades,
        _contract("TOO-CLOSE", 0.70, 0.60, closes_in=2),
        _contract("BELOW-LOW", 0.55, 0.44, closes_in=5),
    ]
    orders, _ = k.step(
        AT,
        open_,
        {"min_days": 2, "days_to_close": 10, "low": 0.45, "stake": 0.03, "rest": 6},
    )
    assert orders == [
        Order("ROUNDED", YES, 0.03, limit=0.60, until=AT + timedelta(hours=6)),
    ]
