"""A strategy's beta: against its benchmark and the market factor, up and down (#593)."""

import random
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest
import statsmodels.api as sm

from open_familyoffice.evaluation import betas
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.harness import Run
from open_familyoffice.store.store import KNOWN

DAY = timedelta(days=1)
START = datetime(2020, 1, 1, tzinfo=UTC)


def noise(n, seed=1, scale=0.01):
    r = random.Random(seed)
    return [r.gauss(0, scale) for _ in range(n)]


def run(returns, bills=()):
    return Run(tuple(f"t{i}" for i in range(len(returns))), tuple(returns), 0.0, 0.0, (),
               False, bills=tuple(bills))  # fmt: skip


def factor(days):
    """The market factor's stored lines: one per day, known at once."""
    return {betas.MARKET: [{"time": t.isoformat(), "values": {"value": v, KNOWN: 0.0},
                            "seen_at": t.isoformat()} for t, v in days]}  # fmt: skip


# The regression


def test_the_error_matches_statsmodels_hac_with_the_same_lags_and_no_correction():
    x = noise(200, seed=2)
    y = [0.3 * a + e + 0.2 * b for a, e, b in zip(x, noise(200, seed=3), [0.0, *noise(199)],
                                                    strict=True)]  # fmt: skip
    ours = betas.regression(y, [x], 4)
    fit = sm.OLS(np.asarray(y), sm.add_constant(np.asarray(x))).fit(
        cov_type="HAC", cov_kwds={"maxlags": 4, "use_correction": False}
    )
    assert [e.value for e in ours] == pytest.approx(list(fit.params))
    assert [e.se for e in ours] == pytest.approx(list(fit.bse))


def test_with_no_lags_the_error_is_white_s():
    x, y = noise(50, seed=4), noise(50, seed=5)
    fit = sm.OLS(np.asarray(y), sm.add_constant(np.asarray(x))).fit(cov_type="HC0")
    assert [e.se for e in betas.regression(y, [x], 0)] == pytest.approx(list(fit.bse))


def test_a_planted_beta_is_recovered_within_its_error():
    m = noise(500, seed=6)
    y = [0.001 + 0.5 * a + e for a, e in zip(m, noise(500, seed=7, scale=0.005), strict=True)]
    found = betas.beta(y, m, 5)
    assert abs(found.value - 0.5) < 3 * found.se and 0 < found.se < 0.05


def test_a_planted_kink_gives_a_down_beta_of_one_and_an_up_beta_of_zero():
    m = noise(800, seed=8)
    y = [min(a, 0.0) + e for a, e in zip(m, noise(800, seed=9, scale=0.002), strict=True)]
    down, up = betas.split(y, m, 5)
    assert down.value == pytest.approx(1.0, abs=3 * down.se)
    assert up.value == pytest.approx(0.0, abs=3 * up.se)
    assert down.se > 0 and up.se > 0


def test_a_regression_refuses_mismatched_columns_or_too_few_periods():
    with pytest.raises(ValueError, match="a column's length differs from the returns' 3"):
        betas.regression([1.0, 2.0, 3.0], [[1.0, 2.0]], 0)
    with pytest.raises(ValueError, match=r"^2 period\(s\): 2 coefficients need more$"):
        betas.regression([1.0, 2.0], [[1.0, 3.0]], 0)


# The market factor


def test_a_period_compounds_the_factor_s_days_after_its_start_up_to_its_end():
    times = [START, START + 2 * DAY, START + 3 * DAY, START + 5 * DAY]
    records = factor([(START, 0.5), (START + DAY, 0.1), (START + 2 * DAY, 0.1),
                      (START + 3 * DAY, -0.5)])  # fmt: skip
    found = betas.market_returns(records, START + 30 * DAY, times)
    assert found[0] == pytest.approx(1.1 * 1.1 - 1)  # day 0 is the start, so it is left out
    assert found[1] == pytest.approx(-0.5)
    assert found[2] is None  # no factor day in the period


def test_a_factor_day_not_yet_known_is_left_out():
    times = [START, START + DAY, START + 2 * DAY]
    lines = factor([(START + DAY, 0.1), (START + 2 * DAY, 0.2)])
    lines[betas.MARKET][1]["values"][KNOWN] = (START + 60 * DAY).timestamp()
    found = betas.market_returns(lines, START + 10 * DAY, times)
    assert found[0] == pytest.approx(0.1) and found[1] is None
    assert betas.market_returns({}, START, times) == [None, None]


# The report


def test_the_report_gives_each_beta_on_excess_returns_over_the_bills():
    n = 300
    times = [START + i * DAY for i in range(n + 1)]
    m = noise(n, seed=10)
    bills = [0.0001] * n
    strategy = [b + 0.8 * a + e for a, b, e in zip(m, bills, noise(n, seed=11, scale=0.002),
                                                   strict=True)]  # fmt: skip
    benchmark = [b + a for a, b in zip(m, bills, strict=True)]
    records = factor(list(zip(times[1:], m, strict=True)))
    out = betas.report(run(strategy, bills), run(benchmark, bills), times, records,
                       times[-1] + 100 * DAY)  # fmt: skip
    assert out["beta, benchmark"].value == pytest.approx(0.8, abs=0.02)
    assert out["beta, market"].value == pytest.approx(0.8, abs=0.02)
    assert out["beta, market down"].value == pytest.approx(0.8, abs=0.05)
    assert out["beta, market up"].value == pytest.approx(0.8, abs=0.05)
    assert out["beta, market periods"] == Estimate(n)
    # Taken over the bills: a constant bill of 1% a period doesn't move the beta.
    shifted = betas.report(run([r + 0.01 for r in strategy], [0.0101] * n),
                           run([r + 0.01 for r in benchmark], [0.0101] * n), times, records,
                           times[-1] + 100 * DAY)  # fmt: skip
    assert shifted["beta, market"].value == pytest.approx(out["beta, market"].value)


def test_without_bills_the_returns_are_taken_raw():
    times = [START + i * DAY for i in range(6)]
    strategy, benchmark = [0.01, -0.02, 0.03, 0.0, 0.01], [0.02, -0.01, 0.02, 0.01, 0.0]
    out = betas.report(run(strategy), run(benchmark), times, {}, times[-1])
    assert out["beta, benchmark"] == betas.beta(strategy, benchmark, 4)
    assert "beta, market" not in out  # no factor in the records


def test_too_few_periods_give_no_beta():
    times = [START + i * DAY for i in range(5)]
    records = factor([(t, 0.01 * i - 0.015) for i, t in enumerate(times[1:])])
    three = betas.report(run([0.01, 0.02, 0.0]), run([0.0, 0.01, 0.02]), times[:4], records,
                         times[-1] + 100 * DAY)  # fmt: skip
    assert "beta, market" not in three and "beta, benchmark" in three  # 3 factor periods
    four = betas.report(run([0.01, 0.02, 0.0, 0.01]), run([0.0, 0.01, 0.02, 0.0]), times,
                        records, times[-1] + 100 * DAY)  # fmt: skip
    assert "beta, market" in four
    two = betas.report(run([0.01, 0.02]), run([0.0, 0.01]), times[:3], {}, times[2])
    assert two == {}


@pytest.mark.parametrize(("moves", "split"), [
    ([-0.01, -0.02, -0.03, 0.01, 0.02], True),  # exactly 2 rises
    ([-0.01, 0.01, 0.02, 0.03, 0.04], False),  # one fall: no down slope
    ([-0.01, -0.02, -0.03, -0.04, 0.01], False),  # one rise: no up slope
    ([0.0, 0.0, -0.01, -0.02, 0.01], False),  # a flat day is on neither side
])  # fmt: skip
def test_the_down_and_up_betas_need_two_periods_on_each_side(moves, split):
    times = [START + i * DAY for i in range(len(moves) + 1)]
    records = factor(list(zip(times[1:], moves, strict=True)))
    strategy = [0.5 * m + 0.001 * i for i, m in enumerate(moves)]
    out = betas.report(run(strategy), run(moves), times, records, times[-1] + 100 * DAY)
    assert "beta, market" in out
    assert ("beta, market down" in out) is split and ("beta, market up" in out) is split


def test_the_lags_never_exceed_the_periods(monkeypatch):
    seen = []
    real = betas.regression

    def spy(y, columns, lags):
        seen.append((len(y), lags))
        return real(y, columns, lags)

    monkeypatch.setattr(betas, "regression", spy)
    times = [START + i * DAY for i in range(5)]
    betas.report(run([0.01, 0.02, 0.0, 0.03]), run([0.0, 0.01, 0.02, 0.01]), times, {}, times[-1])
    assert seen == [(4, 3)]
    big = [START + i * DAY for i in range(21)]
    betas.report(run(noise(20)), run(noise(20, seed=2)), big, {}, big[-1])
    assert seen[-1] == (20, betas.LAGS)


def test_a_benchmark_on_other_times_is_refused():
    times = [START + i * DAY for i in range(5)]
    with pytest.raises(ValueError):
        betas.report(run([0.01, 0.02, 0.0, 0.01]), run([0.0, 0.01, 0.02]), times, {}, times[-1])


def test_a_back_filled_factor_day_counts_from_its_own_time_plus_the_french_delay():
    times = [START, START + DAY]
    pulled = (START + 365 * DAY).isoformat()  # a pull a year later, with no known time
    lines = {betas.MARKET: [{"time": (START + DAY).isoformat(), "values": {"value": 0.1},
                             "seen_at": pulled}]}  # fmt: skip
    assert betas.market_returns(lines, START + 80 * DAY, times) == [pytest.approx(0.1)]
    assert betas.market_returns(lines, START + 60 * DAY, times) == [None]  # 70 days not yet


def test_times_that_dont_match_the_run_are_refused():
    times = [START + i * DAY for i in range(7)]  # 6 periods for a run of 5
    records = factor([(t, 0.01) for t in times[1:]])
    with pytest.raises(ValueError):
        betas.report(run(noise(5)), run(noise(5, seed=2)), times, records, times[-1])
