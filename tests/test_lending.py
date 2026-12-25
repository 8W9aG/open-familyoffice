"""Tests of the measures and helpers of the paper on ``vwehx-lending-standards`` (#1855)."""

# Reads data: backtests/hyg-lending-standards.json, backtests/vwehx-lending-standards.json
# Reads data: papers/vwehx-lending-standards

from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_figures as lf  # noqa: E402
import lending_model as lm  # noqa: E402

from open_familyoffice.evaluation.harness import CAPITAL, Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _days(n, start="1990-10-02"):
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [(first + timedelta(days=i)).isoformat() for i in range(n)]


def test_risk_and_spanning_take_the_periods_a_year():
    rng = np.random.default_rng(3)
    returns = [float(x) for x in rng.normal(0.001, 0.01, 300)]
    base = [float(x) for x in rng.normal(0.0005, 0.01, 300)]
    a = cm.risk(returns, [0.0] * 300, dd_se=False)
    b = cm.risk(returns, [0.0] * 300, dd_se=False, ann=252.0)
    assert b["excess_sharpe"] == pytest.approx(a["excess_sharpe"] * math.sqrt(252 / 365))
    assert b["a_year"] == pytest.approx((1 + a["total"]) ** (252 / 300) - 1)
    sa, sb = cm.spanning(returns, base, lags=2), cm.spanning(returns, base, lags=2, ann=252.0)
    assert sb["alpha"] == pytest.approx(sa["alpha"] * 252 / 365)
    assert sb["alpha_t"] == pytest.approx(sa["alpha_t"])
    ca, cb = cm.cost_share(returns, base), cm.cost_share(returns, base, ann=252.0)
    assert cb["cost_a_year"] == pytest.approx(ca["cost_a_year"] * 252 / 365)


def test_segments_start_after_each_decision_and_drop_one_at_the_end():
    times = _days(6, "2020-01-01")
    got = lm.segments(times, ["2019-12-31", "2020-01-03", "2020-01-06"])
    assert got == [(0, 3), (3, 6)]


def test_timed_holds_the_fund_only_in_held_segments():
    asset, bills = [0.1, 0.2, 0.3, 0.4], [0.01] * 4
    assert lm.timed(asset, bills, [(1, 2), (2, 4)], [True, False]) == [0.01, 0.2, 0.01, 0.01]
    assert lm.timed(asset, bills, [(1, 2), (2, 4)], [False, True]) == [0.01, 0.01, 0.3, 0.4]


def _quarters(n_segments=12, days=20, seed=1):
    rng = np.random.default_rng(seed)
    n = n_segments * days
    asset = [float(x) for x in rng.normal(0.0004, 0.004, n)]
    bills = [0.0001] * n
    segs = [(k * days, (k + 1) * days) for k in range(n_segments)]
    states = [k % 3 != 0 for k in range(n_segments)]
    return asset, bills, segs, states


def test_shift_null_rotates_every_shift_but_none():
    asset, bills, segs, states = _quarters()
    got = lm.shift_null(asset, bills, segs, states, 252.0)
    assert len(got) == len(states) - 1
    k = 4
    rotated = [*states[k:], *states[:k]]
    want = lm.excess_sharpe(lm.timed(asset, bills, segs, rotated), bills, 252.0)
    assert got[k - 1] == pytest.approx(want)


def test_permutation_null_keeps_the_share_and_repeats_with_the_seed():
    asset, bills, segs, states = _quarters()
    a = lm.permutation_null(asset, bills, segs, states, 252.0, reps=5, seed=2)
    assert a == lm.permutation_null(asset, bills, segs, states, 252.0, reps=5, seed=2)
    assert len(a) == 5 and len(set(a)) > 1


def test_null_summary_counts_the_null_at_or_above_the_value():
    got = lm.null_summary(3.0, [float(x) for x in range(1, 21)])
    assert got["size"] == 20 and got["p_value"] == pytest.approx(18 / 20)
    assert got["mean"] == pytest.approx(10.5) and got["p50"] == pytest.approx(10.5)
    assert got["p05"] < got["p50"] < got["p95"]


def test_segment_rows_and_split_by_state():
    times = _days(6)
    asset, bills = [0.01, 0.02, -0.01, 0.0, 0.03, -0.02], [0.001] * 6
    rows = lm.segment_rows(times, asset, bills, [(0, 2), (2, 4), (4, 6)], [True, False, True])
    assert rows[0]["start"] == times[0][:10] and rows[1]["held"] is False
    assert rows[0]["excess"] == pytest.approx(1.01 * 1.02 - 1.001**2)
    more = [*rows, {**rows[1], "excess": 0.05}]
    got = lm.split_by_state(more)
    assert got["in"]["quarters"] == 2 and got["out"]["quarters"] == 2
    assert got["out"]["hit_rate"] == pytest.approx(0.5)
    a, b = got["in"], got["out"]
    se = math.sqrt(a["sd"] ** 2 / 2 + b["sd"] ** 2 / 2)
    assert got["welch_t"] == pytest.approx((a["mean"] - b["mean"]) / se)


def test_inside_and_outside_split_the_days():
    times = _days(5, "2008-12-30")
    values = [1, 2, 3, 4, 5]
    assert lm.inside(times, values, "2008-12-31", "2009-01-02") == [2, 3, 4]
    assert lm.outside(times, values, "2008-12-31", "2009-01-02") == [1, 5]


def test_years_per_counts_periods_over_calendar_years():
    times = _days(366, "2001-01-01")
    assert le.years_per(times) == pytest.approx(366 / (365 / 365.25))


def test_late_returns_the_call_before():
    calls = iter([{"A": 1.0}, {}, {"A": 1.0}])
    policy = le.late(lambda _now, _d: next(calls))
    now = datetime(2020, 1, 1, tzinfo=UTC)
    assert [policy(now, {}) for _ in range(3)] == [{}, {"A": 1.0}, {}]


def _runs(n=4000, start="1990-10-02"):
    """Small runs on the same days, with every name that the line builders read."""
    times = tuple(_days(n, start))
    rng = np.random.default_rng(5)
    out = {}
    for name in ("rule-net", "rule-gross", "hold", "late-net", "matched"):
        returns = tuple(float(x) for x in rng.normal(0.0003, 0.004, n))
        held = tuple({"VWEHX": 1.0} if (i // 90) % 2 == 0 else {} for i in range(n))
        out[name] = Run(times=times, returns=returns, turnover=0.01, costs=0.01 * CAPITAL,
                        trades=((),) * 3, short=False, held=held,
                        bills=tuple([0.0001] * n))  # fmt: skip
    return out


def test_run_lines_measure_each_run_and_regress_on_the_fund():
    runs = _runs(500)
    lines = le.run_lines(runs, list(runs["rule-net"].bills), 252.0)
    assert [x["name"] for x in lines if x["experiment"] == "run"] == list(runs)
    span = lines[-1]
    assert (span["experiment"], span["managed"], span["base"]) == ("spanning", "rule-net", "hold")


def test_record_line_keeps_the_split_and_the_first_trial():
    record = json.loads(le.RECORD.read_text())
    first = json.loads((ROOT / "backtests" / f"{le.FIRST}.json").read_text())
    got = le.record_line(record, first)
    assert got["verdict"] == record["verdict"] and got["trials"] == 2
    assert got["bad_ticks"] == sum(c["name"] == "bad tick" for c in record["checks"])
    assert all(c["name"] != "bad tick" for c in got["checks"])
    assert got["first"]["unit"] == le.FIRST and got["split"] == record["out of sample"]["split"]


def test_cost_line_counts_trades_and_shares():
    runs = _runs(300)
    got = le.cost_line(runs, 252.0)
    assert got["trades"] == 3
    want = cm.cost_share(runs["rule-gross"].returns, runs["rule-net"].returns, ann=252.0)
    assert got["sharpe_share"] == want["sharpe_share"]


def test_timing_lines_rebuild_the_gross_run_or_stop(monkeypatch):
    runs = _runs(900)
    decided = ["1990-10-01", *(t[:10] for t in runs["rule-net"].times[89::90])]
    segs = lm.segments(list(runs["rule-net"].times), decided)
    states = [bool(runs["rule-net"].held[s]) for s, _ in segs]
    bills = list(runs["rule-net"].bills)
    gross = tuple(lm.timed(list(runs["hold"].returns), bills, segs, states))
    runs["rule-gross"] = replace(runs["rule-gross"], returns=gross)
    monkeypatch.setattr(le, "REPS", 20)
    lines = le.timing_lines(runs, decided, 252.0)
    assert [x["experiment"] for x in lines] == ["quarters", "null", "null"]
    assert lines[1]["size"] == len(segs) - 1 and lines[2]["size"] == 20
    runs["rule-gross"] = replace(runs["rule-gross"], returns=tuple(r + 0.01 for r in gross))
    with pytest.raises(SystemExit, match="rebuild"):
        le.timing_lines(runs, decided, 252.0)


def test_window_lines_give_cycles_then_spans_then_the_crisis_left_out():
    runs = _runs(13_200)
    lines = le.window_lines(runs, 252.0)
    windows = [x["window"] for x in lines]
    assert windows == [c[0] for c in le.CYCLES] + [s[0] for s in le.SPANS] + ["without the crisis"]
    assert set(lines[0]) == {"experiment", "window", *le.NAMES}
    assert lines[-1]["left_out"] == list(le.CRISIS)
    inside = sum(1 for t in runs["rule-net"].times if le.CRISIS[0] <= t[:10] <= le.CRISIS[1])
    assert lines[-1]["rule-net"]["days"] == 13_200 - inside


def test_curve_line_gives_states_and_paths():
    runs = _runs(200)
    decided = ["1990-10-01", "1990-12-31", "1991-03-31"]
    got = le.curve_line(runs, decided)
    assert [s[1] for s in got["states"]] == [True, False, True]
    assert set(got) == {"experiment", "states", "rule-net", "hold", "matched"}


def test_out_spans_keep_the_bill_states_to_the_next_state():
    states = [["1990-10-02", True], ["1991-01-03", False], ["1991-04-02", True],
              ["1991-07-02", False]]  # fmt: skip
    curves = {"states": states, "rule-net": [["2026-12-02", 1.0, 0.0]]}
    assert lf._out_spans(curves) == [("1991-01-03", "1991-04-02"), ("1991-07-02", "2026-12-02")]


def test_figures_draw_from_the_results():
    path = ROOT / "papers" / le.UNIT / "results.jsonl"
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    for draw in (lf.wealth, lf.cycles, lf.timing):
        assert draw(lines).startswith("<svg")


def test_blocks_compound_whole_blocks_only():
    assert lm.blocks([0.1, 0.1, 0.2, 0.0, 0.5], 2) == pytest.approx([0.21, 0.2])


def test_autocorrelation_signs():
    assert lm.autocorrelation([1.0, 2.0, 3.0, 4.0, 5.0]) > 0
    assert lm.autocorrelation([1.0, -1.0, 1.0, -1.0, 1.0, -1.0]) < 0
    assert lm.autocorrelation([1.0, 3.0, 1.0, 3.0]) == pytest.approx(-0.75)


def test_run_lines_give_serial_measures():
    runs = _runs(500)
    rule = le.run_lines(runs, list(runs["rule-net"].bills), 252.0)[0]
    assert -1 < rule["rho1"] < 1 and -1 < rule["rho1_monthly"] < 1
    assert math.isfinite(rule["monthly_sharpe"])
