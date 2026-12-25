"""Tests of the measures and helpers of the paper on ``crypto-vol-managed-variance-30d`` (#2544)."""

# Reads data: units

from __future__ import annotations

import math
import statistics
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import cryptovol_window_experiments as we  # noqa: E402
import cryptovol_window_model as wm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402

NAMES = ("rule-net", "rule-gross", "variance-net", "root-net", "book-gross", "equal-net",
         "btc-hold", "rule-at-variance", "root-matched")  # fmt: skip


def _run(returns, *, gross=0.5, start=datetime(2016, 1, 2, tzinfo=UTC)):
    n = len(returns)
    times = tuple((start + timedelta(days=i)).isoformat() for i in range(n))
    return Run(times=times, returns=tuple(returns), turnover=0.01, costs=0.0, trades=(),
               short=False, held=tuple({"A": gross} for _ in range(n)),
               bills=tuple([0.0001] * n))  # fmt: skip


def _runs(n=900, start=datetime(2016, 1, 2, tzinfo=UTC)):
    rng = np.random.default_rng(3)
    return {k: _run([float(x) for x in rng.normal(0.002, 0.03, n)], gross=0.4 + i / 20,
                    start=start)
            for i, k in enumerate(NAMES)}  # fmt: skip


def test_month_starts_find_the_first_day_of_each_month():
    times = ["2016-01-30", "2016-01-31", "2016-02-01", "2016-02-02", "2016-03-01"]
    assert wm.month_starts(times) == [0, 2, 4]
    assert wm.month_starts([]) == []


def test_forecast_rows_skip_starts_without_a_full_window_or_horizon():
    book = [0.01 * ((-1) ** i) * (1 + i % 3) for i in range(20)]
    rows = wm.forecast_rows(book, [2, 5, 10, 16], (2, 5), 4)
    assert [r["start"] for r in rows] == [5, 10, 16]
    first = rows[0]
    assert first["prior"][5] == pytest.approx(cm.trailing_vol(book, 5, 5))
    assert first["prior"][2] == pytest.approx(cm.trailing_vol(book, 5, 2))
    assert first["next"] == pytest.approx(statistics.stdev(book[5:9]) * math.sqrt(cm.ANN))
    assert wm.forecast_rows(book, [17], (2,), 4) == []


def test_forecast_score_is_perfect_for_a_proportional_forecast():
    prior = [0.2, 0.4, 0.8, 1.6]
    got = wm.forecast_score(prior, [2 * x for x in prior])
    assert got["n"] == 4 and got["rank"] == pytest.approx(1.0)
    assert got["slope"] == pytest.approx(1.0) and got["r2"] == pytest.approx(1.0)
    assert got["mae_log"] == pytest.approx(math.log(2))


@pytest.mark.filterwarnings("ignore::RuntimeWarning")  # a constant series has no rank correlation
def test_forecast_score_has_no_r2_for_a_constant_outcome():
    flat = wm.forecast_score([0.2, 0.4, 0.8, 1.6], [0.5, 0.5, 0.5, 0.5])
    assert math.isnan(flat["r2"]) and flat["slope"] == pytest.approx(0.0)


def test_forecast_score_matches_a_fit_on_logs():
    prior, nxt = [0.3, 0.5, 0.7, 0.9, 1.2], [0.4, 0.45, 0.9, 0.7, 1.0]
    got = wm.forecast_score(prior, nxt)
    lx, ly = np.log(prior), np.log(nxt)
    assert got["slope"] == pytest.approx(np.polyfit(lx, ly, 1)[0])
    assert got["r2"] == pytest.approx(np.corrcoef(lx, ly)[0, 1] ** 2)
    assert got["mae_log"] == pytest.approx(float(np.mean(np.abs(ly - lx))))


@pytest.mark.parametrize(("prior", "nxt"), [([0.1, 0.2], [0.1, 0.2]), ([0.1, 0.2, 0.3], [0.1])])
def test_forecast_score_refuses_short_or_unequal_series(prior, nxt):
    with pytest.raises(ValueError, match="forecast_score needs"):
        wm.forecast_score(prior, nxt)


def test_scale_changes_measure_the_moves_between_quarters():
    got = wm.scale_changes([1.0, 0.5, 0.6, 0.6, 0.2])
    assert got["mean_change"] == pytest.approx((0.5 + 0.1 + 0.0 + 0.4) / 4)
    assert got["large_share"] == pytest.approx(2 / 4)
    with pytest.raises(ValueError, match="at least two"):
        wm.scale_changes([0.5])


def test_with_window_changes_only_the_window():
    registry = units.load()
    rule = registry.strategies[we.UNIT]
    got = we.with_window(rule, 45)
    assert got.parameters["vol_window"] == 45
    assert {k: v for k, v in got.parameters.items() if k != "vol_window"} == {
        k: v for k, v in rule.parameters.items() if k != "vol_window"}  # fmt: skip
    assert rule.parameters["vol_window"] == 30


def test_run_lines_measure_each_run_and_test_each_pair(monkeypatch):
    monkeypatch.setattr(cm, "DD_REPS", 5)
    runs = _runs(400)
    lines = we.run_lines(runs)
    measured = {x["name"]: x for x in lines if x["experiment"] == "run"}
    assert list(measured) == list(runs)
    assert [(x["managed"], x["base"]) for x in lines if x["experiment"] == "spanning"] == list(
        we.SPANS)  # fmt: skip
    gaps = [x for x in lines if x["experiment"] == "sharpe_gap"]
    assert [(x["run"], x["against"]) for x in gaps] == list(we.GAPS)
    want = measured["rule-net"]["excess_sharpe"] - measured["variance-net"]["excess_sharpe"]
    assert gaps[0]["gap"] == pytest.approx(want, rel=0.01)


def test_whole_line_splits_the_first_quarter_from_the_shared_span():
    start = datetime(2015, 12, 30, tzinfo=UTC)
    whole, btc = _run([0.01, 0.02, -0.01, 0.0, 0.03, -0.01], start=start), _run(
        [0.05, 0.0, 0.01, 0.0, 0.0, 0.0], start=start)  # fmt: skip
    got = we.whole_line(whole, btc)
    first = got["first"]
    assert (first["start"], first["end"], first["days"]) == ("2015-12-30", "2016-01-01", 3)
    assert first["total"] == pytest.approx(1.01 * 1.02 * 0.99 - 1)
    assert first["btc_total"] == pytest.approx(1.05 * 1.0 * 1.01 - 1)
    assert first["mean_gross"] == pytest.approx(0.5)
    assert got["shared"]["periods"] == 3 and got["periods"] == 6


def test_start_line_finds_the_days_on_which_two_runs_differ():
    whole = _run([0.01, 0.02, 0.03, 0.04, 0.05, 0.06], start=datetime(2015, 12, 31, tzinfo=UTC))
    same = _run([0.5, 0.03, 0.04, 0.05, 0.06], start=datetime(2016, 1, 1, tzinfo=UTC))
    got = we.start_line(same, whole)
    assert got["days"] == 0 and got["first"] is None and got["last"] is None
    assert got["largest"] == pytest.approx(0.0)
    other = _run([0.5, 0.03, 0.041, 0.05, 0.062], start=datetime(2016, 1, 1, tzinfo=UTC))
    got = we.start_line(other, whole)
    assert (got["days"], got["first"], got["last"]) == (2, "2016-01-03", "2016-01-05")
    assert got["largest"] == pytest.approx(0.002)


def test_forecast_lines_score_both_windows_and_split_the_quarters():
    runs = _runs(900)
    lines = we.forecast_lines(runs)
    scores = [x for x in lines if x["experiment"] == "forecast"]
    assert [(x["at"], x["window"]) for x in scores] == [
        ("quarter", 30), ("quarter", 90), ("month, 30 days", 30), ("month, 30 days", 90),
        ("month, 90 days", 30), ("month, 90 days", 90)]  # fmt: skip
    # Both windows are scored on the same quarters.
    assert scores[0]["n"] == scores[1]["n"]
    quarters = next(x for x in lines if x["experiment"] == "quarters")
    assert {r["exposure"] for r in quarters["rows"]} == {0.4}
    assert {r["parent_exposure"] for r in quarters["rows"]} == {0.5}
    assert quarters["rule_changes"]["mean_change"] == pytest.approx(0.0)
    assert [x["experiment"] for x in lines[-3:]] == ["third"] * 3


def test_window_lines_give_each_run_its_ratio_and_drawdown():
    runs = _runs(4000)
    lines = we.window_lines(runs)
    assert [x["window"] for x in lines] == [c[0] for c in ce.CYCLES] + [h[0] for h in ce.HALVES]
    assert set(lines[0]) == {"experiment", "window", "bills", *we.WINDOWS}
    assert set(lines[0]["rule-net"]) == {"total", "excess_sharpe", "max_dd"}


def test_paper_trade_line_scales_the_error_of_each_gap():
    lines = [
        {"experiment": "run", "name": "rule-net", "excess_sharpe": 1.0, "periods": 3650},
        {"experiment": "sharpe_gap", "run": "rule-net", "against": "variance-net", "gap": -0.2,
         "se": 0.1},
        {"experiment": "sharpe_gap", "run": "rule-net", "against": "root-net", "gap": 0.0,
         "se": 0.1},
        {"experiment": "sharpe_gap", "run": "rule-at-variance", "against": "variance-net",
         "gap": 0.5, "se": 0.1},
        {"experiment": "half", "window": "2021-2026", "rule-net": {"excess_sharpe": 0.5}},
    ]  # fmt: skip
    got = we.paper_trade_line(lines)
    assert got["years"] == pytest.approx(cm.paper_trade_years(1.0))
    assert got["years_later"] == pytest.approx(4 * got["years"])
    assert set(got["years_gap"]) == {"variance-net", "root-net"}
    assert got["years_gap"]["variance-net"] == pytest.approx(10 * (2.4865 * 0.1 / 0.2) ** 2,
                                                             rel=1e-4)  # fmt: skip
    assert got["years_gap"]["root-net"] == math.inf


def test_curve_line_keeps_the_curves_and_both_exposures():
    runs = _runs(15)
    line = we.curve_line(runs)
    assert set(line) == {"experiment", "exposure", *we.CURVES}
    assert len(line["rule-net"]) == 3 and len(line["exposure"]["variance-net"]) == 3


def test_forecast_lines_read_the_exposure_after_the_rebalance():
    n = 400
    runs = _runs(n)
    starts = {s for _, s, _ in cm.quarters(runs["rule-net"].times)}
    held = tuple({"A": 1.0 if i in starts else 0.25} for i in range(n))
    runs["rule-net"] = replace(runs["rule-net"], held=held)
    quarters = next(x for x in we.forecast_lines(runs) if x["experiment"] == "quarters")
    assert {r["exposure"] for r in quarters["rows"]} == {0.25}
