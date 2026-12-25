"""Tests of the measures and helpers of the paper on ``crypto-vol-managed-variance`` (#2501)."""

# Reads data: units

from __future__ import annotations

import math
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import cryptovol_variance_experiments as ve  # noqa: E402
import cryptovol_variance_model as vm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402


def _run(returns, *, gross=0.5, start=datetime(2016, 1, 2, tzinfo=UTC)):
    n = len(returns)
    times = tuple((start + timedelta(days=i)).isoformat() for i in range(n))
    return Run(times=times, returns=tuple(returns), turnover=0.01, costs=0.0, trades=(),
               short=False, held=tuple({"A": gross} for _ in range(n)),
               bills=tuple([0.0001] * n))  # fmt: skip


def _runs(n=900):
    names = ("rule-net", "rule-gross", "parent-net", "book-net", "book-gross", "equal-net",
             "btc-hold", "parent-matched", "equal-matched")  # fmt: skip
    rng = np.random.default_rng(3)
    return {k: _run([float(x) for x in rng.normal(0.002, 0.03, n)], gross=0.4 + i / 20)
            for i, k in enumerate(names)}  # fmt: skip


def _row(quarter, prior, nxt, ret, exposure, parent):
    return {"quarter": quarter, "prior_vol": prior, "next_vol": nxt, "next_return": ret,
            "exposure": exposure, "parent_exposure": parent}  # fmt: skip


def test_slope_recovers_a_line_and_its_error():
    xs = [1.0, 2.0, 3.0, 4.0, 5.0]
    exact = vm.slope(xs, [2 + 3 * x for x in xs])
    assert exact["slope"] == pytest.approx(3) and exact["intercept"] == pytest.approx(2)
    assert exact["se"] == pytest.approx(0, abs=1e-12) and math.isnan(exact["t"])
    noisy = vm.slope(xs, [1.0, 3.0, 2.0, 5.0, 4.0])
    want = np.polyfit(xs, [1.0, 3.0, 2.0, 5.0, 4.0], 1)
    assert noisy["slope"] == pytest.approx(want[0]) and noisy["intercept"] == pytest.approx(want[1])
    # Residuals -0.4, 0.8, -1.0, 1.2, -0.6: a sum of squares of 3.6, over 3 degrees of freedom.
    assert noisy["se"] == pytest.approx(math.sqrt(3.6 / 3 / 10))
    assert noisy["t"] == pytest.approx(noisy["slope"] / noisy["se"])


@pytest.mark.parametrize(("xs", "ys"), [([1.0, 2.0], [1.0, 2.0]), ([1.0, 2.0, 3.0], [1.0, 2.0]),
                                        ([2.0, 2.0, 2.0], [1.0, 2.0, 3.0])])  # fmt: skip
def test_slope_refuses_short_unequal_or_constant_series(xs, ys):
    with pytest.raises(ValueError, match="slope needs"):
        vm.slope(xs, ys)


def test_rebalanced_reads_the_next_day_and_keeps_the_last():
    assert vm.rebalanced([0.6, 0.6, 1.0, 1.0]) == [0.6, 1.0, 1.0, 1.0]
    assert vm.rebalanced([0.3]) == [0.3]
    assert vm.rebalanced([]) == []


def test_merge_exposure_adds_the_parents_exposure_and_refuses_other_quarters():
    rule = [{"quarter": "2020Q1", "exposure": 0.4}, {"quarter": "2020Q2", "exposure": 0.2}]
    parent = [{"quarter": "2020Q1", "exposure": 0.6}, {"quarter": "2020Q2", "exposure": 0.5}]
    got = vm.merge_exposure(rule, parent)
    assert [(r["exposure"], r["parent_exposure"]) for r in got] == [(0.4, 0.6), (0.2, 0.5)]
    with pytest.raises(ValueError, match="other quarters"):
        vm.merge_exposure(rule, parent[:1])


def test_thirds_split_the_risk_of_each_scale_and_give_the_pay():
    rows = [_row(f"2020Q{k}", prior, nxt, ret, e, p) for k, (prior, nxt, ret, e, p) in
            enumerate([(0.9, 1.0, 0.5, 0.2, 0.4), (0.3, 0.5, 0.2, 1.0, 1.0),
                       (0.6, 0.6, 0.3, 0.4, 0.7)], start=1)]  # fmt: skip
    got = vm.thirds(rows)
    assert [t["prior_vol"] for t in got] == [0.3, 0.6, 0.9]
    assert [t["parent_exposure"] for t in got] == [1.0, 0.7, 0.4]
    assert [t["pay"] for t in got] == pytest.approx([0.4, 0.5, 0.5])
    rule = [0.5**2, 0.24**2, 0.2**2]
    parent = [0.5**2, 0.42**2, 0.4**2]
    assert [t["risk_share"] for t in got] == pytest.approx([v / sum(rule) for v in rule])
    assert [t["parent_risk_share"] for t in got] == pytest.approx([v / sum(parent) for v in parent])


def test_at_volatility_reads_between_points_and_refuses_outside():
    pts = [{"volatility": 0.4, "s": 1.0}, {"volatility": 0.2, "s": 2.0}]
    assert vm.at_volatility(pts, 0.25, "s") == pytest.approx(1.75)
    assert vm.at_volatility(pts, 0.4, "s") == pytest.approx(1.0)
    assert vm.at_volatility([{"volatility": 0.3, "s": 5.0}], 0.3, "s") == 5.0
    assert vm.at_volatility([{"volatility": 0.3, "s": 5.0}, {"volatility": 0.3, "s": 6.0}],
                            0.3, "s") == 5.0  # fmt: skip
    for bad in (0.1, 0.5):
        with pytest.raises(ValueError, match="outside the sweep"):
            vm.at_volatility(pts, bad, "s")
    with pytest.raises(ValueError, match="outside the sweep"):
        vm.at_volatility([], 0.3, "s")


def test_with_target_squares_the_target_for_the_variance_scale_only():
    registry = units.load()
    rule, parent = registry.strategies[ve.UNIT], registry.strategies[ve.PARENT]
    assert ve.with_target(rule, 0.3).parameters["target_var"] == pytest.approx(0.09)
    assert ve.with_target(parent, 0.3).parameters["target_vol"] == pytest.approx(0.3)
    # The registered units keep their own parameters.
    assert rule.parameters["target_var"] == pytest.approx(0.16)
    assert parent.parameters["target_vol"] == pytest.approx(0.4)


def test_run_lines_measure_each_run_and_test_each_gap(monkeypatch):
    monkeypatch.setattr(cm, "DD_REPS", 5)
    runs = _runs(400)
    lines = ve.run_lines(runs)
    measured = {x["name"]: x for x in lines if x["experiment"] == "run"}
    assert list(measured) == list(runs)
    assert [(x["managed"], x["base"]) for x in lines if x["experiment"] == "spanning"] == list(
        ve.SPANS)  # fmt: skip
    gaps = {x["against"]: x for x in lines if x["experiment"] == "sharpe_gap"}
    assert tuple(gaps) == ve.NULLS
    want = measured["rule-net"]["excess_sharpe"] - measured["parent-net"]["excess_sharpe"]
    assert gaps["parent-net"]["gap"] == pytest.approx(want, rel=0.01)


def test_mechanism_lines_read_the_exposure_after_the_rebalance():
    n = 400
    runs = _runs(n)
    # The rule holds 1.0 on the first day of each quarter and 0.25 after it.
    starts = {s for _, s, _ in cm.quarters(runs["rule-net"].times)}
    held = tuple({"A": 1.0 if i in starts else 0.25} for i in range(n))
    runs["rule-net"] = replace(runs["rule-net"], held=held)
    lines = ve.mechanism_lines(runs, 90)
    quarters, *thirds = lines
    assert {r["exposure"] for r in quarters["rows"]} == {0.25}
    assert [r["parent_exposure"] for r in quarters["rows"]] == pytest.approx(
        [0.5] * len(quarters["rows"])
    )
    assert [t["experiment"] for t in thirds] == ["third"] * 3
    assert set(quarters) >= {"slope_return", "slope_pay", "rank_prior_pay"}


def test_window_lines_give_sharpe_ratios_for_the_halves_only():
    runs = _runs(4000)
    lines = ve.window_lines(runs)
    assert [x["window"] for x in lines] == [c[0] for c in ce.CYCLES] + [h[0] for h in ce.HALVES]
    assert "excess_sharpe" not in lines[0]["rule-net"]
    assert set(lines[-1]) == {"experiment", "window", "bills", *ve.WINDOWS}
    assert "excess_sharpe" in lines[-1]["parent-matched"]


def test_paper_trade_line_scales_the_error_of_the_gap():
    lines = [
        {"experiment": "run", "name": "rule-net", "excess_sharpe": 1.0, "periods": 3650},
        {"experiment": "sharpe_gap", "against": "parent-matched", "gap": -0.2, "se": 0.1},
        {"experiment": "half", "window": "2021-2026", "rule-net": {"excess_sharpe": 0.5}},
    ]
    got = ve.paper_trade_line(lines)
    assert got["years"] == pytest.approx(cm.paper_trade_years(1.0))
    assert got["years_later"] == pytest.approx(4 * got["years"])
    assert got["years_gap"] == pytest.approx(10 * (2.4865 * 0.1 / 0.2) ** 2, rel=1e-4)
    lines[1]["gap"] = 0.0
    assert ve.paper_trade_line(lines)["years_gap"] == math.inf


def test_curve_line_keeps_the_curves_and_both_exposures():
    runs = _runs(15)
    line = ve.curve_line(runs)
    assert set(line) == {"experiment", "exposure", *ve.CURVES}
    assert len(line["rule-net"]) == 3 and len(line["exposure"]["parent-net"]) == 3
