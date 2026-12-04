"""Tests of the study behind the paper on ``hyg-lending-standards`` (#1854)."""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hyg_lending_study as study  # noqa: E402


def test_the_recorded_results_are_what_the_study_writes_from_the_record():
    lines = study.study()
    recorded = (study.PAPER / "results.jsonl").read_text().splitlines()
    assert [json.loads(line) for line in recorded] == json.loads(json.dumps(lines))


def test_worst_falls_gives_the_largest_falls_that_do_not_overlap_in_time_order():
    # Wealth: 1.0, 0.5 (fall of 50%), back to a new peak, 0.9 of it (10%), then 0.7 of a
    # higher peak (30%) that never recovers.
    values = np.array([-0.5, 1.5, -0.1, 0.2, -0.3])
    assert study.worst_falls(values, 2) == [(0, 0), (4, 4)]
    assert study.worst_falls(values, 3) == [(0, 0), (2, 2), (4, 4)]
    assert study.worst_falls(np.array([0.1, 0.2]), 1) == []


def test_quarter_of_names_the_calendar_quarter():
    assert study.quarter_of(date(2008, 1, 1)) == "2008Q1"
    assert study.quarter_of(date(2008, 9, 30)) == "2008Q3"
    assert study.quarter_of(date(2008, 12, 31)) == "2008Q4"


def test_paper_years_is_about_six_point_two_over_the_squared_sharpe_ratio():
    assert math.isclose(study.paper_years(1.0), 6.18, abs_tol=0.01)
    assert math.isclose(study.paper_years(0.5), 4 * study.paper_years(1.0))


def test_annual_sharpe_is_nan_when_returns_do_not_vary():
    assert math.isnan(study.annual_sharpe([0.01, 0.01, 0.01]))
    assert math.isclose(study.annual_sharpe([1.0, 2.0, 3.0]), 2.0 * math.sqrt(252))


def test_quarters_counts_a_quarter_in_hyg_when_most_of_its_days_are():
    days = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 2, 3), date(2020, 4, 1)]
    hyg = np.array([0.01, 0.02, -0.01, 0.03])
    bills = np.zeros(4)
    rule = np.array([0.01, 0.02, 0.0, 0.0])  # in HYG for two of Q1's three days, out in Q2
    rows = study.quarters(rule, hyg, bills, days)
    assert [(r["quarter"], r["in"], r["days"]) for r in rows] == [
        ("2020Q1", True, 3),
        ("2020Q2", False, 1),
    ]
