"""Tests for the base rate's side of Kalshi GDP markets (draw-1227191255)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from statistics import NormalDist

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_base_rate as m

AT = datetime(2025, 5, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # 71 days after AT
GROWTH = (-30.0, 1.0, 2.0, 3.0, 5.0)  # median 2, and median absolute deviation 1


def _bars(growth: tuple[float, ...] = GROWTH) -> list[Bar]:
    """Real GDP from 100, with each quarter's growth at a yearly rate in percent."""
    levels = [100.0]
    for g in growth:
        levels.append(levels[-1] * (1 + g / 100) ** 0.25)
    return [Bar(f"{2000 + n // 4}-{3 * (n % 4) + 1:02d}-01T00:00:00+00:00", {"value": v})
            for n, v in enumerate(levels)]  # fmt: skip


def _params(**extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _bars()}, "quarters": 5, **extra}


def _contract(level: str, price: float | None, closes: datetime = CLOSES,
              age: timedelta = timedelta(hours=1)) -> Contract:  # fmt: skip
    trades = (Trade(AT - age, price, 5, True),) if price is not None else ()
    return Contract(f"KXGDP-25JUL30{level}", "KXGDP", AT - timedelta(days=30), closes, trades,
                    None, None)  # fmt: skip


def _bought(*contracts: Contract, **extra: float) -> list[tuple[str, str, float]]:
    orders, _ = m.step(AT, contracts, _params(**extra))
    return [(o.market.removeprefix("KXGDP-25JUL30"), o.side, o.stake) for o in orders]


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "GDPC1")
    assert (m.QUARTERS, m.MIN_DAYS, m.DAYS_TO_CLOSE, m.FRESH) == (40, 30, 120, 3)
    assert (m.GAP, m.LOW, m.HIGH, m.STAKE) == (0.10, 0.15, 0.85, 0.03)


def test_base_rate_reads_the_median_and_the_spread_around_it():
    # A mean would be -3.8, and a standard deviation 14.7.
    fit = m.base_rate(_bars(), 5)
    assert fit is not None
    assert fit.mean == pytest.approx(2.0)
    assert fit.stdev == pytest.approx(1.4826, abs=1e-4)


def test_base_rate_reads_only_the_newest_quarters():
    fit = m.base_rate(_bars(), 3)  # 2, 3 and 5
    assert fit is not None
    assert (fit.mean, fit.stdev) == (pytest.approx(3.0), pytest.approx(1.4826, abs=1e-4))


def test_base_rate_needs_enough_quarters_and_a_spread():
    assert m.base_rate(_bars(), 6) is None
    flat = [Bar(b.time, {"value": 100.0}) for b in _bars()]
    assert m.base_rate(flat, 5) is None


def test_step_buys_the_side_that_the_base_rate_favours():
    # The base rate of yes is 0.5 at 2.0, and 0.25 at 3.0, one median deviation up.
    assert _bought(_contract("-T2.0", 0.39)) == [("-T2.0", YES, 0.03)]
    assert _bought(_contract("-T3.0", 0.36)) == [("-T3.0", NO, 0.03)]
    assert _bought(_contract("-T2.0", 0.41), _contract("-T3.0", 0.34)) == []


def test_step_buys_at_a_gap_of_exactly_the_least():
    yes = 1 - NormalDist(2.0, m.NORMAL).cdf(2.0)
    assert _bought(_contract("-T2.0", yes - 0.10)) == [("-T2.0", YES, 0.03)]


def test_step_keeps_to_the_price_band():
    assert _bought(_contract("-T2.0", 0.15), _contract("-T2.0", 0.14)) == [("-T2.0", YES, 0.03)]
    # Yes has a chance of 0.98 at -1.0.
    high = _contract("-TN1.0", 0.85), _contract("-TN1.0", 0.86)
    assert _bought(*high) == [("-TN1.0", YES, 0.03)]


def test_step_reads_only_markets_inside_the_window():
    def closing(**after: float) -> Contract:
        return _contract("-T2.0", 0.30, AT + timedelta(**after))

    assert _bought(closing(days=30)) == []
    assert _bought(closing(days=30, seconds=1)) == [("-T2.0", YES, 0.03)]
    assert _bought(closing(days=120)) == [("-T2.0", YES, 0.03)]
    assert _bought(closing(days=120, seconds=1)) == []


def test_step_skips_no_trade_an_old_trade_and_no_threshold():
    old = timedelta(days=3)
    assert _bought(_contract("-T2.0", None), _contract("", 0.30)) == []
    assert _bought(_contract("-T2.0", 0.30, age=old)) == [("-T2.0", YES, 0.03)]
    assert _bought(_contract("-T2.0", 0.30, age=old + timedelta(seconds=1))) == []


def test_step_orders_later_markets_after_a_skipped_one():
    skipped = _contract("-T2.0", None), _contract("-T2.0", 0.30, age=timedelta(days=4))
    assert _bought(*skipped, _contract("-T2.0", 0.30)) == [("-T2.0", YES, 0.03)]


def test_step_without_enough_gdp_places_nothing_and_keeps_its_state():
    c = _contract("-T2.0", 0.30)
    assert m.step(AT, [c], {}, "kept") == ([], "kept")
    assert m.step(AT, [c], {SIGNALS: {m.SIGNAL: _bars()}}, "kept") == ([], "kept")  # 40 needed
    assert m.step(AT, [c], _params(), "kept") == ([Order(c.market, YES, m.STAKE)], "kept")


def test_step_honours_each_parameter():
    c = _contract("-T2.0", 0.30)  # a gap of 0.20, 71 days before the close
    assert _bought(c, stake=0.05) == [("-T2.0", YES, 0.05)]
    for name, value in {"min_days": 71, "days_to_close": 70, "fresh": 0, "gap": 0.21,
                        "low": 0.31, "high": 0.29, "quarters": 6}.items():  # fmt: skip
        assert _bought(c, **{name: value}) == [], name
