"""Tests of the study behind the paper on ``gold-real-yield-shock-exit`` (#2659)."""

# Reads data: backtests, papers/gold-real-yield-shock-exit

from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gold_shock_study as study  # noqa: E402
from test_hyg_lending_study import _close  # noqa: E402


def test_the_recorded_results_are_what_the_study_writes_from_the_record():
    # Floats can differ in the last digit from one platform's maths library to another's.
    lines = json.loads(json.dumps(study.study()))
    recorded = [
        json.loads(line) for line in (study.PAPER / "results.jsonl").read_text().splitlines()
    ]
    assert len(lines) == len(recorded)
    assert all(_close(a, b) for a, b in zip(lines, recorded, strict=True))


def test_spells_are_the_runs_of_days_on_which_the_rule_differs_from_gld():
    gld = np.array([0.01, 0.02, -0.03, 0.01, 0.02, -0.01])
    rule = np.array([0.01, 0.0, 0.0, 0.01, 0.0, -0.01])
    assert study.spells(rule, gld) == [(1, 2), (4, 4)]
    assert study.spells(gld, gld) == []


def _days(n: int) -> list[date]:
    """``n`` days in a row from 1 January 2020.

    Args:
        n: How many days.
    """
    return [date(2020, 1, 1) + timedelta(days=k) for k in range(n)]


def test_spell_lines_give_each_spell_its_returns_and_its_share_of_the_gap():
    gld = np.array([0.01, -0.1, 0.02, -0.05])
    rule = np.array([0.01, 0.0, 0.02, 0.0])
    rows = study.spell_lines({"rule": rule, "gld": gld}, np.zeros(4), _days(4), [(1, 1), (3, 3)])
    assert [(r["start"], r["days"]) for r in rows] == [("2020-01-02", 1), ("2020-01-04", 1)]
    assert math.isclose(rows[0]["gld"], -0.1)
    assert math.isclose(rows[0]["share"], 0.1 / 0.15)
    assert math.isclose(sum(r["share"] for r in rows), 1.0)


def test_leave_out_puts_the_named_spells_back_in_gold():
    rng = np.random.default_rng(1)
    gld = rng.normal(0.0005, 0.01, 400)
    bills = np.full(400, 0.0001)
    rule = gld.copy()
    rule[100:110] = bills[100:110]
    days = [date(2008, 1, 1) + timedelta(days=k) for k in range(400)]
    rows = study.leave_out_lines(rule, gld, bills, days, [(100, 109)])
    by_name = {r["spells"]: r for r in rows}
    assert by_name["none"]["count"] == 0
    assert by_name["2008"]["count"] == 1
    # With its one spell put back, the rule is GLD, so the gap and the difference are zero.
    assert math.isclose(by_name["2008"]["difference"], 0.0, abs_tol=1e-12)
    assert by_name["2008"]["mean gap"] == 0.0
    assert by_name["2013"]["count"] == 0
    assert by_name["2013"]["difference"] == by_name["none"]["difference"]


def test_placement_puts_every_spell_whole_and_apart_from_the_others():
    rng = np.random.default_rng(0)
    lengths = [5, 3, 1]
    for _ in range(200):
        out = study.placement(lengths, 30, rng)
        assert out.sum() == sum(lengths)
        runs = study.spells(out, np.zeros(30))
        assert sorted(last + 1 - first for first, last in runs) == sorted(lengths)


def test_placement_can_fill_the_days_with_one_day_between_spells():
    out = study.placement([2, 2], 5, np.random.default_rng(0))
    assert out.tolist() == [1, 1, 0, 1, 1]


def test_timing_sets_the_rules_spells_against_random_ones():
    rng = np.random.default_rng(2)
    gld = rng.normal(0.0004, 0.01, 300)
    gld[50:60] = -0.02  # the rule's spell falls on GLD's worst days
    bills = np.zeros(300)
    line = study.timing(gld, bills, [(50, 59)])
    assert line["spells"] == 1
    assert line["days out"] == 10
    assert line["rule, no costs"] > line["p95"]
    assert line["at or above"] < 0.05
    assert sum(n for _, n in line["bins"]) == study.DRAWS


def test_exits_line_gives_the_rate_and_the_chance_of_no_exit():
    days = [date(2000, 1, 1), date(2009, 12, 31)]
    line = study.exits_line(days, [(0, 0), (1, 1)])
    assert math.isclose(line["years"], 3653 / 365.25)
    assert math.isclose(line["no exit"]["1"], math.exp(-line["a year"]))
    assert line["years with an exit"] == 2
