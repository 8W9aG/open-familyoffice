"""The Fama–French factors and momentum: loadings, alpha after them, and R² (#1842)."""

import math
import random
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest
import statsmodels.api as sm

from open_familyoffice.evaluation import betas, factors
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.harness import Run
from open_familyoffice.site import labels
from open_familyoffice.store.store import KNOWN

DAY = timedelta(days=1)
START = datetime(2020, 1, 1, tzinfo=UTC)
FF5, CARHART = "FF5 + momentum", "Carhart"
# The planted loadings of each model's columns, and the alpha a period.
PLANTED = {"Mkt-RF": 0.9, "SMB": 0.4, "HML": -0.3, "RMW": 0.2, "CMA": 0.0, "Mom": 0.5}
ALPHA = 0.0004


def noise(n, seed, scale=0.01):
    r = random.Random(seed)
    return [r.gauss(0, scale) for _ in range(n)]


def lines(days):
    """One factor's stored lines: one per day, known at once."""
    return [{"time": t.isoformat(), "values": {"value": v, KEY: 0.0}, "seen_at": t.isoformat()}
            for t, v in days]  # fmt: skip


KEY = KNOWN


def world(n=400, gone=(), last=None, seed=1):
    """A run on n daily periods whose excess returns follow :data:`PLANTED` on the FF5 file.

    ``gone`` names the files that have no lines at all. ``last`` is the last day that every
    factor has, so that the newer periods have no factor value.
    """
    times = [START + i * DAY for i in range(n + 1)]
    ends = times[1:]
    by_column = {c: noise(n, seed + i) for i, c in enumerate(PLANTED)}
    y = [ALPHA + sum(PLANTED[c] * by_column[c][i] for c in PLANTED) + e
         for i, e in enumerate(noise(n, seed + 99, 0.002))]  # fmt: skip
    records = {}
    for columns in factors.MODELS.values():
        for c, source in columns.items():
            if source.symbol.split(".")[0] in gone:
                continue
            records[source] = lines((t, v) for t, v in zip(ends, by_column[c], strict=True)
                                    if last is None or t <= last)  # fmt: skip
    run = Run(tuple(times[:-1]), tuple(y), 0.0, 0.0, (), False)
    return run, times, records, y, by_column


AT = START + 1000 * DAY


def test_the_fit_recovers_planted_loadings_and_alpha_within_their_errors():
    run, times, records, _, _ = world()
    out = factors.report(run, times, records, AT)
    for c, b in PLANTED.items():
        found = out[f"{FF5} {c}: loading"]
        assert abs(found.value - b) < 4 * found.se and 0 < found.se < 0.05
    per_year = 400 / (400 / 365.25)
    alpha = out[f"{FF5} alpha: a year"]
    assert abs(alpha.value - ALPHA * per_year) < 4 * alpha.se
    assert out[f"{FF5}: R²"].value > 0.95
    assert out[f"{FF5}: periods"] == Estimate(400) and out[f"{FF5}: left out"] == Estimate(0)
    # Carhart reads the ff3 file, whose columns here are the same draws, without RMW and CMA.
    assert f"{CARHART} RMW: loading" not in out
    assert out[f"{CARHART} Mom: loading"].value == pytest.approx(0.5, abs=0.05)


def test_the_estimates_match_statsmodels_hac_with_the_market_beta_s_lags():
    _, _, _, y, cols = world(n=200, seed=5)
    columns = [cols[c] for c in PLANTED]
    found, r2 = factors.fit(y, columns, betas.LAGS)
    fit = sm.OLS(np.asarray(y), sm.add_constant(np.column_stack(columns))).fit(
        cov_type="HAC", cov_kwds={"maxlags": betas.LAGS, "use_correction": False})  # fmt: skip
    assert [e.value for e in found] == pytest.approx(list(fit.params))
    assert [e.se for e in found] == pytest.approx(list(fit.bse))
    assert r2 == pytest.approx(fit.rsquared)


def test_returns_with_no_variance_have_an_r2_of_0():
    assert factors.fit([0.01] * 10, [noise(10, 3)], 0)[1] == 0.0
    at_flat = [0.0, 2 * labels.FLAT] * 5  # a spread of exactly FLAT is none
    assert factors.fit(at_flat, [noise(10, 3)], 0)[1] == 0.0
    assert factors.fit([0.0, 3 * labels.FLAT] * 5, [noise(10, 3)], 0)[1] > 0


def test_the_fit_is_over_the_bills_when_the_run_has_them():
    run, times, records, y, _ = world(n=120)
    bills = tuple(0.0001 * (i % 3) for i in range(120))
    paid = Run(run.times, tuple(r + b for r, b in zip(y, bills, strict=True)), 0.0, 0.0, (),
               False, bills=bills)  # fmt: skip
    over, raw = factors.report(paid, times, records, AT), factors.report(run, times, records, AT)
    assert list(over) == list(raw)
    for name, e in raw.items():
        assert over[name].value == pytest.approx(e.value, rel=1e-9, abs=1e-12)


def test_periods_with_no_factor_value_are_left_out_and_counted():
    run, times, records, _, _ = world(last=START + 300 * DAY)
    out = factors.report(run, times, records, AT)
    assert out[f"{FF5}: periods"] == Estimate(300) and out[f"{FF5}: left out"] == Estimate(100)
    assert out[f"{CARHART}: left out"] == Estimate(100)


def test_a_span_with_no_five_factor_values_gets_carhart_only():
    run, times, records, _, _ = world(gone=("ff5",))  # as a span before 1963
    out = factors.report(run, times, records, AT)
    assert not any(k.startswith(FF5) for k in out)
    assert out[f"{CARHART}: periods"] == Estimate(400)
    assert out[f"{CARHART} SMB: loading"].value == pytest.approx(0.4, abs=0.05)


def test_the_alpha_a_year_is_the_intercept_times_the_run_s_periods_a_year():
    run, times, records, y, cols = world(n=60)
    out = factors.report(run, times, records, AT)
    intercept = factors.fit(y, [cols[c] for c in PLANTED], betas.LAGS)[0][0]
    per_year = 60 / (60 / 365.25)  # 60 periods over 60 days
    assert out[f"{FF5} alpha: a year"].value == pytest.approx(intercept.value * per_year)
    assert out[f"{FF5} alpha: a year"].se == pytest.approx(intercept.se * per_year)


def test_the_fewest_periods_of_a_fit_cover_every_lag():
    least = min(factors.PER_COEFFICIENT * (len(m) + 1) for m in factors.MODELS.values())
    assert least - 1 >= betas.LAGS


def test_too_few_periods_give_no_fit():
    least = factors.PER_COEFFICIENT * (len(factors.MODELS[FF5]) + 1)  # 21
    run, times, records, _, _ = world(n=least - 1)
    out = factors.report(run, times, records, AT)
    assert not any(k.startswith(FF5) for k in out)  # 20 periods are too few for 7
    assert f"{CARHART}: R²" in out  # but not for Carhart's 5
    run, times, records, _, _ = world(n=least)
    assert f"{FF5}: R²" in factors.report(run, times, records, AT)
    assert factors.report(*world(n=1)[:3], AT) == {}


def test_a_factor_not_yet_published_at_the_evaluation_is_not_read():
    run, times, records, _, _ = world()
    assert factors.report(run, times, records, START) == {}


def test_every_name_s_ending_has_a_format():
    run, times, records, _, _ = world()
    for name in factors.report(run, times, records, AT):
        assert any(name.endswith(end) for end in labels.ENDINGS), name
    assert labels.text(f"{FF5}: R²", 0.734) == "73.4%"
    assert labels.text(f"{FF5} alpha: a year", 0.012, 0.004) == "+1.2% ± 0.4%"


def test_the_record_keeps_each_model_s_fit_from_either_form_of_the_metrics():
    run, times, records, _, _ = world()
    out = factors.report(run, times, records, AT)
    kept = factors.recorded(out)
    assert list(kept) == [FF5, CARHART]
    assert kept[FF5]["periods"] == 400 and kept[FF5]["left out"] == 0
    assert list(kept[FF5]["loadings"]) == list(PLANTED)
    mkt = out[f"{FF5} Mkt-RF: loading"]
    assert kept[FF5]["loadings"]["Mkt-RF"] == [float(f"{mkt.value:.6g}"), float(f"{mkt.se:.6g}")]
    as_dicts = {k: {"value": e.value, "se": e.se} for k, e in out.items()}
    assert factors.recorded(as_dicts) == kept
    assert factors.recorded({"sharpe": Estimate(1.0)}) == {}
    assert factors.recorded({f"{CARHART}: R²": Estimate(0.5), f"{CARHART}: periods": Estimate(9),
                             f"{CARHART}: left out": Estimate(0),
                             f"{CARHART} alpha: a year": Estimate(0.01),
                             **{f"{CARHART} {c}: loading": Estimate(0.1)
                                for c in factors.MODELS[CARHART]}})[CARHART]["alpha"] == [
        0.01, None]  # fmt: skip


def test_the_page_shows_a_table_and_a_sentence():
    fits = {FF5: {"alpha": [0.012, 0.015], "loadings": {c: [0.5, 0.1] for c in PLANTED},
                  "r2": 0.7, "periods": 1200, "left out": 40},
            CARHART: {"alpha": [0.02, None], "loadings": {"Mkt-RF": [1.0, None], "SMB": [0, 0],
                                                          "HML": [0, 0], "Mom": [0, 0]},
                      "r2": 0.65, "periods": 1240, "left out": 0}}  # fmt: skip
    shown = factors.view(fits)
    assert shown["columns"] == list(PLANTED)
    assert shown["line"] == (
        "70% of the return's variance comes from the factors"
        " (FF5 + momentum); alpha after the factors is +1.2% a year (t 0.8)."
    )
    first, second = shown["rows"]
    assert first == {"model": FF5, "loadings": ["0.50 ± 0.10"] * 6, "alpha": "+1.2% ± 1.5%",
                     "t": "0.8", "r2": "70%", "periods": "1,200 (40 left out)"}  # fmt: skip
    assert second["loadings"] == ["1.00", "0.00 ± 0.00", "0.00 ± 0.00", "", "", "0.00 ± 0.00"]
    assert (second["t"], second["periods"], second["alpha"]) == ("", "1,240", "+2.0%")
    assert factors.view({CARHART: fits[CARHART]})["line"].endswith("+2.0% a year.")
    assert factors.view({}) is None


def test_the_page_reads_the_fits_of_the_record_that_counts():
    fit = {"alpha": [0.0, None], "loadings": {}, "r2": 0.1, "periods": 30, "left out": 0}
    kept = SimpleNamespace(record={factors.FACTORS: {CARHART: fit}})
    run, times, records, _, _ = world()
    evaluation = SimpleNamespace(metrics=factors.report(run, times, records, AT))
    assert factors.fits_of(None, kept) == {CARHART: fit}
    assert list(factors.fits_of(evaluation, kept)) == [FF5, CARHART]
    assert factors.fits_of(None, SimpleNamespace(record={})) == {}
    assert factors.fits_of(None, None) == {}


def test_the_market_beta_reads_through_the_same_compounding():
    _, times, records, _, cols = world(n=30)
    records[betas.MARKET] = records[factors.MODELS[CARHART]["Mkt-RF"]]
    got = betas.market_returns(records, AT, times)
    assert got == pytest.approx(cols["Mkt-RF"])
    assert got == betas.compounded(records, betas.MARKET, AT, times)


# Hourly runs


HOUR = timedelta(hours=1)


def test_an_hourly_run_is_compounded_to_days_and_a_daily_run_stays():
    start = datetime(2024, 1, 1, 22, tzinfo=UTC)
    times = [start + i * HOUR for i in range(6)]  # 22:00 to 03:00
    days, y = factors.by_day(times, [0.01, 0.02, 0.03, 0.04, 0.05])
    assert days == [start, times[1], times[5]]  # 23:00 ends 1 January, 00:00 to 03:00 the 2nd
    assert y == pytest.approx([0.01, 1.02 * 1.03 * 1.04 * 1.05 - 1])
    daily = [START + i * DAY for i in range(4)]
    assert factors.by_day(daily, [0.1, 0.2, 0.3]) == (daily, [0.1, 0.2, 0.3])
    # The first period ends on its start's day, and still stays its own.
    assert factors.by_day([start, start + HOUR], [0.5]) == ([start, start + HOUR], [0.5])


def test_an_hourly_run_is_fitted_on_its_days():
    run, times, records, y, _ = world(n=200)
    hours = [times[0]] + [t + h * HOUR for t in times[1:] for h in (6, 12)]  # one UTC day
    halves = [x for r in y for x in (math.sqrt(1 + r) - 1,) * 2]  # each day in two halves
    daily = factors.fits(times, y, records, AT)
    hourly = factors.fits(hours, halves, records, AT)
    assert list(hourly) == list(daily)
    for name, e in daily.items():
        span = 200 / 200.5 if name.endswith(": a year") else 1  # the last day ends 12 hours on
        assert hourly[name].value == pytest.approx(e.value * span, rel=1e-6, abs=1e-9), name


def test_a_period_with_no_factor_day_joins_the_next_one_that_has_one():
    times = [START + i * DAY for i in range(6)]
    y = [0.01, 0.02, 0.03, 0.04, 0.05]
    values = [[0.1, None, None, 0.2, None]]  # a weekend, then a weekday, then the newest day
    rows, last = factors.on_factor_days(times, y, values)
    assert rows == [(1, (pytest.approx(0.01), [0.1])),
                    (3, (pytest.approx(1.02 * 1.03 * 1.04 - 1), [0.2]))]  # fmt: skip
    assert last == times[4]
    assert factors.on_factor_days(times, y, [[None] * 5]) == ([], times[0])


def test_a_seven_day_run_s_weekends_join_monday_and_nothing_is_left_out():
    run, times, records, y, _ = world(n=210)
    weekdays = {s: [ln for ln in lines if datetime.fromisoformat(ln["time"]).weekday() < 5]
                for s, lines in records.items()}  # fmt: skip
    out = factors.report(run, times, weekdays, AT)
    assert out[f"{FF5}: periods"] == Estimate(150)  # 30 weeks of 5 factor days
    assert out[f"{FF5}: left out"] == Estimate(0)  # the run ends on a Monday's factor day
    per_year = 150 / (210 / 365.25)
    assert out[f"{FF5} alpha: a year"].value == pytest.approx(
        factors.fit(*_joined(y, times), betas.LAGS)[0][0].value * per_year)  # fmt: skip


def _joined(y, times):
    """The returns and the planted factors joined on weekdays, as the fit joins them."""
    _, _, _, _, cols = world(n=210)
    out, xs, growth = [], [[] for _ in PLANTED], 1.0
    for i, end in enumerate(times[1:]):
        growth *= 1 + y[i]
        if end.weekday() < 5:
            out.append(growth - 1)
            for k, c in enumerate(PLANTED):
                xs[k].append(cols[c][i])
            growth = 1.0
    return out, xs
