"""Tests for the favourite-only maker bid after a quiet day's 10c Kalshi move."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading import kalshi_quiet_favourite_vwap_maker as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, before: float, now: float, *, size: float = 100) -> Contract:
    trades = (
        Trade(AT - timedelta(days=1.5), before, size, True),
        Trade(AT - timedelta(days=0.5), now, size, True),
    )
    return Contract(
        market,
        "KXCPI",
        AT - timedelta(days=60),
        AT + timedelta(days=10),
        trades,
        None,
        None,
    )


def test_step_bids_on_favourite_falls_in_both_directions():
    yes_fav = _contract("KXCPI-25MAR-T0.3", 0.70, 0.55)
    no_fav = _contract("KXCPI-25APR-T0.3", 0.25, 0.40)
    empty = Contract(
        "KXCPI-25MAY-T0.3",
        "KXCPI",
        AT - timedelta(days=60),
        AT + timedelta(days=10),
        (),
        None,
        None,
    )
    until = AT + timedelta(hours=24)
    assert k.step(AT, [empty, yes_fav, no_fav], {"stake": 0.05}, "kept") == (
        [
            Order(yes_fav.market, YES, 0.05, limit=0.55, until=until),
            Order(no_fav.market, NO, 0.05, limit=0.60, until=until),
        ],
        "kept",
    )


def test_step_enforces_favourite_band_boundaries_and_rounding():
    # Chosen side is YES (after a fall).
    at_low = _contract("KXCPI-25MAR-T0.1", 0.70, 0.504)
    below_low = _contract("KXCPI-25MAR-T0.2", 0.70, 0.494)
    # Chosen side is NO (after a rise); yes=0.15 => no=0.85, yes=0.14 => no=0.86 (dropped by cap).
    at_cap = _contract("KXCPI-25MAR-T0.3", 0.04, 0.15)
    above_cap_last = Contract(
        "KXCPI-25MAR-T0.4",
        "KXCPI",
        AT - timedelta(days=60),
        AT + timedelta(days=10),
        (
            Trade(AT - timedelta(days=1.5), 0.05, 100, True),
            Trade(AT - timedelta(days=0.6), 0.20, 99, True),
            Trade(AT - timedelta(days=0.5), 0.14, 1, True),
        ),
        None,
        None,
    )
    orders, _ = k.step(AT, [at_low, below_low, at_cap, above_cap_last], {"stake": 0.05})
    assert [(o.market, o.side, o.limit) for o in orders] == [
        (at_low.market, YES, 0.50),
        (at_cap.market, NO, 0.85),
    ]


def test_step_reads_custom_low_cap_and_rest():
    contract = _contract("KXCPI-25MAR-T0.3", 0.75, 0.60)
    orders, _ = k.step(AT, [contract], {"low": 0.61, "stake": 0.05})
    assert orders == []
    # VWAP is inside cap=0.70 so parent emits YES, while the last trade exceeds cap=0.70.
    late_bounce = Contract(
        "KXCPI-25MAR-T0.4",
        "KXCPI",
        AT - timedelta(days=60),
        AT + timedelta(days=10),
        (
            Trade(AT - timedelta(days=1.5), 0.75, 100, True),
            Trade(AT - timedelta(days=0.6), 0.60, 99, True),
            Trade(AT - timedelta(days=0.5), 0.71, 1, True),
        ),
        None,
        None,
    )
    orders, _ = k.step(AT, [late_bounce], {"cap": 0.70, "stake": 0.05})
    assert orders == []
    orders, _ = k.step(AT, [contract], {"low": 0.60, "cap": 0.60, "rest": 12, "stake": 0.05})
    assert orders == [Order(contract.market, YES, 0.05, limit=0.60, until=AT + timedelta(hours=12))]


def test_step_returns_empty_on_no_move_or_release_day():
    still = _contract("KXCPI-25MAR-T0.3", 0.60, 0.60)
    assert k.step(AT, [still], {}, "kept") == ([], "kept")

    fav = _contract("KXCPI-25MAR-T0.3", 0.70, 0.55)
    bar = Bar((AT - timedelta(days=1)).isoformat(), {"released": 1.0})
    params = {SIGNALS: {k.parent.RELEASES[0]: [bar]}}
    assert k.step(AT, [fav], params, "kept") == ([], "kept")
