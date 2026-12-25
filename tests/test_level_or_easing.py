"""Tests of the measures and figures of the paper on ``vwehx-lending-standards-level-or-easing``.

The paper is #2711.
"""

# Reads data: backtests, papers/vwehx-lending-standards-level-or-easing

from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402
import level_or_easing_experiments as lx  # noqa: E402
import level_or_easing_figures as lfx  # noqa: E402
from test_lending import _runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _with_siblings(n: int) -> dict:
    """The lending test's runs, with a change rule and a level rule added."""
    runs = _runs(n)
    runs["change-net"] = replace(runs["hold"], returns=tuple(r / 2 for r in runs["hold"].returns))
    runs["level-net"] = runs["matched"]
    return runs


def test_quarter_class_names_which_earlier_rule_holds_the_fund():
    assert lx.quarter_class(True, True) == "both"
    assert lx.quarter_class(True, False) == "change"
    assert lx.quarter_class(False, True) == "level"
    assert lx.quarter_class(False, False) == "neither"


def test_classed_rows_mark_a_state_that_does_not_fit_its_class():
    rows = [{"start": "2000-01-03", "held": True, "excess": 0.01},
            {"start": "2000-04-03", "held": True, "excess": 0.02},
            {"start": "2000-07-03", "held": False, "excess": -0.03},
            {"start": "2000-10-02", "held": True, "excess": 0.0}]  # fmt: skip
    got = lx.classed_rows(rows, [True, False, False, False], [True, True, False, False])
    assert [r["class"] for r in got] == ["both", "level", "neither", "neither"]
    assert [r["fits"] for r in got] == [True, True, True, False]
    assert got[0]["excess"] == 0.01


def test_class_summary_gives_the_mean_its_t_and_the_compound_excess():
    got = lx.class_summary([0.02, 0.0, 0.04])
    assert got["quarters"] == 3 and got["mean"] == pytest.approx(0.02)
    assert got["sd"] == pytest.approx(0.02)
    assert got["t"] == pytest.approx(0.02 / (0.02 / math.sqrt(3)))
    assert got["hit_rate"] == pytest.approx(2 / 3)
    assert got["compound"] == pytest.approx(1.02 * 1.0 * 1.04 - 1)


def test_class_summary_of_too_few_or_flat_quarters_has_no_spread_or_t():
    one = lx.class_summary([0.01])
    assert one["mean"] == 0.01 and math.isnan(one["sd"]) and math.isnan(one["t"])
    none = lx.class_summary([])
    assert none["quarters"] == 0 and math.isnan(none["mean"]) and math.isnan(none["hit_rate"])
    assert none["compound"] == 0
    flat = lx.class_summary([0.01, 0.01])
    assert flat["sd"] == 0 and math.isnan(flat["t"])


def test_class_line_summarises_each_class_and_counts_the_fits():
    rows = lx.classed_rows(
        [{"start": f"200{i}-01-03", "held": i != 3, "excess": 0.01 * i} for i in range(8)],
        [True, True, False, False, True, True, False, False],
        [True, False, True, False, True, False, True, False])  # fmt: skip
    got = lx.class_line(rows)
    assert [got[c]["quarters"] for c in lx.CLASSES] == [2, 2, 2, 2]
    assert got["level"]["mean"] == pytest.approx((0.02 + 0.06) / 2)
    assert (got["fits"], got["quarters"], len(got["rows"])) == (7, 8, 8)
    assert got["all"]["mean"] == pytest.approx(0.035)


def test_increment_line_measures_the_rule_less_the_change_rule():
    runs = _with_siblings(400)
    bills = list(runs["rule-net"].bills)
    got = lx.increment_line(runs, bills, 252.0, lags=2)
    diff = [a - b for a, b in zip(runs["rule-net"].returns, runs["change-net"].returns,
                                  strict=True)]  # fmt: skip
    assert got["mean_a_year"] == pytest.approx(sum(diff) / len(diff) * 252)
    assert got["active"] == 1.0
    assert set(got["spanning"]) == {"alpha", "alpha_se", "alpha_t", "beta", "r2"}


def test_increment_line_of_the_same_run_is_flat():
    runs = _with_siblings(300)
    runs["change-net"] = runs["rule-net"]
    got = lx.increment_line(runs, list(runs["rule-net"].bills), 252.0, lags=1)
    assert (got["mean_a_year"], got["volatility"], got["ir"], got["active"]) == (0, 0, 0, 0)
    assert got["spanning"]["beta"] == pytest.approx(1.0)


def test_year_lines_give_each_run_in_each_calendar_year():
    runs = _with_siblings(800)
    got = lx.year_lines(runs)
    assert [g["year"] for g in got] == [1990, 1991, 1992]
    assert set(got[1]) == {"experiment", "year", "rule-net", "change-net", "level-net", "hold"}
    want = cm.window_return(runs["rule-net"].times, runs["rule-net"].returns, "1991-01-01",
                            "1991-12-31")["total"]  # fmt: skip
    assert got[1]["rule-net"] == want


def test_record_line_keeps_the_verdict_the_split_and_each_earlier_rule():
    record = json.loads(lx.RECORD.read_text())
    siblings = {u: json.loads((ROOT / "backtests" / f"{u}.json").read_text())
                for u in lx.SIBLINGS}  # fmt: skip
    got = lx.record_line(record, siblings)
    assert got["verdict"] == record["verdict"] and got["trials"] == lx.TRIALS
    assert got["bad_ticks"] == sum(c["name"] == "bad tick" for c in record["checks"])
    assert all(c["name"] != "bad tick" for c in got["checks"])
    assert set(got["siblings"]) == {lx.CHANGE, lx.LEVEL}
    assert got["siblings"][lx.LEVEL]["verdict"] == siblings[lx.LEVEL]["verdict"]


def test_record_line_without_factors_or_in_market_keeps_them_empty():
    record = json.loads(lx.RECORD.read_text())
    del record["factors"], record["in_market"]
    got = lx.record_line(record, {})
    assert got["factors"] == {} and got["in_market"] is None and got["siblings"] == {}


def test_matches_compares_only_the_days_that_both_hold():
    runs = _runs(5)
    run = runs["rule-net"]
    rows = [[t, r + 0.001, 0.0] for t, r in zip(run.times[1:], run.returns[1:], strict=True)]
    assert lx.matches(run, [["1980-01-01T00:00:00+00:00", 9.0, 0.0], *rows]) == pytest.approx(0.001)
    assert lx.matches(run, [["1980-01-01T00:00:00+00:00", 9.0, 0.0]]) == math.inf


def test_paper_trade_line_gives_the_years_at_each_sharpe_ratio():
    lines = [{"name": "hold", "excess_sharpe": 9.0},
             {"name": "rule-net", "excess_sharpe": 0.8, "monthly_sharpe": 0.6}]  # fmt: skip
    got = lx.paper_trade_line(lines, 252.0)
    assert got["years"] == cm.paper_trade_years(0.8)
    assert got["years_half"] == cm.paper_trade_years(0.4)
    assert got["years_monthly"] == cm.paper_trade_years(0.6)


def test_window_lines_and_curve_line_take_the_runs_to_report():
    runs = _with_siblings(13_200)
    lines = le.window_lines(runs, 252.0, names=lx.NAMES)
    assert set(lines[0]) == {"experiment", "window", *lx.NAMES}
    got = le.curve_line(runs, ["1990-10-01", "1990-12-31"], keys=lx.CURVES)
    assert set(got) == {"experiment", "states", *lx.CURVES}


def test_figures_draw_from_the_results():
    path = ROOT / "papers" / lx.UNIT / "results.jsonl"
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    for draw in (lfx.wealth, lfx.cycles, lfx.classes, lfx.timing):
        assert draw(lines).startswith("<svg")


def test_class_window_line_splits_one_class_at_the_window():
    rows = [{"start": "2021-10-04", "class": "level", "excess": 0.02},
            {"start": "2022-04-04", "class": "level", "excess": -0.08},
            {"start": "2022-07-05", "class": "change", "excess": 0.05},
            {"start": "2023-01-03", "class": "level", "excess": 0.04}]  # fmt: skip
    got = lx.class_window_line(rows, "level", lx.RATES)
    assert (got["class"], got["window"]) == ("level", "2022")
    assert got["inside"]["quarters"] == 1 and got["inside"]["mean"] == -0.08
    assert got["outside"]["quarters"] == 2 and got["outside"]["mean"] == pytest.approx(0.03)
