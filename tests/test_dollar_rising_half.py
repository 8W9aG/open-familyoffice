"""Tests of the measures and helpers of the paper on ``crypto-dollar-rising-half`` (#2344)."""

# Reads data: backtests/crypto-dollar-rising-half.json, units

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import dollar_half_model as dm  # noqa: E402
import dollar_rising_half_study as ds  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL, Market, Run, Settings  # noqa: E402


def _times(n, start="2016-12-30"):
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [first + timedelta(days=i) for i in range(n)]


def test_plan_of_splits_each_target_into_its_book_and_size():
    plan = dm.plan_of({"b": {"X": 0.25, "Y": 0.25}, "a": {"X": 1.0}})
    assert [row["at"] for row in plan] == ["a", "b"]
    assert plan[0] == {"at": "a", "full": {"X": 1.0}, "size": 1.0}
    assert plan[1]["full"] == {"X": 0.5, "Y": 0.5} and plan[1]["size"] == pytest.approx(0.5)
    with pytest.raises(ValueError, match="holds nothing"):
        dm.plan_of({"a": {}})


def test_sized_and_gate_sizes_scale_each_book():
    plan = dm.plan_of({"a": {"X": 0.5}, "b": {"X": 0.5, "Y": 0.5}})
    assert dm.gate_sizes([True, False], 0.25) == [0.25, 1.0]
    assert dm.gate_sizes([True, False], 0.0, high=0.8) == [0.0, 0.8]
    got = dm.sized(plan, [0.5, 0.2])
    assert got == {"a": {"X": 0.5}, "b": {"X": pytest.approx(0.1), "Y": pytest.approx(0.1)}}


def test_fixed_sets_the_weights_at_their_times_and_holds_between():
    at = _times(2)
    policy = dm.fixed({at[0].isoformat(): {"X": 0.4}})
    assert policy(at[0], {"X": 0.9}) == {"X": 0.4}
    assert policy(at[1], {"X": 0.9}) == {"X": 0.9}


def test_segments_and_period_returns_split_the_run_at_each_decision():
    times = ["t0", "t1", "t2", "t3", "t4"]
    spans = dm.segments(times, ["t0", "t2"])
    assert spans == [(0, 2), (2, 4)]
    got = dm.period_returns([0.1, 0.1, -0.5, 0.0], spans)
    assert got == pytest.approx([0.21, -0.5])
    assert dm.compound([]) == 0.0


def test_split_gives_each_state_and_welch_t():
    got = dm.split([1.0, 3.0, 0.0, 2.0], [False, False, True, True])
    assert got["n_fell"] == 2 and got["n_rose"] == 2
    assert got["mean_fell"] == 2.0 and got["mean_rose"] == 1.0 and got["gap"] == 1.0
    assert got["median_fell"] == 2.0 and got["median_rose"] == 1.0
    assert got["welch_t"] == pytest.approx(1.0 / math.sqrt(2.0 / 2 + 2.0 / 2))
    assert dm.split([1.0, 0.0, 2.0], [False, True, True])["welch_t"] == 0.0
    assert dm.split([1.0, 1.0, 0.0, 0.0], [False, False, True, True])["welch_t"] == 0.0


def test_shuffles_keep_the_count_and_repeat_with_the_seed():
    rose = [True, True, False, False, False]
    orders = dm.shuffles(rose, 20, 3)
    assert len(orders) == 20 and all(sum(o) == 2 for o in orders)
    assert orders == dm.shuffles(rose, 20, 3)
    assert len({tuple(o) for o in orders}) > 1


def test_permutation_p_counts_the_orders_at_or_above_the_gap():
    values, rose = [3.0, 2.0, 0.0, 1.0], [False, False, True, True]
    # Of the three orders, only the observed one reaches the gap of 2.
    orders = [[False, False, True, True], [True, False, False, True], [False, True, True, False]]
    assert dm.permutation_p(values, rose, orders) == pytest.approx(2 / 4)
    assert dm.permutation_p(values, rose, orders[1:]) == pytest.approx(1 / 3)


def test_rank_share_places_the_value_among_the_draws():
    got = dm.rank_share(5.0, [float(i) for i in range(10)])
    assert got["share_at_or_above"] == pytest.approx(0.5)
    assert got["p05"] == 0.0 and got["p50"] == 5.0 and got["p95"] == 9.0
    assert dm.rank_share(99.0, [1.0])["share_at_or_above"] == 0.0


def test_rolled_shifts_the_states_and_keeps_their_runs():
    got = dm.rolled([True, False, False])
    assert got == [[False, True, False], [False, False, True]]


def test_jackknife_names_the_quarter_behind_each_end():
    values, rose = [10.0, 1.0, 0.0, 0.0], [False, False, True, True]
    got = dm.jackknife(values, rose, ["q1", "q2", "q3", "q4"])
    assert got["low"] == pytest.approx(1.0) and got["low_without"] == "q1"
    assert got["high"] == pytest.approx(10.0) and got["high_without"] == "q2"


def test_free_and_bare_take_away_each_cost():
    assert ds.free(VENUES["ibkr-us-stocks"]).fee(100.0, 10.0, False) == 0.0
    m = Market(times=_times(2), closes={"A": {}}, dividends={}, spreads={"A": {"2017-01": 0.01}},
               fees={"A": "coinbase-advanced-us"})  # fmt: skip
    got = ds.bare(m)
    assert got.spreads == {"A": {}} and got.fees == {}


RUN_NAMES = (*ds.NAMES, "rule-gross", "control-gross", "full-gross")


def _run(times, returns, size=0.5):
    n = len(returns)
    return Run(times=tuple(t.isoformat() for t in times[1:]), returns=tuple(returns),
               turnover=0.01, costs=0.02 * CAPITAL, trades=(), short=False,
               held=tuple({"BTC-USD": size, "ETH-USD": size} for _ in range(n)),
               bills=tuple([0.0001] * n))  # fmt: skip


def _runs(times):
    """Small runs on the same days, with every name that the line builders read."""
    rng = np.random.default_rng(7)
    n = len(times) - 1
    return {k: _run(times, [float(x) for x in rng.normal(0.002, 0.03, n)]) for k in RUN_NAMES}


def test_exposure_is_the_mean_summed_weight():
    times = _times(3)
    run = _run(times, [0.0, 0.0], size=0.3)
    assert ds.exposure(run) == pytest.approx(0.6)


def test_run_gap_and_summary_lines_measure_each_run():
    times = _times(400, "2019-12-01")
    runs = _runs(times)
    bills = list(runs["rule"].bills)
    lines = ds.run_lines(runs, bills)
    spans = {(x["name"], x["span"]) for x in lines}
    assert ("control", "all") in spans and ("rule", "2015-2019") in spans
    assert all("exposure" in x for x in lines if x["span"] == "all")
    early = next(x for x in lines if x["name"] == "rule" and x["span"] == "2015-2019")
    assert early["periods"] == 30  # the runs end each period from 2 to 31 December 2019
    head, *boot = ds.gap_lines(runs, bills)
    assert head["chain"] == list(ds.CHAIN)
    assert sum(s["log_gap"] for s in head["steps"]) == pytest.approx(head["total_log_gap"])
    assert [b["against"] for b in boot] == ["control", "full", "parent", "inverted",
                                           "equal-daily", "btc"]  # fmt: skip
    summary = ds.summary_lines(runs, bills)
    assert [x["name"] for x in summary if x["experiment"] == "costs"] == ["rule", "control",
                                                                          "full"]  # fmt: skip
    curves = next(x for x in summary if x["experiment"] == "curves")
    assert set(curves) == {"experiment", *ds.NAMES}
    trade = [x for x in summary if x["experiment"] == "paper_trade"]
    assert [x["span"] for x in trade] == ["rule", "rule over control"]
    for x in trade:
        if x["sharpe"] <= 0:
            assert x["years"] is None
        else:
            assert x["years"] == pytest.approx((1.6449 + 0.8416) ** 2 / x["sharpe"] ** 2,
                                               rel=1e-3)  # fmt: skip


def _lab(times):
    """A lab on a small market of the two coins, with one decision a quarter."""
    closes = {t: {d: 100.0 * k**i for i, d in enumerate(times)}
              for k, t in ((1.01, "BTC-USD"), (0.99, "ETH-USD"))}  # fmt: skip
    m = Market(times=times, closes=closes, dividends={}, spreads={t: {} for t in closes})
    unit = units.load().strategies[ds.UNIT]
    starts = [s for _, s, _ in mm.quarter_starts([t.isoformat() for t in times[:-1]])]
    sizes = [0.5, 1.0, 0.5, 1.0][: len(starts)]
    targets = {times[s].isoformat(): {"BTC-USD": z / 2, "ETH-USD": z / 2}
               for s, z in zip(starts, sizes, strict=True)}  # fmt: skip
    plan = dm.plan_of(targets)
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    bare = ds.Lab(unit, settings, m, _run(times, [0.0] * (len(times) - 1)), plan)
    rule = bare.sized([row["size"] for row in plan])
    return ds.Lab(unit, settings, m, rule, plan)


def test_quarter_and_placebo_lines_on_a_small_lab(monkeypatch):
    times = _times(300, "2019-09-01")  # four quarters, from 2019Q3 to 2020Q2
    lab = _lab(times)
    assert lab.rose == [True, False, True, False]
    runs = {k: lab.rule for k in RUN_NAMES}
    runs["full"] = lab.sized([1.0] * 4)
    lines = ds.quarter_lines(lab, runs)
    splits = [x for x in lines if x["experiment"] == "split"]
    assert [x["span"] for x in splits] == ["all", "2015-2019", "2020-2026"]
    assert "jackknife" in splits[0] and "shift_p" in splits[0]
    quarters = [x for x in lines if x["experiment"] == "quarter"]
    assert [q["quarter"] for q in quarters] == ["2019Q3", "2019Q4", "2020Q1", "2020Q2"]
    assert [q["rose"] for q in quarters] == [True, False, True, False]
    assert sum(q["days"] for q in quarters) == len(times) - 1
    monkeypatch.setattr(ds, "DRAWS", 3)
    bills = list(lab.rule.bills)
    placebo = ds.placebo_line(lab, runs, bills)
    assert placebo["draws"] == 3 and len(placebo["values"]) == 3
    assert len(placebo["shifted_values"]) == 3


def test_record_line_keeps_the_verdict_and_counts_the_bad_ticks():
    recorded = json.loads(ds.RECORD.read_text())
    line = ds.record_line(recorded)
    assert line["verdict"] == recorded["verdict"] and line["family"] == recorded["family"]
    assert line["bad_ticks"] == sum(c["name"] == "bad tick" for c in recorded["checks"])
    assert all(c["name"] != "bad tick" for c in line["checks"])
