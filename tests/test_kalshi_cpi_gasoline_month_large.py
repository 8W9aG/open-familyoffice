"""Tests for the Kalshi CPI rule that needs a large gasoline change (draw-1223034523)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_gasoline_month_momentum as signed
from open_familyoffice.strategies.kalshi.trading import kalshi_cpi_gasoline_month_large as k

AT = datetime(2025, 3, 20, tzinfo=UTC)
RISE, FALL = "KXCPI-25MAR-T0.3", "KXCPI-25MAR-T0.4"


def _year(year: int, feb: float, mar: float) -> list[Bar]:
    return [Bar(f"{year}-02-03T00:00:00+00:00", {"value": feb}),
            Bar(f"{year}-03-03T00:00:00+00:00", {"value": mar})]  # fmt: skip


def _params(now: float, **more: float) -> dict:
    """March didn't change in 2024, rose by 50% in 2023, and rose by ``now`` in 2025."""
    bars = [*_year(2023, 2.0, 3.0), *_year(2024, 2.0, 2.0), *_year(2025, 4.0, 4.0 * (1 + now))]
    return {SIGNALS: {signed.GASOLINE: bars}, "years": 1, **more}


def _open() -> list[Contract]:
    """One market that rose by 22c in the week, and one that fell by 22c."""
    return [
        Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10),
                 (Trade(AT - timedelta(days=8), before, 5, True),
                  Trade(AT - timedelta(hours=1), now, 5, True)), None, None)
        for market, before, now in ((RISE, 0.40, 0.62), (FALL, 0.60, 0.38))
    ]  # fmt: skip


@pytest.mark.parametrize(("now", "market", "side"), [(0.02, RISE, YES), (-0.02, FALL, NO)])
def test_step_follows_a_move_that_a_large_gasoline_change_agrees_with(now, market, side):
    orders, state = k.step(AT, _open(), _params(now), "kept")
    assert orders == [Order(market, side, signed.STAKE)]
    assert state == "kept"


@pytest.mark.parametrize("now", [0.01, -0.01])
def test_step_skips_a_small_gasoline_change_that_the_revised_unit_takes(now):
    assert len(signed.step(AT, _open(), _params(now))[0]) == 1
    assert k.step(AT, _open(), _params(now), "kept") == ([], "kept")


def test_min_change_is_a_parameter_and_its_own_size_passes():
    exact = signed.gasoline_change(_params(0.03)[SIGNALS][signed.GASOLINE], (2025, 3), 1)
    assert len(k.step(AT, _open(), _params(0.03, min_change=exact))[0]) == 1
    assert k.step(AT, _open(), _params(0.03, min_change=exact + 1e-9))[0] == []


def test_step_reads_ten_past_years_by_default():
    params = _params(0.02)
    del params["years"]
    # The mean of 2023's +50% and 2024's 0% makes 2025's change a fall of 23%.
    assert [o.side for o in k.step(AT, _open(), params)[0]] == [NO]


def test_step_gives_no_order_without_gasoline():
    assert k.step(AT, _open(), {}, "kept") == ([], "kept")


def test_large_is_false_with_no_reference_month_or_no_known_change():
    bars = _params(0.03)[SIGNALS][signed.GASOLINE]
    assert k.large(bars, RISE, 1, 0.015)
    assert not k.large(bars, "KXCPI", 1, 0.015)
    assert not k.large(bars, "KXCPI-25JUN-T0.3", 1, 0.015)
