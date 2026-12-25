"""A strategy's mean return and its time-average growth rate, each with its error (#451)."""

import math

import pytest

from open_familyoffice.evaluation import harness_checks
from open_familyoffice.evaluation.stats import growth
from open_familyoffice.evaluation.stats.metrics import long_run_variance
from open_familyoffice.site.labels import label


def test_plus_fifty_minus_forty_averages_five_percent_but_loses_over_five():
    returns = [0.5, -0.4] * 10
    assert growth.mean_return(returns, 0).value == pytest.approx(0.05)
    rate = growth.growth_rate(returns, 0).value
    assert rate == pytest.approx(0.5 * (math.log(1.5) + math.log(0.6)))
    assert rate == pytest.approx(-0.0527, abs=1e-4)


def test_the_errors_are_the_newey_west_errors_of_a_mean():
    returns = [0.01, -0.02, 0.03, 0.0, 0.02, -0.01]
    n = len(returns)
    for lags in (0, 1):
        assert growth.mean_return(returns, lags).se == pytest.approx(
            math.sqrt(long_run_variance(returns, lags) / n)
        )
        logs = [math.log1p(r) for r in returns]
        assert growth.growth_rate(returns, lags).se == pytest.approx(
            math.sqrt(long_run_variance(logs, lags) / n)
        )
    assert growth.mean_return([0.01, 0.01], 0).se == 0.0  # no spread: no error


def test_ruin_and_bad_input_are_refused():
    with pytest.raises(ValueError, match="a return of -100% is ruin"):
        growth.growth_rate([0.1, -1.0], 0)
    with pytest.raises(ValueError, match="-150% is ruin"):
        growth.growth_rate([-1.5, 0.1], 0)
    with pytest.raises(ValueError, match=r"1 return\(s\): the growth rate's error"):
        growth.growth_rate([0.1], 0)
    with pytest.raises(ValueError, match=r"1 return\(s\): the mean return's error"):
        growth.mean_return([0.1], 0)
    with pytest.raises(ValueError, match=r"lags 2 is not in \[0, 2\)"):
        growth.mean_return([0.1, 0.2], 2)
    with pytest.raises(ValueError, match=r"lags -1 is not in \[0, 2\)"):
        growth.mean_return([0.1, 0.2], -1)
    assert growth.growth_rate([0.1, -0.99], 1).value == pytest.approx(
        0.5 * (math.log(1.1) + math.log(0.01))
    )  # just above ruin still counts


def test_a_run_reports_both_side_by_side_and_a_ruined_run_only_the_mean():
    returns = [0.5, -0.4] * 10
    found = harness_checks.averages(returns)
    assert list(found) == ["mean return", "growth rate"]
    assert found["growth rate"].value < 0 < found["mean return"].value
    lags = min(5, len(returns) - 1)
    assert found["growth rate"] == growth.growth_rate(returns, lags)
    assert found["mean return"] == growth.mean_return(returns, lags)
    assert list(harness_checks.averages([0.1, -1.0, 0.0])) == ["mean return"]
    assert harness_checks.averages([0.1]) == {}
    assert list(harness_checks.averages([0.1, 0.2])) == ["mean return", "growth rate"]  # 1 lag
    assert label("growth rate") == "Growth rate, the mean log return a period"
    assert label("mean return") == "Mean return, a period"


def test_a_short_run_uses_every_lag_it_has():
    returns = [0.1, -0.05, 0.2]  # 3 returns: 2 lags, fewer than 5
    found = harness_checks.averages(returns)
    assert found["mean return"] == growth.mean_return(returns, 2)
    assert found["growth rate"] == growth.growth_rate(returns, 2)
    assert found["mean return"] != growth.mean_return(returns, 1)
