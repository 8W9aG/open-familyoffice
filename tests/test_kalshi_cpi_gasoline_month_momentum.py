"""Tests for the Kalshi CPI momentum rule with a monthly gasoline filter (draw-1211192507)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_gasoline_month_momentum as k

AT = datetime(2025, 3, 20, tzinfo=UTC)
MONTH = (2025, 3)


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value})


def _year(year: int, feb: float, mar: float) -> list[Bar]:
    """Two bars in February and two in March of a year, at the given means."""
    return [_bar(f"{year}-02-03", feb - 0.1), _bar(f"{year}-02-17", feb + 0.1),
            _bar(f"{year}-03-03", mar), _bar(f"{year}-03-10", mar)]  # fmt: skip


def _gas(now: float, past: float = 0.01) -> list[Bar]:
    """Two past years whose March rose by ``past``, and 2025's March by ``now`` over February."""
    return [*_year(2023, 3.0, 3.0 * (1 + past)), *_year(2024, 2.0, 2.0 * (1 + past)),
            *_year(2025, 4.0, 4.0 * (1 + now))]  # fmt: skip


def _contract(market: str, before: float, now: float, *, closes_in: float = 10,
              before_age: float = 8, now_age: float = 1 / 24) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=before_age), before, 5, True),
              Trade(AT - timedelta(days=now_age), now, 5, True))  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.GASOLINE: bars}, **more}


def test_monthly_means_average_each_month_s_bars():
    means = k.monthly_means(_year(2025, 4.0, 4.2))
    assert means == {(2025, 2): pytest.approx(4.0), (2025, 3): pytest.approx(4.2)}
    assert k.monthly_means([]) == {}


def test_gasoline_change_is_the_month_s_change_less_the_past_years_mean():
    assert k.gasoline_change(_gas(0.03), MONTH, 10) == pytest.approx(0.02)
    assert k.gasoline_change(_gas(0.005), MONTH, 10) == pytest.approx(-0.005)
    # A rise that is less than the usual rise for the month is a fall once adjusted.
    assert k.gasoline_change(_gas(0.0), MONTH, 10) < 0


def test_gasoline_change_reads_only_the_given_number_of_past_years():
    bars = [*_year(2023, 3.0, 3.3), *_year(2024, 2.0, 2.02), *_year(2025, 4.0, 4.0)]
    # One year back reads 2024's +1% alone; two years back also reads 2023's +10%.
    assert k.gasoline_change(bars, MONTH, 1) == pytest.approx(-0.01)
    assert k.gasoline_change(bars, MONTH, 2) == pytest.approx(-0.055)


def test_gasoline_change_is_none_without_the_months_or_a_past_year():
    assert k.gasoline_change(_gas(0.03)[:-2], MONTH, 10) is None  # no March 2025 bar
    no_feb = [b for b in _gas(0.03) if not b.time.startswith("2025-02")]
    assert k.gasoline_change(no_feb, MONTH, 10) is None
    assert k.gasoline_change(_year(2025, 4.0, 4.2), MONTH, 10) is None  # no past year
    assert k.gasoline_change([], MONTH, 10) is None


def test_gasoline_change_in_january_reads_the_december_before():
    bars = [_bar("2023-12-04", 3.0), _bar("2024-01-08", 3.0),
            _bar("2024-12-02", 3.0), _bar("2025-01-06", 3.3)]  # fmt: skip
    assert k.gasoline_change(bars, (2025, 1), 10) == pytest.approx(0.1)


def test_step_follows_a_move_only_when_the_month_s_gasoline_agreed():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.60), _contract("KXCPI-25MAR-T0.4", 0.60, 0.40)]
    orders, state = k.step(AT, open_, _params(_gas(0.03)), "kept")
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, k.STAKE)]
    assert state == "kept"
    orders, _ = k.step(AT, open_, _params(_gas(0.0)), None)
    assert orders == [Order("KXCPI-25MAR-T0.4", NO, k.STAKE)]
    orders, _ = k.step(AT, open_, _params(_gas(0.01)), None)  # exactly the usual change
    assert orders == []
    assert k.step(AT, open_, {}, None)[0] == []


def test_step_skips_markets_as_the_move_rule_does():
    open_ = [
        _contract("KXCPI-25MAR-T0.1", 0.40, 0.60, closes_in=31),
        _contract("KXCPI-25MAR-T0.2", 0.40, 0.60, now_age=2),
        _contract("KXCPI-25MAR-T0.5", 0.40, 0.60, before_age=6),
        _contract("KXCPI-25MAR-T0.6", 0.50, 0.55),
        _contract("KXCPI", 0.40, 0.60),
        Contract("KXCPI-25MAR-T0.7", "KXCPI", AT, AT + timedelta(days=5), (), None, None),
        _contract("KXCPI-25MAR-T0.8", 0.40, 0.60),
    ]
    orders, _ = k.step(AT, open_, _params(_gas(0.03)), None)
    assert orders == [Order("KXCPI-25MAR-T0.8", YES, k.STAKE)]


def test_step_reads_its_parameters():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.50, closes_in=40, before_age=3, now_age=2)]
    params = _params(_gas(0.03), days_to_close=45, lookback=3, fresh=3, move=0.1, cap=0.5,
                     stake=0.05, years=10)  # fmt: skip
    assert k.step(AT, open_, params, None)[0] == [Order("KXCPI-25MAR-T0.3", YES, 0.05)]
    assert k.step(AT, open_, {**params, "cap": 0.45}, None)[0] == []
    # Two past years average 0%; one past year, 2024's +10%, makes 2025's +3% a fall.
    bars = [*_year(2023, 3.0, 2.7), *_year(2024, 2.0, 2.2), *_year(2025, 4.0, 4.12)]
    assert k.step(AT, open_, {**params, SIGNALS: {k.GASOLINE: bars}}, None)[0] != []
    assert k.step(AT, open_, {**params, SIGNALS: {k.GASOLINE: bars}, "years": 1}, None)[0] == []


def test_step_reads_the_last_trade_and_the_price_a_lookback_ago():
    three = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    three = Contract(three.market, three.series, three.opened, three.closes,
                     (three.trades[0], Trade(AT - timedelta(days=3), 0.42, 5, True),
                      three.trades[1]), None, None)  # fmt: skip
    assert k.step(AT, [three], _params(_gas(0.03)), None)[0] == [
        Order("KXCPI-25MAR-T0.3", YES, k.STAKE)
    ]


def test_gasoline_change_skips_a_past_year_with_only_one_of_its_months():
    # 2023 has March but no February, so only 2024's +1% is the seasonal part.
    bars = [_bar("2023-03-06", 9.0), *_year(2024, 2.0, 2.02), *_year(2025, 4.0, 4.12)]
    assert k.gasoline_change(bars, MONTH, 10) == pytest.approx(0.02)


def test_step_keeps_a_market_at_the_edge_of_its_window_and_freshness():
    edge = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60, closes_in=30, now_age=1)
    assert k.step(AT, [edge], _params(_gas(0.03)), None)[0] == [
        Order("KXCPI-25MAR-T0.3", YES, k.STAKE)
    ]
