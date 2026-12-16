"""Tests of the measures and study of the paper on ``football-flb-margin-free-equal`` (#3172)."""

from __future__ import annotations

import math
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import flb_margin_free_equal_measures as fm  # noqa: E402
import flb_margin_free_equal_study as study  # noqa: E402

START = datetime(2017, 12, 1, tzinfo=UTC)


def _times(n, step=7):
    return [START + timedelta(days=step * i) for i in range(n)]


def _record(n=60):
    times = _times(n)
    bills = [0.0001] * n
    a = [0.0001 if i < 3 else (0.004 if i % 3 else -0.003) for i in range(n)]
    b = [0.0001 if i < 5 else (0.003 if i % 4 else -0.004) for i in range(n)]
    c = [0.002 if i % 2 else -0.0015 for i in range(n)]
    sleeves = {study.BEST: a, "south": b, "england": c}
    port = [(x + y + z) / 3 for x, y, z in zip(a, b, c, strict=True)]
    series = [[t.isoformat(), r, bb] for t, r, bb in zip(times, port, bills, strict=True)]
    return {"series": series, "members": sleeves,
            "contributions": {study.BEST: 3.0, "south": 1.0, "england": 1.0},
            "weights": {k: 1 / 3 for k in sleeves}}  # fmt: skip


def test_span_years_counts_days_over_a_julian_year_and_needs_two_dates():
    assert fm.span_years([START, START + timedelta(days=1461)]) == pytest.approx(4.0)
    with pytest.raises(ValueError, match="at least 2"):
        fm.span_years([START])


def test_summarise_is_the_harness_summary_on_the_span():
    times = _times(3, step=365)
    s = fm.summarise([0.1, 0.1, 0.1], [0.0, 0.0, 0.0], times)
    assert s["total"] == pytest.approx(1.1**3 - 1)
    assert s["a year"] == pytest.approx(1.1 ** (3 / fm.span_years(times)) - 1)
    assert s["max drawdown"] == 0.0


def test_excess_subtracts_the_bills_date_by_date():
    assert fm.excess([0.3, 0.1], [0.1, 0.2]) == pytest.approx([0.2, -0.1])
    with pytest.raises(ValueError):
        fm.excess([0.1], [0.1, 0.2])


def test_mix_weights_each_sleeve_on_each_date():
    out = fm.mix({"a": [1.0, 2.0], "b": [3.0, 5.0]}, {"a": 0.25, "b": 0.5})
    assert out == pytest.approx([1.75, 3.0])


def test_correlation_is_pearsons():
    assert fm.correlation([1, 2, 3], [2, 4, 7]) == pytest.approx(
        statistics.correlation([1, 2, 3], [2, 4, 7])
    )
    assert fm.correlation([1, 2, 3], [3, 2, 1]) == pytest.approx(-1.0)


def test_risk_shares_sum_to_one_and_split_independent_equal_sleeves_by_their_variance():
    a = [1.0, -1.0, 1.0, -1.0]
    b = [2.0, 2.0, -2.0, -2.0]  # uncorrelated with a, four times its variance
    shares = fm.risk_shares({"a": a, "b": b}, {"a": 0.5, "b": 0.5})
    assert sum(shares.values()) == pytest.approx(1.0)
    assert shares["a"] == pytest.approx(0.2)
    assert shares["b"] == pytest.approx(0.8)


def test_tangency_weights_sum_to_one_and_follow_mean_over_variance_when_uncorrelated():
    a = [0.3, -0.1, 0.3, -0.1]  # mean 0.1, uncorrelated with b
    b = [0.2, 0.2, -0.1, -0.1]  # mean 0.05
    w = fm.tangency({"a": a, "b": b})
    assert sum(w.values()) == pytest.approx(1.0)
    ratio = (0.1 / statistics.variance(a)) / (0.05 / statistics.variance(b))
    assert w["a"] / w["b"] == pytest.approx(ratio)


def test_bound_is_the_root_of_the_sum_of_squares():
    assert fm.bound([0.3, 0.4]) == pytest.approx(0.5)


def test_deflated_is_the_psr_with_one_trial_and_falls_with_more_trials():
    sel = [0.01 if i % 3 else -0.01 for i in range(300)]
    one = fm.deflated(sel, [sel])
    assert one == pytest.approx(fm.metrics.psr(sel))
    worse = [0.01 if i % 2 else -0.012 for i in range(300)]
    flat = [0.005 if i % 2 else -0.005 for i in range(300)]
    many = fm.deflated(sel, [sel, worse, flat])
    assert many < one


def test_years_needed_is_about_six_point_two_over_the_square_of_the_sharpe_ratio():
    assert fm.years_needed(1.0) == pytest.approx(6.18, abs=0.01)
    assert fm.years_needed(0.5) == pytest.approx(4 * fm.years_needed(1.0))
    with pytest.raises(ValueError, match="above 0"):
        fm.years_needed(0.0)


def test_by_year_compounds_within_each_calendar_year():
    times = [datetime(2020, 1, 1), datetime(2020, 6, 1), datetime(2021, 1, 1)]
    assert fm.by_year([0.1, 0.1, -0.5], times) == pytest.approx({2020: 0.21, 2021: -0.5})


def test_wealth_compounds_from_one():
    assert fm.wealth([0.1, -0.5]) == pytest.approx([1.1, 0.55])


def test_rows_reads_the_dates_returns_bills_and_sleeves():
    rec = _record(4)
    times, returns, bills, sleeves = study.rows(rec)
    assert times[0] == START
    assert returns[1] == pytest.approx(rec["series"][1][1])
    assert bills == [0.0001] * 4
    assert set(sleeves) == {study.BEST, "south", "england"}


def test_cut_keeps_the_dates_after_the_start_up_to_the_end():
    times = _times(5)
    kept, (vals,) = study.cut(times, [[0, 1, 2, 3, 4]], times[1], times[3])
    assert kept == times[2:4]
    assert vals == [2, 3]
    assert study.cut(times, [[0, 1, 2, 3, 4]], None, None)[1][0] == [0, 1, 2, 3, 4]


def test_first_bet_is_the_first_date_off_the_bill_rate():
    assert study.first_bet([0.1, 0.1, 0.3, 0.1], [0.1] * 4) == 2


def test_sleeve_lines_give_runs_common_runs_correlations_shares_and_years():
    rec = _record()
    times, returns, bills, sleeves = study.rows(rec)
    lines = study.sleeve_lines(times, returns, bills, sleeves, rec)
    kinds = [x["experiment"] for x in lines]
    assert kinds.count("run") == 4 and kinds.count("common") == 4
    common = next(x for x in lines if x["experiment"] == "common")
    assert common["start"] == times[5].date().isoformat()  # the last sleeve's first bet
    run = next(x for x in lines if x["experiment"] == "run")
    assert run["run"] == "portfolio" and {"before", "after", "worst_year"} <= set(run)
    assert run["before"]["total"] != run["after"]["total"]
    shares = next(x for x in lines if x["experiment"] == "shares")
    assert sum(shares["risk"].values()) == pytest.approx(1.0)
    pairs = next(x for x in lines if x["experiment"] == "correlations")["pairs"]
    assert len(pairs) == 3
    years = next(x for x in lines if x["experiment"] == "years")
    assert years["columns"][0] == "portfolio"
    assert [r[0] for r in years["rows"]] == sorted({t.year for t in times})


def test_weight_lines_give_the_curve_from_zero_to_one_and_the_named_mixes():
    rec = _record()
    times, _, bills, sleeves = study.rows(rec)
    curve, mixes = study.weight_lines(times, bills, sleeves)
    assert [r[0] for r in curve["rows"]] == study.WEIGHTS
    alone = next(r for r in mixes["rows"] if r["mix"] == "Portugal alone")
    assert curve["rows"][-1][1] == pytest.approx(alone["sharpe"])
    without = next(r for r in mixes["rows"] if r["mix"] == "without Portugal")
    assert without["weights"][study.BEST] == 0.0
    assert without["weights"]["south"] == 0.5
    inv = next(r for r in mixes["rows"] if r["mix"] == "inverse volatility")
    assert sum(inv["weights"].values()) == pytest.approx(1.0)
    assert mixes["bound"] > 0


def test_length_line_gives_the_years_at_the_sharpe_ratio_and_at_half_of_it():
    lines = [
        {"experiment": "run", "run": "portfolio", "sharpe": 0.5},
        {"experiment": "run", "run": study.BEST, "sharpe": 1.0},
    ]
    rows = study.length_line(lines)["rows"]
    assert rows[0][0] == "portfolio"
    assert rows[1][2] == pytest.approx(fm.years_needed(1.0))
    assert rows[1][3] == pytest.approx(fm.years_needed(0.5))


def test_wealth_line_keeps_each_months_last_date():
    times = [datetime(2020, 1, 5), datetime(2020, 1, 20), datetime(2020, 2, 3)]
    line = study.wealth_line(times, [0.1, 0.1, 0.1], [0.0] * 3, {"a": [0.0, 0.5, 0.0]})
    assert line["columns"] == ["portfolio", "a", "bills"]
    assert [r[0] for r in line["rows"]] == ["2020-01-20", "2020-02-03"]
    assert line["rows"][0][1:] == pytest.approx([1.21, 1.5, 1.0])


def test_plain_writes_a_nan_as_null_and_other_values_as_text():
    assert study._plain(math.nan) is None
    assert study._plain(datetime(2020, 1, 1)) == "2020-01-01 00:00:00"


def test_difference_line_tests_the_mix_against_the_best_sleeve():
    rec = _record()
    _, returns, bills, sleeves = study.rows(rec)
    line = study.difference_line(returns, bills, sleeves)
    assert line["experiment"] == "difference"
    assert 0.0 <= line["p_hac"] <= 1.0 and 0.0 < line["p_bootstrap"] <= 1.0
    mine, best = fm.excess(returns, bills), fm.excess(sleeves[study.BEST], bills)
    assert line["delta"] == pytest.approx(study.sharpe_test.difference(mine, best))
