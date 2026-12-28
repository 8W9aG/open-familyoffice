"""Tests for the lagged yield-curve side of Kalshi GDP markets (draw-1228092514)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_yield_curve as m

AT = datetime(2025, 5, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # target quarter 2025-04-01; lag-2 is 2024-10-01


def _bars(*pairs: tuple[str, float]) -> list[Bar]:
    return [Bar(f"{day}T00:00:00+00:00", {"value": value}) for day, value in pairs]


def _contract(
    suffix: str,
    price: float | None,
    closes: datetime = CLOSES,
) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(
        f"KXGDP-25JUL30{suffix}",
        "KXGDP",
        AT - timedelta(days=30),
        closes,
        trades,
        None,
        None,
    )


def _bought(
    bars: list[Bar] | None,
    *contracts: Contract,
    **extra: float,
) -> list[tuple[str, str, float]]:
    params: dict = {SIGNALS: {m.SIGNAL: bars}, **extra}
    orders, _ = m.step(AT, contracts, params)
    return [(o.market.removeprefix("KXGDP-25JUL30"), o.side, o.stake) for o in orders]


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "T10Y3M")
    assert (m.LAG_QUARTERS, m.INVERT, m.STEEP) == (2, 0.0, 1.5)
    assert (m.DAYS_TO_CLOSE, m.LOW, m.HIGH, m.STAKE) == (90, 0.15, 0.85, 0.03)
    assert (m.MONTHS_PER_QUARTER, m.MONTHS_PER_YEAR) == (3, 12)


@pytest.mark.parametrize(
    ("first", "lag", "expected"),
    [
        ("2025-01-01", 2, "2024-07-01"),
        ("2025-04-01", 2, "2024-10-01"),
        ("2025-07-01", 2, "2025-01-01"),
        ("2025-10-01", 2, "2025-04-01"),
        ("2025-04-01", 1, "2025-01-01"),
        ("2025-04-01", 4, "2024-04-01"),
    ],
)
def test_lagged_quarter_start(first: str, lag: int, expected: str):
    assert m.lagged_quarter_start(first, lag) == expected


def test_quarter_mean_includes_only_lagged_quarter_boundaries():
    bars = _bars(
        ("2024-09-30", 99.0),  # day before Q4 2024
        ("2024-10-01", 1.0),  # start of Q4 2024 (included)
        ("2024-12-31", 3.0),  # end of Q4 2024 (included)
        ("2025-01-01", 99.0),  # start of Q1 2025 (excluded)
    )
    assert m.quarter_mean(bars, "2025-04-01", 2) == pytest.approx(2.0)


def test_quarter_mean_returns_none_when_empty_or_missing():
    assert m.quarter_mean(None, "2025-04-01", 2) is None
    assert m.quarter_mean([], "2025-04-01", 2) is None
    outside = _bars(("2024-09-30", 1.0), ("2025-01-01", 2.0))
    assert m.quarter_mean(outside, "2025-04-01", 2) is None


def test_side_of_thresholds_and_neutral_zone():
    assert m.side_of(None, 0.0, 1.5) is None
    assert m.side_of(-0.5, 0.0, 1.5) == NO
    assert m.side_of(0.0, 0.0, 1.5) == NO
    assert m.side_of(0.01, 0.0, 1.5) is None
    assert m.side_of(1.49, 0.0, 1.5) is None
    assert m.side_of(1.5, 0.0, 1.5) == YES
    assert m.side_of(2.2, 0.0, 1.5) == YES


def test_step_buys_no_on_inverted_and_yes_on_steep():
    inverted = _bars(("2024-11-15", -0.25))
    steep = _bars(("2024-11-15", 1.75))
    neutral = _bars(("2024-11-15", 0.75))
    c = _contract("-T2.0", 0.50)
    assert _bought(inverted, c) == [("-T2.0", NO, 0.03)]
    assert _bought(steep, c) == [("-T2.0", YES, 0.03)]
    assert _bought(neutral, c) == []


def test_step_respects_price_band_boundaries():
    steep = _bars(("2024-11-15", 1.50))
    assert _bought(steep, _contract("-T2.0", 0.15), _contract("-T2.0", 0.14)) == [
        ("-T2.0", YES, 0.03)
    ]
    assert _bought(steep, _contract("-T2.0", 0.85), _contract("-T2.0", 0.86)) == [
        ("-T2.0", YES, 0.03)
    ]
    inverted = _bars(("2024-11-15", 0.0))
    # For NO side, side_price(NO) == 1 - yes_price.
    assert _bought(inverted, _contract("-T2.0", 0.85), _contract("-T2.0", 0.86)) == [
        ("-T2.0", NO, 0.03)
    ]
    assert _bought(inverted, _contract("-T2.0", 0.15), _contract("-T2.0", 0.14)) == [
        ("-T2.0", NO, 0.03)
    ]
    # Asymmetric band distinguishes side_price(YES) from 1 - yes_price.
    assert _bought(steep, _contract("-T2.0", 0.25), low=0.20, high=0.70) == [("-T2.0", YES, 0.03)]
    assert _bought(steep, _contract("-T2.0", 0.75), low=0.20, high=0.70) == []


def test_step_respects_horizon_and_skips_invalid_contracts():
    steep = _bars(("2024-11-15", 2.0))
    at_horizon = _contract("-T2.0", 0.50, AT + timedelta(days=90))
    past_horizon = _contract("-T2.0", 0.50, AT + timedelta(days=90, seconds=1))
    assert _bought(steep, at_horizon, past_horizon) == [("-T2.0", YES, 0.03)]

    skipped = (_contract("-T2.0", None), _contract("", 0.50))
    assert _bought(steep, *skipped, _contract("-T2.5", 0.50)) == [("-T2.5", YES, 0.03)]


def test_step_handles_missing_signals_and_preserves_state():
    c = _contract("-T2.0", 0.50)
    assert m.step(AT, [c], {}, "kept") == ([], "kept")
    steep = _bars(("2024-11-15", 2.0))
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: steep}}, "kept") == (
        [Order(c.market, YES, m.STAKE)],
        "kept",
    )


def test_step_honours_all_parameters():
    bars = _bars(("2024-11-15", 1.60), ("2025-02-15", 0.50))
    c = _contract("-T2.0", 0.50)  # closes 71 days after AT
    assert _bought(bars, c, stake=0.05) == [("-T2.0", YES, 0.05)]
    for name, value in {
        "days_to_close": 70,
        "lag_quarters": 1,
        "steep": 1.70,
        "low": 0.51,
        "high": 0.49,
    }.items():
        assert _bought(bars, c, **{name: value}) == [], name
    assert _bought(_bars(("2024-11-15", 0.20)), c, invert=0.20) == [("-T2.0", NO, 0.03)]
