"""Tests for the exposure-matched buy-and-hold benchmark (#837)."""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import backtests, cash, exposure_benchmark, labels, portfolios, stress
from open_familyoffice.cash import TOLERANCE
from open_familyoffice.costs import CostModel
from open_familyoffice.harness import Market, Run, Settings, evaluate, market, simulate
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker
from open_familyoffice.verdict import PROTOCOL_VERSION, mean_gross

FREE = CostModel("test", lambda *_a: 0.0, "https://example.org/", "2026-01-01", "direct")
PER_TRADE = CostModel("fee", lambda _p, _q, _m: 1.0, "https://example.org/", "2026-01-01", "direct")
MARGIN = CostModel(
    "margin", lambda *_a: 0.0, "https://example.org/", "2026-01-01", "direct", margin_spread=0.05
)
AT = datetime(2026, 12, 1, tzinfo=UTC)


def _daily_bars(prices: list[float], *, start: int = 0) -> list[dict]:
    """Build stored daily price lines starting at 2024-01-01 + ``start`` days."""
    out = []
    for i, p in enumerate(prices):
        t = (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=start + i)).isoformat()
        out.append({"time": t, "seen_at": t, "values": {"Close": p, "High": p, "Low": p}})
    return out


def _hourly_bars(prices: list[float], hours: list[datetime]) -> list[dict]:
    """Build stored bars at explicit timestamps."""
    return [
        {"time": t.isoformat(), "seen_at": t.isoformat(), "values": {"Close": p}}
        for t, p in zip(hours, prices, strict=True)
    ]


def _bill_bars(n: int, rate_pct: float) -> list[dict]:
    """Daily risk-free rate lines at ``rate_pct`` percent a year."""
    return [
        {
            "time": (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat(),
            "seen_at": (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat(),
            "values": {"value": rate_pct},
        }
        for i in range(n)
    ]


def _registry(tickers: list[str], *, horizon: str = "daily") -> tuple[Registry, Strategy]:
    """Minimal registry with one strategy trading ``tickers``."""
    ds = Dataset(
        "prices", "Prices", "D", "P", "https://example.org/", "free", ("daily",), "free", "raw"
    )
    tmap = {
        tid: Ticker(tid, tid, "equities", "X", True, "USD", (Source("prices", tid),))
        for tid in tickers
    }
    strat = Strategy("s", "S", "D", horizon, "prelive", tuple(tickers), ())
    return Registry({"prices": ds}, tmap, {"s": strat}, {}), strat


@pytest.mark.parametrize("bad", [-0.01, -1.0, math.nan, math.inf, -math.inf])
def test_exposure_matched_rejects_negative_or_non_finite_exposure(bad):
    with pytest.raises(ValueError, match="exposure must be a finite number not below 0"):
        exposure_benchmark.exposure_matched(["SPY"], bad)


def test_exposure_matched_zero_exposure_holds_only_cash():
    m = market({"SPY": _daily_bars([100.0, 120.0, 80.0, 150.0])}, AT)
    m = replace(m, cash={t: 0.001 for t in m.times[1:]})
    policy = exposure_benchmark.exposure_matched(["SPY"], 0.0, m)
    assert policy(m.times[0], {}) == {}
    assert policy(m.times[1], {"SPY": 0.5}) == {}
    run = simulate(m, policy, PER_TRADE, 10_000.0)
    assert run.trades == ()
    assert run.costs == 0.0
    assert run.returns == pytest.approx((0.001, 0.001, 0.001))


def test_exposure_matched_starts_equal_among_listed_and_preserves_drifted_proportions():
    # LATE lists only from day 2, so buy and hold starts with EARLY only.
    m = market(
        {
            "EARLY": _daily_bars([100.0, 110.0, 120.0, 130.0]),
            "LATE": _daily_bars([50.0, 60.0], start=2),
        },
        AT,
    )
    policy = exposure_benchmark.exposure_matched(["EARLY", "LATE"], 0.6, m)
    assert policy(m.times[0], {}) == {"EARLY": 0.6}
    # When m is None, every ticker is included at equal starting shares summing to exposure.
    no_m = exposure_benchmark.exposure_matched(["A", "B"], 0.6)
    assert no_m(m.times[0], {}) == {"A": 0.3, "B": 0.3}
    # Non-positive total in drifted also falls back to equal starting shares.
    assert no_m(m.times[0], {"A": 0.0, "B": 0.0}) == {"A": 0.3, "B": 0.3}
    assert no_m(m.times[0], {"A": -0.2}) == {"A": 0.3, "B": 0.3}
    # Drifted weights keep their exact relative ratio (3:1) when rescaled to 0.4.
    drifted = {"A": 0.6, "B": 0.2}
    rescaled = exposure_benchmark.exposure_matched(["A", "B"], 0.4)(m.times[1], drifted)
    assert rescaled == pytest.approx({"A": 0.3, "B": 0.1})
    assert rescaled["A"] / rescaled["B"] == pytest.approx(3.0)


def test_exposure_matched_skips_trade_within_tolerance_and_rescales_beyond_it():
    policy = exposure_benchmark.exposure_matched(["A", "B"], 0.5)
    t = datetime(2024, 1, 2, tzinfo=UTC)
    exact = {"A": 0.3, "B": 0.2}
    assert policy(t, exact) is exact
    within_hi = {"A": 0.3, "B": 0.2 + TOLERANCE / 2}
    assert policy(t, within_hi) is within_hi
    within_lo = {"A": 0.3, "B": 0.2 - TOLERANCE / 2}
    assert policy(t, within_lo) is within_lo
    at_edge = {"A": 0.3, "B": 0.2 + TOLERANCE}
    assert policy(t, at_edge) is at_edge
    beyond_hi = {"A": 0.3, "B": 0.2 + 2 * TOLERANCE}
    out_hi = policy(t, beyond_hi)
    assert out_hi is not beyond_hi
    assert sum(out_hi.values()) == pytest.approx(0.5, abs=1e-15)
    beyond_lo = {"A": 0.3, "B": 0.2 - 2 * TOLERANCE}
    out_lo = policy(t, beyond_lo)
    assert out_lo is not beyond_lo
    assert sum(out_lo.values()) == pytest.approx(0.5, abs=1e-15)


def test_constant_half_exposure_has_zero_excess_while_good_timing_has_positive_excess():
    # Strong bull run: +10% on 4 periods, -5% on 2 periods.
    prices = [100.0, 110.0, 121.0, 114.95, 126.445, 139.0895, 132.135025]
    m = market({"SPY": _daily_bars(prices)}, AT)
    m = replace(m, cash={t: 0.001 for t in m.times[1:]})
    settings = Settings(FREE, capital=10_000.0)
    # Constant 50% SPY + 50% bills matches the exposure-matched benchmark exactly.
    steady = simulate(m, lambda _n, _d: {"SPY": 0.5}, FREE, 10_000.0)
    res_steady = exposure_benchmark.report(steady, m, settings)
    assert res_steady[exposure_benchmark.METRIC].value == pytest.approx(0.0, abs=1e-12)
    # A timing strategy holds 100% SPY on up periods and 0% on down periods (mean gross = 2/3).
    up_starts = {m.times[0], m.times[1], m.times[3], m.times[4]}
    timed = simulate(m, lambda now, _d: {"SPY": 1.0} if now in up_starts else {}, FREE, 10_000.0)
    assert mean_gross(timed.held) == pytest.approx(4 / 6)
    res_timed = exposure_benchmark.report(timed, m, settings)
    assert res_timed[exposure_benchmark.METRIC].value > 0.01


def test_multi_ticker_exposure_matched_keeps_buy_and_hold_proportions_not_one_over_n():
    # A doubles every bar while B stays flat; buy-and-hold proportions shift toward A.
    m = market(
        {
            "A": _daily_bars([100.0, 200.0, 400.0, 800.0]),
            "B": _daily_bars([100.0, 100.0, 100.0, 100.0]),
        },
        AT,
    )
    run = simulate(m, exposure_benchmark.exposure_matched(["A", "B"], 0.5, m), FREE, 10_000.0)
    # Bar 0: equal shares summing to 0.5.
    assert run.held[0] == pytest.approx({"A": 0.25, "B": 0.25})
    # Bar 1: A doubled relative to B, so proportions are 2:1 summing to 0.5.
    assert run.held[1] == pytest.approx({"A": 1 / 3, "B": 1 / 6})
    # Bar 2: A doubled again, so proportions are 4:1 summing to 0.5.
    assert run.held[2] == pytest.approx({"A": 0.4, "B": 0.1})
    assert mean_gross(run.held) == pytest.approx(0.5)


def test_levered_exposure_matched_pays_margin_financing():
    m = market({"SPY": _daily_bars([100.0, 105.0, 110.0, 115.0])}, AT)
    m = replace(m, cash={t: 0.0001 for t in m.times[1:]})
    strat_run = simulate(m, lambda _n, _d: {"SPY": 1.5}, MARGIN, 10_000.0)
    # Exposure-matched benchmark at 1.5x pays the same margin spread as the 1.5x strategy.
    res = exposure_benchmark.report(strat_run, m, Settings(MARGIN, capital=10_000.0))
    assert res[exposure_benchmark.METRIC].value == pytest.approx(0.0, abs=1e-12)
    # And its financing cost differs from a zero-margin venue.
    bench_margin = simulate(
        m, exposure_benchmark.exposure_matched(["SPY"], 1.5, m), MARGIN, 10_000.0
    )
    bench_free = simulate(m, exposure_benchmark.exposure_matched(["SPY"], 1.5, m), FREE, 10_000.0)
    assert bench_margin.financing > 0
    assert bench_margin.returns[0] < bench_free.returns[0]


def test_report_returns_empty_for_empty_market_or_empty_held():
    m = market({"SPY": _daily_bars([100.0, 101.0])}, AT)
    empty_m = Market(m.times, {}, {}, {})
    run = simulate(m, lambda _n, _d: {"SPY": 0.5}, FREE, 10_000.0)
    settings = Settings(FREE, capital=10_000.0)
    assert exposure_benchmark.report(run, empty_m, settings) == {}
    empty_held = Run(run.times, run.returns, 0.0, 0.0, (), False, ())
    assert exposure_benchmark.report(empty_held, m, settings) == {}


def test_report_caps_hourly_horizon_to_daily_and_respects_monthly_horizon():
    # Four hourly bars on day 1 with big moves, then one bar on day 2.
    hours = [
        datetime(2024, 1, 2, 14, tzinfo=UTC),
        datetime(2024, 1, 2, 15, tzinfo=UTC),
        datetime(2024, 1, 2, 16, tzinfo=UTC),
        datetime(2024, 1, 2, 17, tzinfo=UTC),
        datetime(2024, 1, 3, 14, tzinfo=UTC),
    ]
    prices = [100.0, 120.0, 90.0, 130.0, 135.0]
    m = market({"SPY": _hourly_bars(prices, hours)}, AT)
    run = simulate(m, lambda _n, _d: {"SPY": 0.5}, PER_TRADE, 10_000.0)
    settings = Settings(PER_TRADE, capital=10_000.0)
    hourly_out = exposure_benchmark.report(run, m, settings, horizon="hourly")
    daily_out = exposure_benchmark.report(run, m, settings, horizon="daily")
    every_bar_out = exposure_benchmark.report(run, m, settings, horizon=None)
    # Hourly horizon is capped to DAILY, matching horizon="daily" and differing from every-bar.
    assert hourly_out[exposure_benchmark.METRIC].value == pytest.approx(
        daily_out[exposure_benchmark.METRIC].value
    )
    assert hourly_out[exposure_benchmark.METRIC].value != pytest.approx(
        every_bar_out[exposure_benchmark.METRIC].value
    )
    # Monthly horizon matches a monthly exposure-matched run and differs from every-bar.
    daily_m = market({"SPY": _daily_bars([100.0 + (i % 5) * 8.0 for i in range(40)])}, AT)
    daily_run = simulate(
        daily_m, lambda _n, _d: {"SPY": 0.5}, PER_TRADE, 10_000.0, horizon="monthly"
    )
    monthly_res = exposure_benchmark.report(daily_run, daily_m, settings, horizon="monthly")
    bar_res = exposure_benchmark.report(daily_run, daily_m, settings, horizon=None)
    exp = mean_gross(daily_run.held)
    bench_m = simulate(
        daily_m,
        exposure_benchmark.exposure_matched(["SPY"], exp, daily_m),
        PER_TRADE,
        10_000.0,
        horizon="monthly",
    )
    from open_familyoffice.harness import _excess

    assert monthly_res[exposure_benchmark.METRIC].value == pytest.approx(
        _excess(daily_run, bench_m, settings)
    )
    assert monthly_res[exposure_benchmark.METRIC].value != pytest.approx(
        bar_res[exposure_benchmark.METRIC].value
    )


def test_evaluate_and_portfolio_report_exposure_matched_excess_without_changing_verdict():
    reg, strat = _registry(["AAA"], horizon="daily")
    prices = [100.0 * (1.004**i) for i in range(45)]
    recs = {Source("prices", "AAA"): _daily_bars(prices), cash.RISK_FREE: _bill_bars(45, 2.0)}
    # Holding 50% of AAA trails 100% buy-and-hold, so excess after tax is negative,
    # while excess over exposure-matched buy-and-hold is 0 and the verdict is unchanged.
    e = evaluate(reg, recs, strat, lambda _d, _n: {"AAA": 0.5}, AT, Settings(FREE, seed=1))
    assert PROTOCOL_VERSION == 6
    assert e.metrics["excess after tax"].value < 0
    assert exposure_benchmark.METRIC in e.metrics
    assert e.metrics[exposure_benchmark.METRIC].value == pytest.approx(0.0, abs=1e-12)
    assert e.verdict != "paper trade"  # gating excess check still uses full buy-and-hold

    # Stress.report forwards horizon too.
    m = market({"AAA": _daily_bars(prices)}, AT)
    run = simulate(m, lambda _n, _d: {"AAA": 0.5}, FREE, 10_000.0, horizon="monthly")
    st_m = stress.report(run, m, recs, AT, Settings(FREE, capital=10_000.0), horizon="monthly")
    st_d = stress.report(run, m, recs, AT, Settings(FREE, capital=10_000.0), horizon="daily")
    assert st_m[exposure_benchmark.METRIC].value != pytest.approx(
        st_d[exposure_benchmark.METRIC].value
    )

    # Portfolio evaluation also reports the exposure-matched excess.
    folio = Portfolio("p", "P", "D", "prelive", (Holding("s", 1.0),))
    reg_p = replace(reg, portfolios={"p": folio})
    pe = portfolios.evaluate_portfolio(
        reg_p, recs, folio, {"s": lambda _d, _n: {"AAA": 0.5}}, AT, Settings(FREE, seed=1)
    )
    assert exposure_benchmark.METRIC in pe.metrics
    assert pe.metrics[exposure_benchmark.METRIC].value == pytest.approx(0.0, abs=1e-12)

    # Monthly strategy and portfolio forward their horizon into stress.report -> exposure_benchmark.
    reg_m, strat_m = _registry(["AAA"], horizon="monthly")
    osc = [100.0 + (i % 5) * 8.0 for i in range(45)]
    recs_m = {Source("prices", "AAA"): _daily_bars(osc)}
    m_osc = market({"AAA": _daily_bars(osc)}, AT)
    run_m = simulate(m_osc, lambda _n, _d: {"AAA": 0.5}, PER_TRADE, 10_000.0, horizon="monthly")
    settings_fee = Settings(PER_TRADE, capital=10_000.0, seed=1)
    em = evaluate(reg_m, recs_m, strat_m, lambda _d, _n: {"AAA": 0.5}, AT, settings_fee)
    expected_m = exposure_benchmark.report(run_m, m_osc, settings_fee, horizon="monthly")
    unhorizoned = exposure_benchmark.report(run_m, m_osc, settings_fee, horizon=None)
    assert em.metrics[exposure_benchmark.METRIC].value == pytest.approx(
        expected_m[exposure_benchmark.METRIC].value
    )
    assert em.metrics[exposure_benchmark.METRIC].value != pytest.approx(
        unhorizoned[exposure_benchmark.METRIC].value
    )
    folio_m = Portfolio("pm", "PM", "D", "prelive", (Holding("s", 1.0),))
    reg_pm = replace(reg_m, portfolios={"pm": folio_m})
    pem = portfolios.evaluate_portfolio(
        reg_pm, recs_m, folio_m, {"s": lambda _d, _n: {"AAA": 0.5}}, AT, settings_fee
    )
    assert pem.metrics[exposure_benchmark.METRIC].value == pytest.approx(
        expected_m[exposure_benchmark.METRIC].value
    )


def test_label_formatting_and_backtests_kept_include_exposure_matched_metric():
    name = exposure_benchmark.METRIC
    assert name in backtests.KEPT
    assert labels.label(name) == "Mean excess over exposure-matched buy and hold, a period"
    assert labels.text(name, 0.00012) == "0.012%"
    # Recorded renders the metric when present and skips it cleanly for older records.
    rec = backtests.Recorded(
        {"periods": 10, "start": "2024-01-01", "end": "2024-01-11", "metrics": {name: -0.00025}},
        True,
    )
    assert rec.metrics == [("Mean excess over exposure-matched buy and hold, a period", "-0.025%")]
    old = backtests.Recorded(
        {"periods": 10, "start": "2024-01-01", "end": "2024-01-11", "metrics": {"costs": 0.01}},
        True,
    )
    assert all("exposure-matched" not in lbl for lbl, _ in old.metrics)
