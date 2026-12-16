"""Tests of the study behind the paper on ``platinum-cheap-against-gold-uptrend`` (#3074)."""

from __future__ import annotations

import copy
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hyg_ief_checks as checks  # noqa: E402
import platinum_gold_gap as gap  # noqa: E402
import platinum_uptrend_study as study  # noqa: E402


def _weekdays(first: date, last: date) -> list[date]:
    """Each weekday from ``first`` to ``last``.

    Args:
        first: The first day.
        last: The last day.
    """
    days = (first + timedelta(days=k) for k in range((last - first).days + 1))
    return [d for d in days if d.weekday() < 5]


def _spells(held: np.ndarray) -> list[list[int]]:
    """Each run of ones in ``held``, as its first and last row.

    Args:
        held: One flag a day.
    """
    edges = np.flatnonzero(np.diff(np.r_[0, held, 0]))
    return [[int(a), int(b) - 1] for a, b in zip(edges[::2], edges[1::2], strict=True)]


def _records() -> tuple[dict, dict]:
    """Small records of the rule and of trial 1, on the same days, with platinum's 2008 hole.

    Trial 1 holds platinum in three months of four. The rule holds it in half of those.
    """
    days = [d for d in _weekdays(date(2004, 1, 5), date(2026, 12, 11))
            if not gap.HOLE[0] < d < gap.HOLE[1]]  # fmt: skip
    n = len(days)
    plat = np.random.default_rng(4).normal(0.0002, 0.015, n)
    month = np.array([d.year * 12 + d.month for d in days])
    parent = (month % 4 != 0).astype(int)
    rule = parent * (month % 2)
    bills = np.full(n, 0.0001)
    side = {"periods": 1, "sharpe": 0.1, "benchmark sharpe": 0.1, "mean excess": 0.0}
    run = {"sharpe": 0.4, "a year": 0.05, "volatility": 0.2, "max drawdown": -0.3}

    def record(held: np.ndarray) -> dict:
        """One rule's record.

        Args:
            held: Its flag a day.
        """
        own = np.where(held == 1, plat, bills)
        return {
            "run": "2026-12-15T00:00:00+00:00", "periods": n, "verdict": "paper trade",
            "series": [[f"{d.isoformat()}T04:00:00+00:00", r, p]
                       for d, r, p in zip(days, own, plat, strict=True)],
            "bills": bills.tolist(), "trades": _spells(held),
            "strategy, net": run, "buy and hold": run | {"sharpe": 0.2},
            "metrics": {"dsr": 0.97, "costs": 0.1, "turnover": 0.01,
                        "mean gross exposure": 0.4, "beta, market": 0.1,
                        "in-market excess over benchmark": 0.00001,
                        "exposure null p-value": 0.05},
            "factors": {"FF5 + momentum": {"alpha": [0.05, 0.03], "loadings": {}, "r2": 0.03}},
            "out of sample": {"split": "2019-12-31", "before": side, "after": side},
            "checks": [{"name": "excess after costs and tax", "passed": True,
                        "reason": "its mean excess over the benchmark is 0.000003 a period"}],
        }  # fmt: skip

    return record(rule), record(parent)


@pytest.fixture(scope="module")
def lines() -> list[dict]:
    """The study's results on the small records, with few draws."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(checks, "DRAWS", 20)
        patch.setattr(checks, "REPLICATES", 20)
        return study.results(*_records())


def test_results_hold_every_kind_with_the_paths_last(lines):
    kinds = [x["kind"] for x in lines]
    for kind in ("record", "full", "period", "year", "leave out", "signal", "bootstrap",
                 "timing", "gate", "gate signal", "gate timing", "hole", "drawdown", "scaled",
                 "paper trade", "path"):  # fmt: skip
        assert kind in kinds
    assert kinds.index("path") == len(kinds) - kinds.count("path")
    assert lines[0]["trials"] == study.TRIALS
    assert {x["years"] for x in lines if x["kind"] == "leave out"} == set(study.LEAVE_OUT)
    boots = [(x["against"], x["period"]) for x in lines if x["kind"] == "bootstrap"]
    assert len(boots) == 8 and {a for a, _ in boots} == {"platinum", "trial 1"}
    assert {x["series"] for x in lines if x["kind"] == "full"} == {"rule", "trial 1", "platinum"}


def test_each_year_and_path_gives_both_rules_positions(lines):
    years = [x for x in lines if x["kind"] == "year"]
    assert years[0]["year"] == 2004 and years[-1]["year"] == 2026
    # The rule holds platinum only in trial 1's months, so it never holds more of a year.
    assert all(x["rule held"] <= x["trial 1 held"] for x in years)
    paths = [x for x in lines if x["kind"] == "path"]
    assert all({"rule held", "trial 1 held", "rule", "trial 1", "platinum"} <= set(x)
               for x in paths)  # fmt: skip


def test_the_gate_counts_the_days_and_months_that_trial_1_held_and_the_rule_dropped(lines):
    gate = next(x for x in lines if x["kind"] == "gate")
    assert gate["rule only"] == 0
    assert gate["days"] + gate["both"] == gate["trial 1 days"]
    signal = next(x for x in lines if x["kind"] == "gate signal")
    timing = next(x for x in lines if x["kind"] == "gate timing")
    assert signal["held"] + signal["out"] == timing["months"]
    assert timing["held months"] == signal["held"] and "hyg months" not in timing


def test_the_hole_line_sets_the_bar_to_zero_in_each_series():
    record, _ = _records()
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    k = days.index(gap.HOLE[1])
    plat = np.array([row[2] for row in record["series"]])
    plat[k] = -0.4
    series = {"platinum": plat}
    line = study.hole_line(series, {"rule": np.ones(len(days), dtype=int)}, days)
    assert line["bar"] == -0.4 and line["rule held"] == 1
    in_2008 = np.array([d.year == 2008 for d in days])
    assert math.isclose(line["2008"]["platinum"], float(np.prod(1 + plat[in_2008]) - 1))
    plat[k] = 0.0
    assert math.isclose(line["2008 without the bar"]["platinum"],
                        float(np.prod(1 + plat[in_2008]) - 1))  # fmt: skip


def test_the_scaled_trial_1_has_the_rules_volatility(lines):
    scaled = next(x for x in lines if x["kind"] == "scaled")
    rule = next(x for x in lines if x["kind"] == "full" and x["series"] == "rule")
    assert 0 < scaled["weight"] < 1
    assert math.isclose(scaled["volatility"], rule["volatility"], rel_tol=1e-9)


def test_paper_trade_years_are_none_for_a_sharpe_ratio_at_or_below_zero(lines):
    trades = [x for x in lines if x["kind"] == "paper trade"]
    assert {x["of"] for x in trades} == {"rule over bills", "rule less platinum",
                                         "rule less trial 1"}  # fmt: skip
    assert all((x["years"] is None) == (x["sharpe"] <= 0) for x in trades)


@pytest.mark.parametrize("change", ["bills", "platinum"])
def test_results_stop_when_the_two_records_differ(change):
    record, parent = _records()
    other = copy.deepcopy(parent)
    if change == "bills":
        other["bills"][0] += 0.001
    else:
        other["series"][0][2] += 0.001
    with pytest.raises(ValueError, match="differ"):
        study.results(record, other)
