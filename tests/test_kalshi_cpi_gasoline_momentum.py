"""Tests for the Kalshi CPI momentum rule with a gasoline filter (draw-1204125924)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_cpi_gasoline_momentum as k

AT = datetime(2025, 3, 20, tzinfo=UTC)
MONTH = (2025, 3)


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value})


def _gas(change: float, newest: str = "2025-03-17") -> list[Bar]:
    return [_bar("2025-03-03", 3.0), _bar("2025-03-10", 3.0), _bar(newest, 3.0 + change)]


def _contract(market: str, before: float, now: float, *, closes_in: float = 10,
              before_age: float = 8, now_age: float = 1 / 24) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=before_age), before, 5, True),
              Trade(AT - timedelta(days=now_age), now, 5, True))  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.GASOLINE: bars}, **more}


def test_reference_month_reads_the_month_from_the_market_id():
    assert k.reference_month("KXCPI-25MAR-T0.3") == (2025, 3)
    assert k.reference_month("CPI-22JUN-T0.6") == (2022, 6)
    assert k.reference_month("KXCPI") is None
    assert k.reference_month("KXCPI-25XYZ-T0.3") is None


def test_gasoline_change_is_the_newest_weekly_change_in_the_month_or_before():
    assert k.gasoline_change(_gas(0.05), MONTH, AT, 8) == pytest.approx(0.05)
    assert k.gasoline_change(_gas(-0.05), MONTH, AT, 8) < 0
    # A value dated after the month is not read: the change is the one before it.
    after = [*_gas(0.05), _bar("2025-04-07", 9.0)]
    assert k.gasoline_change(after, MONTH, datetime(2025, 3, 24, tzinfo=UTC), 8) > 0


def test_gasoline_change_is_zero_when_old_or_short():
    assert k.gasoline_change(_gas(0.05), MONTH, AT + timedelta(days=6), 8) == 0.0
    assert k.gasoline_change(_gas(0.05), MONTH, AT + timedelta(days=5), 8) > 0  # 8 days old
    assert k.gasoline_change(_gas(0.05)[-1:], MONTH, AT, 8) == 0.0
    assert k.gasoline_change([], MONTH, AT, 8) == 0.0
    naive = [Bar("2025-03-10", {"value": 3.0}), Bar("2025-03-17", {"value": 3.1})]
    assert k.gasoline_change(naive, MONTH, AT, 8) > 0


def test_step_follows_a_move_only_when_gasoline_moved_the_same_way():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.60), _contract("KXCPI-25MAR-T0.4", 0.60, 0.40)]
    orders, state = k.step(AT, open_, _params(_gas(0.05)), "kept")
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, k.STAKE)]
    assert state == "kept"
    orders, _ = k.step(AT, open_, _params(_gas(-0.05)), None)
    assert orders == [Order("KXCPI-25MAR-T0.4", NO, k.STAKE)]
    orders, _ = k.step(AT, open_, _params(_gas(0.0)), None)
    assert orders == []
    orders, _ = k.step(AT, open_, {}, None)
    assert orders == []


def test_step_skips_markets_as_the_move_rule_does():
    open_ = [
        _contract("KXCPI-25MAR-T0.1", 0.40, 0.60, closes_in=31),
        _contract("KXCPI-25MAR-T0.2", 0.40, 0.60, now_age=2),
        _contract("KXCPI-25MAR-T0.5", 0.40, 0.60, before_age=6),
        _contract("KXCPI-25MAR-T0.6", 0.50, 0.55),
        _contract("KXCPI", 0.40, 0.60),
        Contract("KXCPI-25MAR-T0.7", "KXCPI", AT, AT + timedelta(days=5), (), None, None),
    ]
    orders, _ = k.step(AT, open_, _params(_gas(0.05)), None)
    assert orders == []


def test_step_reads_its_parameters():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.50, closes_in=40, before_age=3, now_age=2)]
    params = _params(_gas(0.05), days_to_close=45, lookback=3, fresh=3, move=0.1, cap=0.5,
                     stake=0.05, gas_age=3)  # fmt: skip
    orders, _ = k.step(AT, open_, params, None)
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, 0.05)]
    params["gas_age"] = 2
    assert k.step(AT, open_, params, None)[0] == []


def test_reference_month_reads_an_id_with_no_threshold():
    assert k.reference_month("CPI-22JUN") == (2022, 6)


def test_gasoline_change_leaves_out_a_later_two_digit_month():
    bars = [_bar("2025-09-15", 3.0), _bar("2025-09-22", 3.1), _bar("2025-10-06", 2.0)]
    assert k.gasoline_change(bars, (2025, 9), datetime(2025, 9, 29, tzinfo=UTC), 8) > 0


def test_step_reads_the_last_trade_and_goes_on_after_a_skipped_market():
    three = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    three = Contract(three.market, three.series, three.opened, three.closes,
                     (three.trades[0], Trade(AT - timedelta(days=3), 0.42, 5, True),
                      three.trades[1]), None, None)  # fmt: skip
    stale_first = Contract("KXCPI-25MAR-T0.2", "KXCPI", AT - timedelta(days=60),
                           AT + timedelta(days=5),
                           (Trade(AT - timedelta(days=9), 0.40, 5, True),
                            Trade(AT - timedelta(days=5), 0.60, 5, True),
                            Trade(AT - timedelta(days=4), 0.61, 5, True)), None, None)  # fmt: skip
    orders, _ = k.step(AT, [stale_first, _contract("KXCPI", 0.4, 0.6), three],
                       _params(_gas(0.05)), None)  # fmt: skip
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, k.STAKE)]


def test_step_reads_its_cap():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.60)]
    assert k.step(AT, open_, _params(_gas(0.05), cap=0.55), None)[0] == []
