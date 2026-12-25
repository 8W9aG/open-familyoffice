"""Tests of the study behind the paper on ``hyg-lending-standards`` (#1854)."""

# Reads data: backtests, papers/hyg-lending-standards

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hyg_lending_study as study  # noqa: E402


def _close(a: object, b: object) -> bool:
    """Whether two JSON values are equal, with floats equal to 1e-9 of their size.

    Args:
        a: One value.
        b: The other.
    """
    if isinstance(a, float) or isinstance(b, float):
        return (
            isinstance(a, (int, float))
            and isinstance(b, (int, float))
            and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
        )
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_close(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_close(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def test_the_recorded_results_are_what_the_study_writes_from_the_record():
    # Floats can differ in the last digit from one platform's maths library to another's.
    lines = json.loads(json.dumps(study.study()))
    recorded = [
        json.loads(line) for line in (study.PAPER / "results.jsonl").read_text().splitlines()
    ]
    assert len(lines) == len(recorded)
    assert all(_close(a, b) for a, b in zip(lines, recorded, strict=True))


def test_close_compares_floats_with_a_tolerance_and_the_rest_exactly():
    assert _close({"a": [1.0, "x"]}, {"a": [1.0 + 1e-13, "x"]})
    assert not _close({"a": 1.0}, {"a": 1.001})
    assert not _close({"a": 1.0}, {"b": 1.0})
    assert not _close([1.0], [1.0, 2.0])
    assert not _close(1.0, "1.0")
    assert _close(2, 2)


def test_worst_falls_gives_the_largest_falls_that_do_not_overlap_in_time_order():
    # Wealth falls 50%, then reaches a new peak. It falls 10%, reaches a higher peak, and
    # falls 30% to the end.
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
