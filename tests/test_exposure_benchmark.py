"""Tests for the exposure-matched buy-and-hold benchmark (#837)."""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import backtests, portfolios
from open_familyoffice.costs import cash
from open_familyoffice.costs.cash import TOLERANCE
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.evaluation import exposure_benchmark
from open_familyoffice.evaluation import in_market as im
from open_familyoffice.evaluation.harness import Market, Run, Settings, evaluate, market, simulate
from open_familyoffice.evaluation.stats import stress
from open_familyoffice.evaluation.verdict import PROTOCOL_VERSION, mean_gross
from open_familyoffice.site import labels
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker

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
    assert exposure_benchmark.matched_run(run, empty_m, settings) is None  # (#3196)
    assert exposure_benchmark.matched_run(empty_held, m, settings) is None
    assert exposure_benchmark.matched_run(run, m, settings) is not None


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
    from open_familyoffice.evaluation.harness import _excess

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
    # Holding 50% of AAA trails 100% buy-and-hold, so excess after tax is negative.
    # Excess over exposure-matched buy-and-hold is 0, and the verdict does not change.
    e = evaluate(reg, recs, strat, lambda _d, _n: {"AAA": 0.5}, AT, Settings(FREE, seed=1))
    assert PROTOCOL_VERSION == 17
    assert e.metrics["excess after tax"].value < 0
    assert exposure_benchmark.METRIC in e.metrics
    assert e.metrics[exposure_benchmark.METRIC].value == pytest.approx(0.0, abs=1e-12)
    assert e.verdict != "paper trade"  # gating excess check still uses full buy-and-hold

    # stress.excess_runs forwards horizon too, for the judge phase's excess (#3196).
    m = market({"AAA": _daily_bars(prices)}, AT)
    run = simulate(m, lambda _n, _d: {"AAA": 0.5}, FREE, 10_000.0, horizon="monthly")
    st_m = stress.excess_runs(run, m, Settings(FREE, capital=10_000.0), "monthly")
    st_d = stress.excess_runs(run, m, Settings(FREE, capital=10_000.0), "daily")
    assert st_m[exposure_benchmark.METRIC].returns != st_d[exposure_benchmark.METRIC].returns
    assert exposure_benchmark.METRIC not in stress.report(run, m, recs, AT, Settings(FREE))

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


def test_exposure_null_validates_inputs_and_handles_empty_or_always_in_market():
    with pytest.raises(ValueError, match="reps must be at least 1"):
        exposure_benchmark.exposure_null([0.01], [0.01], [1.0], reps=0)
    assert (
        exposure_benchmark.exposure_null([0.01, 0.0], [0.01, 0.0], [1.0, 0.0], reps=1) is not None
    )
    with pytest.raises(ValueError, match="series lengths differ"):
        exposure_benchmark.exposure_null([0.01, 0.02], [0.01], [1.0, 1.0])
    with pytest.raises(ValueError, match="series lengths differ"):
        exposure_benchmark.exposure_null([0.01, 0.02], [0.01, 0.02], [1.0])
    with pytest.raises(ValueError, match="bills length 1 differs from returns length 2"):
        exposure_benchmark.exposure_null([0.01, 0.02], [0.01, 0.02], [1.0, 1.0], [0.001])
    assert exposure_benchmark.exposure_null([], [], []) is None
    assert exposure_benchmark.exposure_null([0.0, 0.0], [0.01, -0.01], [0.0, 0.0]) is None
    # Constant full exposure without per-ticker weights returns None (#4158).
    bench = [0.02, -0.01, 0.03, -0.02, 0.01]
    assert exposure_benchmark.exposure_null(bench, bench, [1.0] * 5, reps=50, seed=1) is None
    # Varying always-in-market exposure that loads up on up days beats random circular shifts.
    peaks = {3, 11, 22, 35}
    big = [0.05 if i in peaks else -0.01 for i in range(40)]
    sized_exp = [2.0 if i in peaks else 0.2 for i in range(40)]
    sized_ret = [g * r for g, r in zip(sized_exp, big, strict=True)]
    pct_s, pval_s = exposure_benchmark.exposure_null(sized_ret, big, sized_exp, reps=200, seed=7)
    assert pct_s > 0.9 and pval_s < 0.1
    # An almost constant exposure needs the weights too (#4282).
    drifting = [1.0, 1.01, 0.99, 1.0, 1.02]
    assert exposure_benchmark.exposure_null(bench, bench, drifting, reps=20, seed=1) is None


def test_a_book_spreads_by_the_distance_of_its_weights_from_their_means():
    import numpy as np

    from open_familyoffice.evaluation import exposure_null as en

    assert en._moved(np.array([[1.0], [3.0]])) == pytest.approx(0.5)  # 1 from the mean of 2
    assert en._moved(np.array([[1.0, 0.0], [0.0, 1.0]])) == pytest.approx(1.0)
    assert en._moved(np.array([[1.0], [-1.0]])) == pytest.approx(1.0)  # the sign counts
    # Three periods at 0 and one at 4 are 1, 1, 1 and 3 from the mean of 1.
    assert en._moved(np.array([[0.0], [0.0], [0.0], [4.0]])) == pytest.approx(math.sqrt(3))
    # The number of tickers doesn't change it, as it would a standard deviation.
    wide = np.array([[0.1] * 10 + [0.0] * 10, [0.0] * 10 + [0.1] * 10])
    assert en._moved(wide) == pytest.approx(1.0)


def test_the_null_shifts_weights_for_a_book_that_hardly_moves_and_for_a_short(monkeypatch):
    from open_familyoffice.evaluation.exposure_null import (
        EXPOSURE,
        MIN_MOVED,
        PLACEMENTS,
        WEIGHTS,
        method,
    )

    assert MIN_MOVED == 0.1
    # Half the periods at 1 - x and half at 1 + x spread by x.
    assert method([0.9375, 1.0625] * 10) == WEIGHTS
    assert method([0.875, 1.125] * 10) == EXPOSURE
    # Exactly the limit moves enough. Binary fractions keep the sum exact.
    with monkeypatch.context() as patch:
        patch.setattr("open_familyoffice.evaluation.exposure_null.MIN_MOVED", 0.125)
        assert method([0.875, 1.125] * 10) == EXPOSURE
    # The idle periods don't count as moves.
    assert method([0.0, *[1.0] * 30]) == WEIGHTS
    # A short decides at any exposure and any number of placements, a rounding error doesn't.
    timed = [0.0, 1.0, 0.0]
    longs = [{}, {"A": 1.0}, {}]
    assert method(timed) == method(timed, longs) == PLACEMENTS
    assert method(timed, [{}, {"A": 0.5, "B": -0.5}, {}]) == WEIGHTS
    assert method(timed, [{}, {"A": 1.0, "B": -TOLERANCE}, {}]) == PLACEMENTS
    assert method([0.0, 0.0], [{}, {}]) is None


def _null(weights, tx):
    """The null of a run that earns its weights' excess returns, against a flat benchmark."""
    n = len(weights)
    returns = [sum(w * tx[t][i] for t, w in h.items()) for i, h in enumerate(weights)]
    exposures = [sum(map(abs, h.values())) for h in weights]
    return exposure_benchmark.exposure_null(
        returns, [0.001] * n, exposures, reps=300, seed=3, weights=weights, ticker_excess=tx,
    )  # fmt: skip


def test_a_rotation_with_a_drifting_exposure_is_judged_by_its_timing():
    # Two tickers that rise, held by turns with no skill. The gross exposure drifts by 1%, so
    # its own shifts all give almost the same mean, far below the rule's (#4282).
    n = 60
    tx = {
        "A": [0.01 + 0.02 * math.sin(7.0 * i * i) for i in range(n)],
        "B": [0.01 + 0.02 * math.sin(5.0 * i * i) for i in range(n)],
    }
    turns = [{("A", "B")[i // 7 % 2]: 1.0 + 0.01 * (i % 3)} for i in range(n)]
    pct, pval = _null(turns, tx)
    assert 0.05 < pval < 0.95 and 0.05 < pct < 0.95
    # A skilled rotation still passes.
    best = [{max(tx, key=lambda t: tx[t][i]): 1.0 + 0.01 * (i % 3)} for i in range(n)]
    assert _null(best, tx)[1] < 0.05
    # A long and short book is judged by its sides.
    sides = [{"A": 1.0 if tx["A"][i] > 0 else -1.0} for i in range(n)]
    assert _null(sides, tx)[1] < 0.05
    assert _null([{"A": -w["A"]} for w in sides], tx)[1] > 0.95


def test_weights_that_hardly_move_give_a_null_only_with_enough_placements():
    n = 60
    tx = {"A": [0.02 * math.sin(7.0 * i * i) for i in range(n)]}
    # Buy and hold that drifts, and one that only leaves out a period.
    assert _null([{"A": 1.0 + 0.01 * (i % 3)} for i in range(n)], tx) is None
    assert _null([{"A": -1.0} if i else {} for i in range(n)], tx) is None
    # A short that is always the same size has its entries tested.
    entries = [{"A": -1.0} if tx["A"][i] < -0.01 else {} for i in range(n)]
    assert _null(entries, tx)[1] < 0.05
    exposures = [sum(map(abs, h.values())) for h in entries]
    args = ([0.0] * n, [0.001] * n, exposures)
    assert exposure_benchmark.exposure_null(*args, weights=entries) is None  # no ticker returns


def test_a_book_that_moves_by_the_limit_has_a_null(monkeypatch):
    # Binary fractions, so exactly 12.5% of the book moves.
    monkeypatch.setattr("open_familyoffice.evaluation.exposure_null.MIN_MOVED", 0.125)
    tx = {"A": [0.02 * math.sin(7.0 * i * i) for i in range(20)]}
    assert _null([{"A": -(0.875 + 0.25 * (i % 2))} for i in range(20)], tx) is not None
    assert _null([{"A": -(0.9375 + 0.125 * (i % 2))} for i in range(20)], tx) is None


def test_exposure_null_block_shuffles_and_detects_good_and_bad_timing():
    # Market rises on 10 specific days and falls on 90 other days; strategy holds only up days.
    n = 100
    up_idx = {5, 6, 25, 26, 45, 46, 65, 66, 85, 86}
    bench = [0.04 if i in up_idx else -0.005 for i in range(n)]
    bills = [0.0002] * n
    exposures = [1.0 if i in up_idx else 0.0 for i in range(n)]
    good = [bench[i] if i in up_idx else bills[i] for i in range(n)]
    pct, pval = exposure_benchmark.exposure_null(good, bench, exposures, bills, reps=300, seed=42)
    assert pct == pytest.approx(1.0) and pval == pytest.approx(1 / 301)
    # Reproducibility with the same seed.
    assert exposure_benchmark.exposure_null(good, bench, exposures, bills, reps=300, seed=42) == (
        pct,
        pval,
    )
    # Holding only losing days ranks at the bottom.
    bad_idx = {1, 2, 11, 12, 21, 22, 31, 32, 41, 42}
    bad_exp = [1.0 if i in bad_idx else 0.0 for i in range(n)]
    bad_ret = [bench[i] if i in bad_idx else bills[i] for i in range(n)]
    pct_bad, pval_bad = exposure_benchmark.exposure_null(
        bad_ret, bench, bad_exp, bills, reps=200, seed=42
    )
    assert pct_bad < 0.3 and pval_bad > 0.95
    # Equal blocks with no free idle period have one placement, so no null without weights (#4251).
    alt_b = [0.03, -0.02, 0.03, -0.02, 0.03]
    alt_r = [0.03, 0.0, 0.03, 0.0, 0.03]
    alt_e = [1.0, 0.0, 1.0, 0.0, 1.0]
    assert exposure_benchmark.exposure_null(alt_r, alt_b, alt_e, reps=20, seed=0) is None
    # Single active block with n_idle=2 explores all 3 positions (free = n_idle - (a - 1) = 2).
    pct_one, pval_one = exposure_benchmark.exposure_null(
        [0.0, 0.0, 0.1], [0.0, 0.0, 0.1], [0.0, 0.0, 1.0], reps=100, seed=0
    )
    assert 0.5 < pct_one < 0.95 and 0.15 < pval_one < 0.55
    # Benchmark returns subtract bills (not add them): bench == bills gives zero null excess.
    bill_only = [0.05] * 6
    pct_b, pval_b = exposure_benchmark.exposure_null(
        [0.06, 0.05, 0.06, 0.05, 0.05, 0.05],
        bill_only,
        [1.0, 0.0, 1.0, 0.0, 0.0, 0.0],
        bill_only,
        reps=50,
        seed=0,
    )
    assert pct_b == pytest.approx(1.0) and pval_b == pytest.approx(1 / 51)


def test_in_market_reports_paired_returns_sharpe_and_handles_edge_cases():
    assert im.in_market([0.0, 0.0], [0.01, -0.01], [0.0, 0.0]) == {}
    # Single in-market period gives means with no SE and omits Sharpe ratios.
    one = im.in_market([0.05, 0.001], [0.01, 0.02], [1.0, 0.0], [0.001, 0.001])
    assert one[im.IN_PERIODS].value == 1.0
    assert one[im.IN_RETURN].value == pytest.approx(0.049)
    assert one[im.IN_RETURN].se is None
    assert one[im.IN_BENCH_RETURN].value == pytest.approx(0.009)
    assert one[im.IN_EXCESS].value == pytest.approx(0.04)
    assert im.IN_SHARPE not in one
    assert im.IN_PSR not in one

    # Multi-period active run reports strategy, benchmark, and paired differences with SEs.
    ret = [0.03, 0.001, 0.05, 0.001, 0.04, 0.001, 0.06, 0.001]
    bench = [0.01, 0.02, -0.01, -0.03, 0.02, 0.01, 0.00, -0.02]
    exp = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0]
    bills = [0.001] * 8
    m = im.in_market(ret, bench, exp, bills)
    assert m[im.IN_PERIODS].value == 4.0
    assert m[im.IN_RETURN].value == pytest.approx(0.044)
    assert m[im.IN_RETURN].se is not None and m[im.IN_RETURN].se > 0
    assert m[im.IN_BENCH_RETURN].value == pytest.approx(0.004)
    assert m[im.IN_EXCESS].value == pytest.approx(0.04)
    assert m[im.IN_EXCESS].se is not None
    assert m[im.IN_SHARPE].value > 0
    assert m[im.IN_SHARPE].se is not None and m[im.IN_SHARPE].se > 0
    assert m[im.IN_BENCH_SHARPE].se is not None
    assert m[im.IN_SHARPE_DIFF].value == pytest.approx(
        m[im.IN_SHARPE].value - m[im.IN_BENCH_SHARPE].value
    )
    assert m[im.IN_SHARPE_DIFF].se is not None
    assert m[im.IN_PSR].value > 0.95

    # Cash benchmark has zero excess spread on in-market periods: benchmark Sharpe is omitted.
    cash_m = im.in_market(ret, bills, exp, bills)
    assert im.IN_SHARPE in cash_m
    assert im.IN_BENCH_SHARPE not in cash_m
    assert im.IN_SHARPE_DIFF not in cash_m
    # Identical series produce zero paired Sharpe diff and zero Memmel SE.
    same = im._paired_sharpe_diff([0.01, 0.03, -0.01], [0.01, 0.03, -0.01])
    assert same is not None and same.value == pytest.approx(0.0) and same.se == pytest.approx(0.0)
    assert im._paired_sharpe_diff([0.01, 0.01], [0.01, 0.02]) is None
    # Exact Memmel (2003) SE, exact Newey-West lag count, and exact TOLERANCE boundary on ties.
    import statistics

    from open_familyoffice.evaluation.stats.metrics import long_run_variance, sharpe_ratio

    ours_p, theirs_p = [0.02, 0.04, 0.01, 0.05], [0.01, 0.02, -0.01, 0.03]
    diff_p = im._paired_sharpe_diff(ours_p, theirs_p)
    sr1, sr2 = sharpe_ratio(ours_p), sharpe_ratio(theirs_p)
    rho = statistics.correlation(ours_p, theirs_p)
    want_var = (2 * (1 - rho) + 0.5 * (sr1**2 + sr2**2 - 2 * sr1 * sr2 * rho**2)) / len(ours_p)
    assert diff_p is not None and diff_p.se == pytest.approx(math.sqrt(want_var))
    short_vals = [0.01, 0.03, 0.02]
    assert im._mean_se(short_vals).se == pytest.approx(
        math.sqrt(long_run_variance(short_vals, 2) / 3)
    )
    assert exposure_benchmark._null_stats(0.0, [TOLERANCE, -TOLERANCE]) == pytest.approx((0.5, 1.0))


def test_capital_efficiency_metric_and_pool_candidate_verdict_checks():
    from open_familyoffice.evaluation.evaluation import Estimate

    assert exposure_benchmark.capital_efficiency_metric([], [], [], []) == {}
    t0, t1 = "2024-01-01T00:00:00+00:00", "2024-01-02T00:00:00+00:00"
    assert exposure_benchmark.capital_efficiency_metric([0.0], [0.0], [], [t0, t1]) == {}
    assert (
        exposure_benchmark.capital_efficiency_metric([0.01, 0.01], [1.0, 1.0], [], [t0, t0]) == {}
    )
    eff = exposure_benchmark.capital_efficiency_metric(
        [0.02, 0.02], [0.5, 0.5], [0.001, 0.001], [t0, t1]
    )
    assert "capital efficiency" in eff and eff["capital efficiency"].value > 0

    good = {
        im.IN_PERIODS: Estimate(20.0),
        im.IN_RETURN: Estimate(0.01, 0.002),
        im.IN_EXCESS: Estimate(0.008, 0.002),
        im.IN_PSR: Estimate(0.95),
        exposure_benchmark.NULL_P: Estimate(0.05),
    }
    ok = im.pool_candidate(True, good)
    assert ok.name == im.POOL_CHECK and ok.passed is True
    assert "qualifies for the shared pool" in ok.reason
    # Failing oracle rejects even with strong statistics.
    bad_oracle = im.pool_candidate(False, good)
    assert bad_oracle.passed is False
    assert bad_oracle.reason == "planted look-ahead oracle was not caught"
    # Missing required in-market metrics fails clearly (with and without NULL_P).
    missing = im.pool_candidate(True, {im.IN_PERIODS: Estimate(5.0)})
    assert missing.passed is False and "not enough in-market data" in missing.reason
    assert exposure_benchmark.NULL_P in missing.reason
    missing_with_null = im.pool_candidate(
        True,
        {
            im.IN_PERIODS: Estimate(5.0),
            exposure_benchmark.NULL_P: Estimate(0.01),
        },
    )
    assert missing_with_null.passed is False
    assert "not enough in-market data" in missing_with_null.reason
    assert exposure_benchmark.NULL_P not in missing_with_null.reason
    # All in-market metrics present but NULL_P absent reports that the null does not apply (#4158).
    no_null = {k: v for k, v in good.items() if k != exposure_benchmark.NULL_P}
    na_chk = im.pool_candidate(True, no_null)
    assert na_chk.passed is False and na_chk.reason == "exposure-matched null does not apply"
    # Failing any individual threshold fails the pool-candidate verdict.
    for key, bad_val in (
        (exposure_benchmark.NULL_P, 0.06),
        (im.IN_RETURN, 0.0),
        (im.IN_PSR, 0.94),
    ):
        chk = im.pool_candidate(True, good | {key: Estimate(bad_val)})
        assert chk.passed is False and "does not qualify" in chk.reason


def test_low_exposure_timing_strategy_is_rejected_standalone_but_passes_pool_candidate():
    # Low-exposure strategy (<1% mean gross) enters only on 10 strong up days across 1200 bars.
    reg, strat = _registry(["AAA"], horizon="daily")
    n = 1200
    up_days = set(range(100, 1100, 100))
    prices = [100.0]
    for i in range(n - 1):
        step = 1.06 + (i % 3) * 0.01 if i in up_days else 0.9995
        prices.append(prices[-1] * step)
    bars = _daily_bars(prices)
    recs = {Source("prices", "AAA"): bars, cash.RISK_FREE: _bill_bars(n, 2.0)}
    target_times = {datetime.fromisoformat(bars[i]["time"]) for i in up_days}

    def event_policy(_data, now):
        return {"AAA": 1.0} if now in target_times else {}

    ev = evaluate(reg, recs, strat, event_policy, AT, Settings(FREE, seed=3))
    checks = {c.name: c for c in ev.checks}
    # Standalone verdict keeps MIN_EXPOSURE = 1% and rejects the strategy.
    assert ev.verdict == "rejected"
    assert checks["position"].passed is False
    # Separate pool-candidate verdict passes on exposure-matched null and in-market figures.
    assert checks[im.POOL_CHECK].passed is True
    assert ev.metrics[exposure_benchmark.NULL_P].value <= 0.05
    assert ev.metrics[exposure_benchmark.NULL_PCT].value >= 0.95
    assert ev.metrics[im.IN_PERIODS].value == float(len(up_days))
    assert ev.metrics[im.IN_SHARPE].se is not None

    # Cash-benchmarked asset strategy uses asset buy-and-hold for the null and cash for paired diff.
    cash_strat = replace(strat, benchmark="cash")
    reg_cash = replace(reg, strategies={"s": cash_strat})
    ev_cash = evaluate(reg_cash, recs, cash_strat, event_policy, AT, Settings(FREE, seed=3))
    assert ev_cash.metrics[exposure_benchmark.NULL_P].value <= 0.05
    assert ev_cash.metrics[im.IN_BENCH_RETURN].value == pytest.approx(0.0, abs=1e-12)
    assert im.IN_BENCH_SHARPE not in ev_cash.metrics

    # Labels include all new #1535 metrics and p-value uses 3 decimal places.
    assert labels.text(exposure_benchmark.NULL_P, 0.009) == "0.009"
    assert labels.text(exposure_benchmark.NULL_PCT, 0.991) == "99.1%"
    assert exposure_benchmark.NULL_P in backtests.KEPT
    assert im.IN_SHARPE in backtests.KEPT


def test_the_null_reads_a_risky_primary_benchmark_s_own_returns():
    # A benchmark that held something gives the null its returns, not buy and hold's (#1535).
    prices = [100.0 + (i % 7) * 3.0 for i in range(60)]
    m = market({"AAA": _daily_bars(prices)}, AT)
    run = simulate(m, lambda now, _d: {"AAA": 1.0 if now.day % 3 else 0.0}, FREE, 10_000.0)
    # The bills vary, so the null's result depends on them.
    run = replace(run, bills=tuple(0.02 * (i % 5) for i in range(len(run.returns))))
    other = replace(run, returns=tuple(r * 0.5 + 0.001 for r in run.returns))
    settings = Settings(FREE, capital=10_000.0, seed=3)
    out = exposure_benchmark.report(run, m, settings, benchmark=other, excess=False)
    exposures = [sum(abs(w) for w in h.values()) for h in run.held]
    want = exposure_benchmark.exposure_null(run.returns, other.returns, exposures, run.bills,
                                            seed=3)  # fmt: skip
    raw = exposure_benchmark.exposure_null(run.returns, other.returns, exposures, seed=3)
    assert want is not None and want != raw and exposure_benchmark.METRIC not in out
    assert (out[exposure_benchmark.NULL_PCT].value, out[exposure_benchmark.NULL_P].value) == want


def test_constant_exposure_weight_null_shifts_weights_and_handles_degenerate_cases():
    import random

    import numpy as np

    # Always 100% invested, rotating between A and B on non-periodic dates.
    n = 50
    a_idx = {2, 7, 15, 24, 31, 43}
    a_ex = [0.04 if i in a_idx else -0.005 for i in range(n)]
    b_ex = [-0.005 if i in a_idx else 0.02 for i in range(n)]
    bills = [0.001] * n
    bench = [0.5 * (a + b) + bl for a, b, bl in zip(a_ex, b_ex, bills, strict=True)]
    exp = [1.0] * n
    # Skilled rotation always picks the winning ticker.
    good_w = [{"A": 1.0} if i in a_idx else {"B": 1.0} for i in range(n)]
    good_r = [(a_ex[i] if i in a_idx else b_ex[i]) + bills[i] for i in range(n)]
    tx = {"A": a_ex, "B": b_ex}
    res = exposure_benchmark.exposure_null(
        good_r, bench, exp, bills, reps=200, seed=5, weights=good_w, ticker_excess=tx
    )
    assert res is not None and res[0] > 0.95 and res[1] <= 0.05

    # FFT circular correlation matches direct np.roll for the exact same seed.
    w_mat = np.array([[h.get("A", 0.0), h.get("B", 0.0)] for h in good_w], dtype=float)
    rx_mat = np.column_stack([a_ex, b_ex])
    rng = random.Random(5)
    direct = [
        float(np.sum(w_mat * np.roll(rx_mat, rng.randrange(n), axis=0))) / n for _ in range(200)
    ]
    obs = sum(r - bl for r, bl in zip(good_r, bills, strict=True)) / n
    assert res == pytest.approx(exposure_benchmark._null_stats(obs, direct))

    # Unskilled rotation gets a non-degenerate p-value between 0.05 and 0.95.
    bad_idx = {0, 2, 10, 15, 28, 39}
    bad_w = [{"A": 1.0} if i in bad_idx else {"B": 1.0} for i in range(n)]
    bad_r = [(a_ex[i] if i in bad_idx else b_ex[i]) + bills[i] for i in range(n)]
    res_bad = exposure_benchmark.exposure_null(
        bad_r, bench, exp, bills, reps=200, seed=5, weights=bad_w, ticker_excess=tx
    )
    assert res_bad is not None and 0.05 < res_bad[1] < 0.95
    # Default seed is 0, distinct from seed=1.
    def_null = exposure_benchmark.exposure_null(
        bad_r, bench, exp, bills, reps=50, weights=bad_w, ticker_excess=tx
    )
    s0_null = exposure_benchmark.exposure_null(
        bad_r, bench, exp, bills, reps=50, seed=0, weights=bad_w, ticker_excess=tx
    )
    s1_null = exposure_benchmark.exposure_null(
        bad_r, bench, exp, bills, reps=50, seed=1, weights=bad_w, ticker_excess=tx
    )
    assert def_null == s0_null and def_null != s1_null

    # Missing weights, missing ticker_excess, no overlapping tickers, or constant weights -> None.
    assert exposure_benchmark.exposure_null(good_r, bench, exp, bills, weights=good_w) is None
    assert exposure_benchmark.exposure_null(good_r, bench, exp, bills, ticker_excess=tx) is None
    assert (
        exposure_benchmark.exposure_null(
            good_r, bench, exp, bills, weights=good_w, ticker_excess={"C": a_ex}
        )
        is None
    )
    const_w = [{"A": 0.5, "B": 0.5} for _ in range(n)]
    assert (
        exposure_benchmark.exposure_null(
            good_r, bench, exp, bills, weights=const_w, ticker_excess=tx
        )
        is None
    )
    # Weight spread at exact TOLERANCE (TOLERANCE - 0.0) is still constant.
    edge_w = [{"A": 0.0, "B": 1.0} for _ in range(n - 1)] + [{"A": TOLERANCE, "B": 1.0 - TOLERANCE}]
    assert (
        exposure_benchmark.exposure_null(
            good_r, bench, exp, bills, weights=edge_w, ticker_excess=tx
        )
        is None
    )
    # Length mismatches raise ValueError with clear messages.
    with pytest.raises(ValueError, match="weights length 1 differs from returns length 50"):
        exposure_benchmark.exposure_null(
            good_r, bench, exp, bills, weights=[{"A": 1.0}], ticker_excess=tx
        )
    with pytest.raises(
        ValueError, match=r"ticker_excess\['A'\] length 2 differs from returns length 50"
    ):
        exposure_benchmark.exposure_null(
            good_r, bench, exp, bills, weights=good_w, ticker_excess={"A": [0.0, 0.0], "B": b_ex}
        )


def _shifts(exposures, bench, n, seed, reps):
    """The circular-shift null's draws, by ``np.roll``."""
    import random

    import numpy as np

    rng = random.Random(seed)
    return [float(np.dot(exposures, np.roll(bench, rng.randrange(n)))) / n for _ in range(reps)]


def test_one_idle_period_gets_the_circular_shift_and_not_two_placements():
    # Sized from 0.2 to 1.0 with no skill, and idle in the first period only (#4251).
    n = 60
    bench = [0.02 * math.sin(7.0 * i * i) for i in range(n)]
    exposures = [0.0, *(0.2 + 0.2 * (i * i % 5) for i in range(1, n))]
    returns = [g * r for g, r in zip(exposures, bench, strict=True)]
    pct, pval = exposure_benchmark.exposure_null(returns, bench, exposures, reps=300, seed=3)
    draws = _shifts(exposures, bench, n, 3, 300)
    want = exposure_benchmark._null_stats(math.fsum(returns) / n, draws)
    assert (pct, pval) == pytest.approx(want)
    assert len({round(d, 12) for d in draws}) > 50 and 0.05 < pct < 0.95


def test_the_null_shifts_only_below_the_least_number_of_placements():
    import numpy as np

    from open_familyoffice.evaluation import exposure_null as en

    def few(n, *blocks):
        return en._few_placements([np.asarray(b) for b in blocks], n)

    assert en.MIN_PLACEMENTS == en.REPS == 1000
    # One block has idle + 1 placements.
    block = [1.0] * 2000
    assert few(2998, block) is True  # 999
    assert few(2999, block) is False  # 1,000
    # A run shorter than the limit compares with its periods: 3 in 3, then 3 in 4.
    assert few(3, [1.0]) is False
    assert few(4, [1.0, 1.0]) is True
    # Equal blocks have no order, so they have fewer placements than blocks that differ.
    assert few(3, [1.0], [1.0]) is True
    assert few(5, [1.0], [2.0]) is False  # C(4, 2) gaps in 2 orders: 12
    assert few(6, [1.0, 1.0], [1.0, 1.0]) is True  # C(3, 2) gaps in 1 order: 3
    assert few(6, [1.0, 1.0], [2.0, 2.0]) is False  # C(3, 2) gaps in 2 orders: 6
    # A single placement is never a null, even in one period; two are enough in two periods.
    assert few(1, [1.0]) is True
    assert few(2, [1.0]) is False
    # 200 blocks that differ have more orders than a float can hold.
    assert few(500, *([float(i)] for i in range(1, 201))) is False


def test_report_reads_each_ticker_s_returns_only_for_the_weight_shift(monkeypatch):
    calls = []
    monkeypatch.setattr(exposure_benchmark, "ticker_excess", lambda *a: calls.append(a) or {})
    m = market({"AAA": _daily_bars([100.0 + i % 7 for i in range(20)])}, AT)
    for share, want in ((lambda day: 0.1 + 0.01 * day, 0), (lambda _day: 0.5, 1)):
        run = simulate(m, lambda now, _d, f=share: {"AAA": f(now.day)}, FREE, 10_000.0)
        run = replace(run, held=tuple({"AAA": share(i)} for i in range(len(run.held))))
        exposure_benchmark.report(run, m, Settings(FREE), excess=False)
        assert len(calls) == want
    # A short with enough placements needs them too (#4282).
    for side, want in ((0.5, 1), (-0.5, 2)):
        timed = replace(run, held=tuple({"AAA": side} if i == 5 else {} for i in range(19)))
        exposure_benchmark.report(timed, m, Settings(FREE), excess=False)
        assert len(calls) == want


def test_a_constant_exposure_with_an_idle_period_shifts_the_weights():
    from open_familyoffice.evaluation.exposure_null import EXPOSURE, PLACEMENTS, WEIGHTS, method

    n = 50
    a_idx = {2, 7, 15, 24, 31, 43}
    a_ex = [0.04 if i in a_idx else -0.005 for i in range(n)]
    b_ex = [-0.005 if i in a_idx else 0.02 for i in range(n)]
    weights = [{}, *({"A": 1.0} if i in a_idx else {"B": 1.0} for i in range(1, n))]
    exposures = [0.0] + [1.0] * (n - 1)
    returns = [0.0, *(a_ex[i] if i in a_idx else b_ex[i] for i in range(1, n))]
    tx = {"A": a_ex, "B": b_ex}
    pct, pval = exposure_benchmark.exposure_null(
        returns, b_ex, exposures, reps=200, seed=5, weights=weights, ticker_excess=tx
    )
    assert pct > 0.95 and pval <= 0.05
    # The idle period is no change of weights, so constant weights while held give no null.
    alone = [{}, *({"A": 0.5, "B": 0.5} for _ in range(1, n))]
    args = {"reps": 20, "ticker_excess": tx}
    assert exposure_benchmark.exposure_null(returns, b_ex, exposures, weights=alone, **args) is None
    assert method(exposures) == WEIGHTS
    assert method([0.0, 0.5] + [1.0] * (n - 2)) == WEIGHTS  # it spreads by 7% (#4282)
    assert method([0.0] + [0.5] * 10 + [1.0] * (n - 11)) == EXPOSURE  # the exposure varies
    assert method([0.0] * 40 + [1.0] * 10 + [0.0] * 40) == WEIGHTS  # 81 placements in 90
    assert method([0.0, 1.0, 0.0]) == PLACEMENTS  # 3 placements in 3 periods
    assert method([0.0, 0.0]) is None


def test_ticker_excess_handles_dividends_futures_fx_carry_and_unlisted_bars():
    from open_familyoffice.evaluation.exposure_null import ticker_excess

    # Build a 4-bar market (3 periods): funded ETF with dividend, future, FX pair, late ticker.
    m = market(
        {
            "ETF": _daily_bars([100.0, 110.0, 110.0, 121.0]),
            "FUT": _daily_bars([50.0, 55.0, 55.0, 60.5]),
            "FX": _daily_bars([1.0, 1.02, 1.02, 1.02]),
            "LATE": _daily_bars([10.0, 12.0], start=2),
        },
        AT,
    )
    t1, t2, t3 = m.times[1], m.times[2], m.times[3]
    m = replace(
        m,
        dividends={**m.dividends, "ETF": {t2: 2.2}},  # 2% dividend on 110 -> +0.02
        multipliers={"FUT": 100.0},
        carry={"FX": {t1: 0.005, t2: 0.005, t3: 0.005}},
    )
    held = [{"ETF": 0.5, "FUT": 0.5, "FX": 0.5, "LATE": 0.5}] * 3
    bills = (0.01, 0.01, 0.01)
    tx = ticker_excess(m, held, bills)
    # Funded ETF subtracts bills and includes ex-date dividend.
    assert tx["ETF"] == pytest.approx([0.10 - 0.01, 0.02 - 0.01, 0.10 - 0.01])
    # Future posts no capital, so it does not subtract bills.
    assert tx["FUT"] == pytest.approx([0.10, 0.0, 0.10])
    # FX pair adds carry and does not subtract bills.
    assert tx["FX"] == pytest.approx([0.02 + 0.005, 0.005, 0.005])
    # LATE is unlisted for periods 0 and 1, then +20% minus 1% bill on period 2.
    assert tx["LATE"] == pytest.approx([0.0, 0.0, 0.20 - 0.01])
    # Empty bills defaults to 0.0; zero start close yields 0.0; empty/mismatched inputs return {}.
    assert ticker_excess(m, held, ())["ETF"] == pytest.approx([0.10, 0.02, 0.10])
    zero_m = replace(m, closes={**m.closes, "ETF": {**m.closes["ETF"], m.times[0]: 0.0}})
    assert ticker_excess(zero_m, held, bills)["ETF"][0] == 0.0
    assert ticker_excess(m, [{"MISSING": 1.0}] * 3, bills) == {}
    assert ticker_excess(m, held[:2], bills[:2]) == {}


def test_report_and_evaluate_use_weight_null_for_constant_exposure():
    # Two-ticker rotation at constant 100% exposure gets a non-degenerate weight-shift null.
    n = 50
    a_idx = {2, 7, 15, 24, 31, 43}
    a_prices, b_prices = [100.0], [100.0]
    for i in range(n - 1):
        a_prices.append(a_prices[-1] * (1.04 if i in a_idx else 0.995))
        b_prices.append(b_prices[-1] * (0.995 if i in a_idx else 1.02))
    reg, strat = _registry(["AAA", "BBB"], horizon="daily")
    recs = {
        Source("prices", "AAA"): _daily_bars(a_prices),
        Source("prices", "BBB"): _daily_bars(b_prices),
        cash.RISK_FREE: _bill_bars(n, 2.0),
    }
    bars_a = recs[Source("prices", "AAA")]
    a_days = {datetime.fromisoformat(bars_a[i]["time"]) for i in a_idx}

    def rot_policy(_data, now):
        return {"AAA": 1.0} if now in a_days else {"BBB": 1.0}

    ev_rot = evaluate(reg, recs, strat, rot_policy, AT, Settings(FREE, seed=2))
    assert exposure_benchmark.NULL_P in ev_rot.metrics
    assert ev_rot.metrics[exposure_benchmark.NULL_P].value <= 0.05

    # report() passes run.bills into ticker_excess and forwards settings.seed deterministically.
    m2 = market(
        {"AAA": _daily_bars(a_prices), "BBB": _daily_bars(b_prices)},
        AT,
    )
    bad_idx = {0, 2, 10, 15, 28, 39}
    bad_days = {m2.times[i] for i in bad_idx}
    run_bad = simulate(
        m2, lambda now, _d: {"AAA": 1.0} if now in bad_days else {"BBB": 1.0}, FREE, 10_000.0
    )
    run_bad = replace(run_bad, bills=tuple(0.03 * (i % 5) for i in range(len(run_bad.returns))))
    rep_s2 = exposure_benchmark.report(run_bad, m2, Settings(FREE, seed=2), excess=False)
    rep_s2_again = exposure_benchmark.report(run_bad, m2, Settings(FREE, seed=2), excess=False)
    rep_s9 = exposure_benchmark.report(run_bad, m2, Settings(FREE, seed=9), excess=False)
    assert rep_s2[exposure_benchmark.NULL_P].value == rep_s2_again[exposure_benchmark.NULL_P].value
    assert rep_s2[exposure_benchmark.NULL_P].value != rep_s9[exposure_benchmark.NULL_P].value
    from open_familyoffice.evaluation.exposure_null import ticker_excess

    tx_no_bills = ticker_excess(m2, run_bad.held, ())
    no_bills_null = exposure_benchmark.exposure_null(
        run_bad.returns,
        run_bad.returns,
        [1.0] * len(run_bad.returns),
        run_bad.bills,
        seed=2,
        weights=run_bad.held,
        ticker_excess=tx_no_bills,
    )
    assert no_bills_null is not None
    assert rep_s2[exposure_benchmark.NULL_P].value != no_bills_null[1]

    # Single-ticker constant 100% exposure omits NULL_P and pool_candidate says null does not apply.
    reg1, strat1 = _registry(["AAA"], horizon="daily")
    recs1 = {Source("prices", "AAA"): _daily_bars(a_prices), cash.RISK_FREE: _bill_bars(n, 2.0)}
    ev_const = evaluate(
        reg1, recs1, strat1, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE, seed=2)
    )
    assert exposure_benchmark.NULL_P not in ev_const.metrics
    assert exposure_benchmark.NULL_PCT not in ev_const.metrics
    pool_chk = next(c for c in ev_const.checks if c.name == im.POOL_CHECK)
    assert pool_chk.passed is False and pool_chk.reason == "exposure-matched null does not apply"
