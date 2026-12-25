"""Tests of the measures and helpers of the paper on ``crypto-vol-managed-trend`` (#2228)."""

# Reads data: backtests/crypto-vol-managed-trend-12m.json, backtests/crypto-vol-managed-trend.json

from __future__ import annotations

import math
import random
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import cryptovol_trend_experiments as te  # noqa: E402
import cryptovol_trend_model as tm  # noqa: E402

from open_familyoffice.evaluation.harness import Market, Run  # noqa: E402
from open_familyoffice.evaluation.stats.independence import sharpe_variance  # noqa: E402
from open_familyoffice.evaluation.stats.metrics import dsr  # noqa: E402


def _times(n, start=datetime(2016, 1, 2, tzinfo=UTC)):
    return [start + timedelta(days=i) for i in range(n)]


def _run(returns, *, gross=0.5, start=datetime(2016, 1, 2, tzinfo=UTC)):
    n = len(returns)
    return Run(times=tuple(t.isoformat() for t in _times(n, start)), returns=tuple(returns),
               turnover=0.01, costs=0.0, trades=(), short=False,
               held=tuple({"A": gross} for _ in range(n)), bills=tuple([0.0001] * n))  # fmt: skip


def _noise(seed, n, mean=0.002):
    return [float(x) for x in np.random.default_rng(seed).normal(mean, 0.03, n)]


def test_coin_rows_read_the_window_at_the_start_and_the_return_to_the_next_start():
    times = [t.isoformat() for t in _times(100, datetime(2020, 3, 1, tzinfo=UTC))]
    a = [100.0 * 1.01**i * (1.02 if i % 2 else 1.0) for i in range(100)]
    b = [None] * 29 + [50.0 + i for i in range(71)]
    rows = tm.coin_rows(times, {"A": a, "B": b}, window=30)
    # The second quarter starts at index 31. A has 30 returns then, and B doesn't.
    assert [(r["quarter"], r["coin"]) for r in rows] == [("2020Q2", "A")]
    steps = [y / x - 1 for x, y in zip(a[1:31], a[2:32], strict=True)]
    assert rows[0]["prior_return"] == pytest.approx(a[31] / a[1] - 1)
    assert rows[0]["prior_vol"] == pytest.approx(statistics.stdev(steps) * math.sqrt(365))
    assert rows[0]["next_return"] == pytest.approx(a[99] / a[31] - 1)


def test_coin_rows_stop_at_the_next_quarter_and_skip_a_quarter_of_one_day():
    times = [t.isoformat() for t in _times(123, datetime(2020, 3, 1, tzinfo=UTC))]
    closes = [100.0 + i + (i % 3) for i in range(123)]
    rows = tm.coin_rows(times, {"A": closes}, window=10)
    assert times[122][:10] == "2020-07-01"
    assert [r["quarter"] for r in rows] == ["2020Q2"]  # the third quarter has its first day only
    assert rows[0]["next_return"] == pytest.approx(closes[122] / closes[31] - 1)


def test_by_sign_splits_at_zero_and_ranks_the_past_against_the_next():
    rows = [{"prior_return": p, "next_return": n, "prior_vol": v}
            for p, n, v in [(0.2, 0.5, 0.4), (0.1, -0.2, 0.6), (0.0, 0.1, 0.8),
                            (-0.3, -0.4, 1.0)]]  # fmt: skip
    got = tm.by_sign(rows)
    assert got["open"]["n"] == 2 and got["closed"]["n"] == 2  # a return of 0 is closed
    assert got["open"]["mean"] == pytest.approx(0.15)
    assert got["open"]["median"] == pytest.approx(0.15)
    assert got["open"]["mean_log"] == pytest.approx((math.log(1.5) + math.log(0.8)) / 2)
    assert got["open"]["rose"] == 0.5
    assert got["open"]["largest"] == 0.5
    assert got["open"]["trimmed_mean"] == pytest.approx(-0.2)
    assert got["open"]["trimmed_mean_log"] == pytest.approx(math.log(0.8))
    assert got["closed"]["prior_vol"] == pytest.approx(0.9)
    assert got["rank_prior_vol"] == pytest.approx(-1.0)
    assert got["rank_next_return"] == pytest.approx(0.8)


def _garch(up, down, n=6000):
    """Closes whose variance responds by ``up`` to a gain and by ``down`` to a loss."""
    rng = np.random.default_rng(5)
    base = 1e-4
    var, closes = 1e-3, [100.0]
    for z in rng.normal(size=n):
        r = math.sqrt(var) * z
        closes.append(closes[-1] * (1 + r))
        var = base + 0.8 * var + (up if r > 0 else down) * r * r
    return closes


def test_asymmetry_finds_the_side_that_raises_volatility():
    leverage = tm.asymmetry(_garch(0.0, 0.3), 90, 30)
    inverse = tm.asymmetry(_garch(0.3, 0.0), 90, 30)
    assert leverage["gap_t"] < -2 < 2 < inverse["gap_t"]
    for got in (leverage, inverse):
        assert got["gap"] == pytest.approx(got["up"] - got["down"])
        assert got["gap_t"] == pytest.approx(got["gap"] / got["gap_se"])
        assert got["days"] == 6000 - 90 - 30


def test_quarter_gaps_add_up_to_the_log_of_the_wealth_ratio():
    rule, parent = _noise(1, 200), _noise(2, 200)
    times = [t.isoformat() for t in _times(200)]
    rows = tm.quarter_gaps(times, rule, parent)
    assert [r["quarter"] for r in rows] == ["2016Q1", "2016Q2", "2016Q3"]
    want = math.log(math.prod(1 + r for r in rule) / math.prod(1 + r for r in parent))
    assert math.fsum(r["log_gap"] for r in rows) == pytest.approx(want)
    assert rows[0]["rule"] == pytest.approx(math.prod(1 + r for r in rule[:90]) - 1)


def test_gap_split_counts_no_rounding_as_a_gain_or_a_loss():
    pairs = [(0.5, "none"), (-0.2, "some"), (1e-15, "all"), (-1e-15, "all"), (-0.4, "none")]
    rows = [{"log_gap": g, "state": s} for g, s in pairs]
    got = tm.gap_split(rows)
    assert (got["avoided_n"], got["missed_n"]) == (1, 2)
    assert got["avoided"] == pytest.approx(0.5) and got["missed"] == pytest.approx(-0.6)
    assert got["total"] == pytest.approx(-0.1)
    assert got["states"]["none"] == {"n": 2, "log_gap": pytest.approx(0.1)}
    assert got["states"]["all"]["n"] == 2 and got["states"]["some"]["n"] == 1


def test_shuffled_keeps_the_first_states_and_the_count_of_each():
    states = [("A",), (), ("A", "B"), ("B",), (), ("A", "B"), ("A",)]
    got = [tm.shuffled(states, 2, random.Random(s)) for s in range(20)]
    assert all(g[:2] == states[:2] and sorted(g) == sorted(states) for g in got)
    assert any(g != states for g in got)


def test_family_dsr_is_over_the_bills_with_two_trials():
    mine, parent, bills = _noise(3, 500), _noise(4, 500), [0.0001] * 500
    rows = [[r - 0.0001 for r in mine], [r - 0.0001 for r in parent]]
    want = dsr(rows[0], 2, sharpe_variance(rows))
    assert tm.family_dsr(mine, parent, bills) == pytest.approx(want)


def test_placebo_counts_the_rule_as_one_draw():
    draws = [{"excess_sharpe": s, "max_dd": d, "dsr": p}
             for s, d, p in [(0.5, 0.8, 0.90), (1.0, 0.6, 0.95), (1.5, 0.5, 0.99)]]  # fmt: skip
    got = tm.placebo({"excess_sharpe": 1.0, "max_dd": 0.55}, draws,
                     {"excess_sharpe": 1.2, "max_dd": 0.7}, 0.95)  # fmt: skip
    assert got["draws"] == 3
    assert got["p_sharpe"] == pytest.approx(3 / 4)
    assert got["p_drawdown"] == pytest.approx(2 / 4)
    assert got["above_parent"] == pytest.approx(1 / 3)
    assert got["pass_dsr"] == pytest.approx(2 / 3)
    assert got["sharpe_points"][1] == 1.0 and got["drawdown_points"][1] == 0.6


def test_gated_gives_the_weights_of_the_quarters_state():
    weights = {"2016Q1": {(): {}, ("A",): {"A": 0.4}}, "2016Q2": {(): {}, ("A",): {"A": 0.7}}}
    policy = tm.gated(weights, {"2016Q1": (), "2016Q2": ("A",)})
    assert policy(datetime(2016, 1, 1, tzinfo=UTC), {"A": 0.9}) == {}
    got = policy(datetime(2016, 4, 1, tzinfo=UTC), {})
    assert got == {"A": 0.7}
    got["A"] = 0.0  # the caller may change its targets
    assert weights["2016Q2"][("A",)] == {"A": 0.7}


def test_staggered_acts_at_the_start_and_then_in_its_own_months():
    policy = tm.staggered(lambda now, _d: {"A": now.month / 100}, 1)
    got = [policy(datetime(2016, m, 1, tzinfo=UTC), {"A": 0.9})["A"] for m in range(1, 7)]
    assert got == [0.01, 0.02, 0.9, 0.9, 0.05, 0.9]


def test_check_record_stops_on_other_days_or_other_returns():
    run = _run([0.01, -0.02])
    series = [[t, r, 0.0] for t, r in zip(run.times, run.returns, strict=True)]
    assert te.check_record(run, {"series": series}, "u") == 0.0
    with pytest.raises(SystemExit, match="u runs on other days"):
        te.check_record(run, {"series": series[:1]}, "u")
    with pytest.raises(SystemExit, match="u differs from its recorded backtest by 1.00e-02"):
        te.check_record(run, {"series": [series[0], [run.times[1], -0.01, 0.0]]}, "u")


def test_check_record_skips_the_entry_day_of_a_run_that_starts_later():
    run = _run([0.01, -0.02])
    earlier = [["2015-12-31T00:00:00+00:00", 0.5, 0.0]]
    # The first day of the run buys from cash, so its return differs and is not compared.
    series = [*earlier, [run.times[0], 0.9, 0.0], [run.times[1], -0.02, 0.0]]
    assert te.check_record(run, {"series": series}, "u") == 0.0
    with pytest.raises(SystemExit, match="u differs from its recorded backtest by 1.00e-02"):
        te.check_record(run, {"series": [*series[:2], [run.times[1], -0.01, 0.0]]}, "u")
    with pytest.raises(SystemExit, match="u runs on other days"):
        te.check_record(run, {"series": [*earlier, *series[:0:-1]]}, "u")


def test_each_unit_has_a_record_in_the_family():
    for unit in te.UNITS:
        assert te.recorded(unit)["family"] == te.PARENT


def test_first_full_is_the_first_quarter_with_every_window():
    starts = ["2016-01-01", "2016-04-01", "2016-07-01"]
    days = {"A": ["2015-12-30", "2015-12-31", "2016-01-01"], "B": ["2016-03-31", "2016-04-01"]}
    assert tm.first_full(starts, days, 1) == 1  # B has no close before 2016-04-01
    assert tm.first_full(starts, days, 2) == len(starts)  # B never has three closes
    assert tm.first_full(starts, {"A": days["A"]}, 2) == 0


def test_recorded_reads_the_units_backtest():
    got = te.recorded(te.UNIT)
    assert got["strategy"] == te.UNIT and got["family"] == te.PARENT


def _runs(n=900):
    names = ("rule-net", "rule-gross", "parent-net", "parent-matched", "equal-net",
             "equal-matched", "btc-hold")  # fmt: skip
    return {k: _run(_noise(10 + i, n), gross=0.4 + i / 20) for i, k in enumerate(names)}


def test_run_lines_measure_each_run_and_test_each_gap(monkeypatch):
    monkeypatch.setattr(cm, "DD_REPS", 5)
    runs = _runs(400)
    lines = te.run_lines(runs)
    measured = {x["name"]: x for x in lines if x["experiment"] == "run"}
    assert list(measured) == list(runs)
    assert measured["parent-net"]["mean_gross"] == pytest.approx(0.5)
    assert [(x["managed"], x["base"]) for x in lines if x["experiment"] == "spanning"] == list(
        te.SPANS)  # fmt: skip
    gaps = {x["against"]: x for x in lines if x["experiment"] == "sharpe_gap"}
    assert tuple(gaps) == te.NULLS
    want = measured["rule-net"]["excess_sharpe"] - measured["btc-hold"]["excess_sharpe"]
    assert gaps["btc-hold"]["gap"] == pytest.approx(want, rel=0.01)
    assert 0 <= gaps["btc-hold"]["p_value"] <= 1


def test_record_line_counts_the_bad_ticks_and_keeps_the_factors():
    record = {"verdict": "paper trade", "run": "2026-12-08T17:52", "fingerprint": "f",
              "metrics": {"dsr": 0.99}, "factors": {"Carhart": {}},
              "checks": [{"name": "bad tick", "passed": False, "reason": "x"},
                         {"name": "StepM", "passed": True, "reason": "y", "extra": 1}]}  # fmt: skip
    got = te.record_line(record)
    assert got["bad_ticks"] == 1 and got["run"] == "2026-12-08"
    assert got["checks"] == [{"name": "StepM", "passed": True, "reason": "y"}]
    assert got["factors"] == {"Carhart": {}} and got["split"] == te.SPLIT


def test_mechanism_lines_start_at_the_markets_first_quarter():
    days = _times(700, datetime(2015, 7, 1, tzinfo=UTC))
    closes = {}
    for k, (coin, first) in enumerate((("A", 0), ("B", 300))):
        wealth = np.cumprod([1 + r for r in _noise(20 + k, 700 - first)])
        closes[coin] = dict(zip(days[first:], (float(x) for x in wealth), strict=True))
    m = Market(times=days[184:], closes=closes, dividends={}, spreads={}, volumes={}, cash={})
    coins, *rest = te.mechanism_lines(m, ["A", "B"], 90)
    quarters = [r["quarter"] for r in coins["rows"] if r["coin"] == "A"]
    assert quarters[0] == "2016Q1"  # the window is full in 2015Q4, before the market starts
    assert min(r["quarter"] for r in coins["rows"] if r["coin"] == "B") == "2016Q4"
    assert coins["open"]["n"] + coins["closed"]["n"] == len(coins["rows"])
    assert [x["coin"] for x in rest] == ["A", "B"]
    assert rest[0]["days"] == 699 - 90 - te.AHEAD


def test_gap_lines_name_each_state_and_leave_out_the_worst_quarter():
    runs = _runs()
    labels = [q for q, _, _ in cm.quarters(runs["rule-net"].times)]
    held = dict.fromkeys(labels, ("A", "B"))
    states = {q: (("A", "B"), ("A",), ())[i % 3] for i, q in enumerate(labels)}
    gaps, without = te.gap_lines(runs, states, held)
    assert [r["state"] for r in gaps["rows"][:3]] == ["all", "some", "none"]
    assert gaps["rows"][1]["open"] == ["A"]
    before, after = gaps["sides"]["before"], gaps["sides"]["after"]
    assert before["total"] + after["total"] == pytest.approx(gaps["total"])
    assert sum(s["n"] for s in before["states"].values()) == 8  # 2016 and 2017
    worst = min(gaps["rows"], key=lambda r: r["log_gap"])["quarter"]
    assert without["quarter"] == worst
    a, b = next((a, b) for q, a, b in cm.quarters(runs["rule-net"].times) if q == worst)
    kept = [r for i, r in enumerate(runs["rule-net"].returns) if not a <= i < b]
    want = cm.risk(kept, [0.0001] * len(kept), dd_se=False)["excess_sharpe"]
    assert without["rule-net"]["excess_sharpe"] == pytest.approx(want)


def test_window_lines_give_sharpe_ratios_for_the_split_only():
    runs = _runs(4000)
    lines = te.window_lines(runs)
    assert [x["window"] for x in lines] == [c[0] for c in ce.CYCLES] + ["before", "after"]
    assert "excess_sharpe" not in lines[0]["rule-net"]
    before, after = lines[-2:]
    assert before["rule-net"]["days"] == 730 and after["rule-net"]["days"] == 3270
    inside = runs["rule-net"].returns[730:]
    want = cm.risk(inside, [0.0001] * 3270, dd_se=False)["excess_sharpe"]
    assert after["rule-net"]["excess_sharpe"] == pytest.approx(want)


def test_early_line_stops_at_the_last_day_of_the_parents_paper(monkeypatch):
    runs = _runs(400)
    monkeypatch.setattr(te, "EARLY", runs["rule-net"].times[299][:10])
    got = te.early_line(runs)
    want = cm.risk(runs["parent-net"].returns[:300], [0.0001] * 300, dd_se=False)
    assert got["parent-net"] == {k: want[k] for k in ("excess_sharpe", "a_year", "max_dd")}
    assert set(got) == {"experiment", "end", "rule-net", "parent-net", "parent-matched"}


def test_paper_trade_line_scales_the_error_of_the_gap():
    lines = [{"experiment": "run", "name": "rule-net", "excess_sharpe": 1.0, "periods": 3650},
             {"experiment": "sharpe_gap", "against": "parent-net", "gap": -0.2, "se": 0.1},
             {"experiment": "split", "window": "after",
              "rule-net": {"excess_sharpe": 0.5}}]  # fmt: skip
    got = te.paper_trade_line(lines)
    assert got["years"] == pytest.approx(cm.paper_trade_years(1.0))
    assert got["years_after"] == pytest.approx(4 * got["years"])
    # Ten years give an error of 0.1. A test needs the gap to be 2.4865 errors.
    assert got["years_gap"] == pytest.approx(10 * (2.4865 * 0.1 / 0.2) ** 2, rel=1e-4)


def test_small_and_curve_line_keep_what_the_figures_read():
    runs = _runs(15)
    got = te.small(runs["rule-net"])
    assert set(got) == {"excess_sharpe", "a_year", "max_dd", "mean_gross"}
    assert got["mean_gross"] == pytest.approx(0.4)
    line = te.curve_line(runs)
    assert set(line) == {"experiment", *te.CURVES} and len(line["rule-net"]) == 3
