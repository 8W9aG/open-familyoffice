"""Tests of the measures of the paper on ``kalshi-daily-fade-maker-yield-pool`` (#4021)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kalshi_pool_measures as km  # noqa: E402


def stake(member="a", market="KXCPI-26NOV-T0.1", side="yes", quantity=1.0, points=1.0,
          release="2026-12-10", filled="2026-12-01"):  # fmt: skip
    """A settled position with defaults."""
    return km.Stake(member, market, side, filled, release, quantity, points, points > 0)


def position(day, payout, profit=50.0, quantity=200.0):
    """A replay's position, with the fields that ``stakes`` reads."""
    return SimpleNamespace(
        market="KXFED-26DEC-T4.00", side="no", decided=datetime(2026, 12, day, tzinfo=UTC),
        closes=datetime(2026, 12, 9, 19, tzinfo=UTC), quantity=quantity, payout=payout,
        profit=profit)  # fmt: skip


@pytest.mark.parametrize(("market", "series"), [
    ("KXPAYROLLS-26NOV-T50000", "payrolls"), ("PROLLS-23APR-T1", "payrolls"),
    ("CPI-21AUG-T0.4", "CPI"), ("KXFED-26DEC-T4.00", "Fed"), ("KXGDP-26OCT30-T1.0", "GDP"),
])  # fmt: skip
def test_series_of(market, series):
    assert km.series_of(market) == series


def test_series_of_refuses_an_unknown_market():
    with pytest.raises(ValueError, match="KXRAIN-26"):
        km.series_of("KXRAIN-26")


def test_stakes_divides_by_the_bankroll_at_the_decision():
    times = ["2026-12-02T00:00:00+00:00", "2026-12-03T00:00:00+00:00"]
    rows = km.stakes("a", [position(3, 1.0), position(1, 0.0, -10.0), position(3, None)],
                     times, [0.0, 1.0], 1000.0)  # fmt: skip
    assert len(rows) == 2  # the open position is left out
    assert rows[0] == km.Stake("a", "KXFED-26DEC-T4.00", "no", "2026-12-03", "2026-12-09",
                               0.1, 2.5, True)  # fmt: skip
    # A decision before the first return reads the starting bankroll.
    assert (rows[1].points, rows[1].quantity, rows[1].won) == (-1.0, 0.2, False)


def test_by_event_sums_members_and_orders_by_day():
    rows = [stake(points=2.0), stake("b", points=-1.0), stake(points=0.5),
            stake("b", "KXFED-26DEC-T4.00", release="2026-12-09", points=3.0)]  # fmt: skip
    got = km.by_event(rows)
    assert list(got) == [("Fed", "2026-12-09"), ("CPI", "2026-12-10")]
    assert got["CPI", "2026-12-10"] == {"a": 2.5, "b": -1.0}


def test_evidence():
    got = km.evidence([3.0, 1.0, -1.0, 1.0])
    assert (got["releases"], got["made_money"], got["mean"], got["total"]) == (4, 3, 1.0, 4.0)
    assert got["t"] == pytest.approx(1.0 / (8 / 3) ** 0.5 * 2)
    assert got["without_best"] == {"1": 1.0, "3": -1.0, "5": 0}


def test_evidence_with_no_spread_has_no_t():
    assert km.evidence([1.0, 1.0])["t"] is None


def test_overlap_counts_shared_and_opposite_markets():
    rows = [stake("a", "KXCPI-1", "yes", 3.0), stake("b", "KXCPI-1", "no", 1.0),
            stake("a", "KXCPI-2", "yes", 2.0), stake("b", "KXCPI-2", "yes", 2.0),
            stake("c", "KXCPI-3", "no", 2.0)]  # fmt: skip
    got = km.overlap(rows)
    assert (got["markets"], got["shared"], got["opposite"]) == (3, 2, 1)
    assert got["pairs"]["a|b"] == {"shared": 2, "opposite": 1}
    assert got["pairs"]["a|c"] == {"shared": 0, "opposite": 0}
    assert got["cancelled"] == pytest.approx(0.2)  # one pair, 2 of 10 contracts


def test_worse_fills_charges_the_day_after_the_decision():
    days = ["2026-12-01", "2026-12-02", "2026-12-03"]
    excess = np.array([0.01, 0.02, 0.03])
    rows = [
        stake("a", quantity=0.5),
        stake("b", quantity=1.0),
        stake("a", quantity=9.0, filled="2026-12-03"),
    ]  # after the last period: no charge
    got = km.worse_fills(excess, days, rows, {"a": 2.0})
    assert got == pytest.approx([0.01, 0.01, 0.03])
    assert excess == pytest.approx([0.01, 0.02, 0.03])  # the input is unchanged


def test_crossed_finds_the_link_that_opposite_positions_make():
    rows = []
    for k, (own, other) in enumerate([(1.0, 2.0), (2.0, 4.0), (3.0, 6.0)]):
        day = f"2026-0{k + 1}-10"
        rows += [
            stake("a", f"KXCPI-{k}", "no", points=own, release=day),
            stake("b", f"KXCPI-{k}x", "yes", points=other, release=day),
            stake("a", f"KXCPI-{k}y", "no", points=-5 * own, release=day, filled="2025-12-01"),
            stake("b", f"KXCPI-{k}y", "yes", points=0.0, release=day),
        ]
    rows.append(stake("a", "KXCPI-9", "no", points=99.0, release="2026-09-10"))  # b has none
    got = km.crossed(rows, "a", "b")
    assert (got["opposite"], got["first_earlier"], got["releases"]) == (3, 3, 3)
    assert got["correlation"] == pytest.approx(-1)
    assert got["without_opposite"] == pytest.approx(1)
