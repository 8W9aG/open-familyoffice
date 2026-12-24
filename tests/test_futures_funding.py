"""Futures post no capital in the harness: cash earns the bill, and no financing applies (#1129)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.evaluation.harness import Market, benchmark_runs, simulate
from tests.test_financing import PRICED
from tests.test_harness import CAPITAL, FREE


def _market(days=4):
    """A flat future alongside a rising stock, with a 0.05% daily bill rate."""
    times = [datetime(2024, 1, 30, tzinfo=UTC) + timedelta(days=d) for d in range(days)]
    closes = {
        "GC": {t: 2000.0 * 1.02**i for i, t in enumerate(times)},
        "SPY": {t: 100.0 * 1.01**i for i, t in enumerate(times)},
    }
    ends, empty = times[1:], {t: {} for t in closes}
    return Market(
        times,
        closes,
        empty,
        dict(empty),
        cash=dict.fromkeys(ends, 0.0005),
        multipliers={"GC": 100.0},
    )


def test_a_futures_position_earns_the_bill_rate_on_the_whole_book():
    m = _market()
    long_run = simulate(m, lambda _n, _w: {"GC": 1.0}, FREE, CAPITAL)
    assert long_run.returns[0] == pytest.approx(0.02 + 0.0005)
    short_run = simulate(m, lambda _n, _w: {"GC": -1.0}, FREE, CAPITAL)
    assert short_run.returns[0] == pytest.approx(-0.02 + 0.0005)
    levered = simulate(m, lambda _n, _w: {"GC": 2.0}, FREE, CAPITAL)
    assert levered.returns[0] == pytest.approx(0.04 + 0.0005)
    mixed = simulate(m, lambda _n, _w: {"GC": 1.0, "SPY": 0.6}, FREE, CAPITAL)
    assert mixed.returns[0] == pytest.approx(0.02 + 0.6 * 0.01 + 0.4 * 0.0005)


def test_a_future_pays_no_margin_spread_and_no_borrow_fee():
    m = _market()
    for target in ({"GC": -1.0}, {"GC": 2.0}, {"GC": 1.5, "SPY": 1.0}):
        run = simulate(m, lambda _n, _w, t=target: t, PRICED, CAPITAL)
        assert run.financing == 0.0, target
    # Funded holdings still pay margin spread above 1x and borrow fee on shorts.
    funded_levered = simulate(m, lambda _n, _w: {"GC": 1.0, "SPY": 1.5}, PRICED, CAPITAL)
    funded_short = simulate(m, lambda _n, _w: {"GC": 1.0, "SPY": -0.5}, PRICED, CAPITAL)
    assert funded_levered.financing > 0.0 and funded_short.financing > 0.0


def test_buy_and_hold_resizes_a_future_while_letting_a_stock_drift():
    m = _market()
    flat_gc = dict.fromkeys(m.times, 2000.0)
    m = Market(
        m.times,
        {"GC": flat_gc, "SPY": m.closes["SPY"]},
        m.dividends,
        m.spreads,
        cash=m.cash,
        multipliers=m.multipliers,
    )
    # Single future: monthly horizon lets the weight drift on Jan 31, then resizes on Feb 1.
    monthly = benchmark_runs(m, ["GC"], FREE, CAPITAL, "monthly")
    drifted = 1 / 1.0005
    assert [h["GC"] for h in monthly[0].held] == pytest.approx([1.0, drifted, 1.0])
    # Mixed universe: buy and hold resizes the future and lets the stock drift.
    mixed = benchmark_runs(m, ["GC", "SPY"], FREE, CAPITAL)[0]
    gross = 0.5 * 0.01 + 0.5 * 0.0005
    assert mixed.held[1] == pytest.approx({"GC": 0.5, "SPY": 0.5 * 1.01 / (1 + gross)})
