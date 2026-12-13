"""Tests of the study behind the paper on ``hyg-ief-relative-momentum`` (#2877)."""

from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hyg_ief_checks as checks  # noqa: E402
import hyg_ief_figures as figures  # noqa: E402
import hyg_ief_study as study  # noqa: E402


def _weekdays(first: date, last: date) -> list[date]:
    """Each weekday from ``first`` to ``last``.

    Args:
        first: The first day.
        last: The last day.
    """
    days = (first + timedelta(days=k) for k in range((last - first).days + 1))
    return [d for d in days if d.weekday() < 5]


def test_returns_are_each_days_change_from_the_close_before():
    closes = {"2020-01-01": 100.0, "2020-01-02": 110.0, "2020-01-06": 99.0}
    out = study.returns(closes, ["2020-01-01", "2020-01-02", "2020-01-06"])
    assert math.isnan(out[0])
    assert np.allclose(out[1:], [0.1, -0.1])


def test_runs_are_the_spans_of_equal_labels():
    assert study.runs(np.array([0, 0, 1, 1, 1, 0])) == [(0, 1), (2, 4), (5, 5)]
    assert study.runs(np.array([1])) == [(0, 0)]


def test_holdings_take_the_nearer_fund_and_merge_short_runs():
    rng = np.random.default_rng(0)
    hyg, ief = rng.normal(0, 0.01, 40), rng.normal(0, 0.01, 40)
    hyg[:3] = np.nan
    truth = np.array([0] * 15 + [1] * 25)
    rule = np.where(truth == 1, hyg, ief)
    # Day 20 looks like IEF, as on a day when both funds move alike: one day can't be a switch.
    rule[20] = ief[20]
    assert (study.holdings(rule, hyg, ief) == truth).all()


def test_first_choice_is_the_first_month_start_after_the_window():
    days = _weekdays(date(2020, 1, 1), date(2020, 12, 31))
    hyg = np.full(len(days), 0.001)
    hyg[:10] = np.nan
    i = study.first_choice(days, hyg)
    ready = 10 + study.WINDOW - 1
    assert i > ready
    assert days[i].month != days[i - 1].month
    assert all(days[k].month == days[k - 1].month for k in range(ready + 1, i))


def test_signal_line_signs_the_gap_by_the_fund_chosen():
    months = [{"hyg held": 1, "hyg": 0.02, "ief": 0.0}, {"hyg held": 0, "hyg": 0.01, "ief": 0.0},
              {"hyg held": 0, "hyg": -0.01, "ief": 0.01}]  # fmt: skip
    line = checks.signal_line(months, "p")
    assert line["months"] == 3 and line["hyg months"] == 1
    assert math.isclose(line["hit rate"], 2 / 3)
    assert math.isclose(line["mean gap"], (0.02 - 0.01 + 0.02) / 3)


def test_regime_lines_group_months_by_each_funds_sign():
    months = [{"hyg": -0.01, "ief": 0.01, "hyg held": 0, "rule": 0.01, "benchmark": 0.0},
              {"hyg": -0.01, "ief": -0.01, "hyg held": 1, "rule": -0.01, "benchmark": -0.01},
              {"hyg": 0.01, "ief": 0.01, "hyg held": 1, "rule": 0.01, "benchmark": 0.01},
              {"hyg": 0.02, "ief": -0.01, "hyg held": 1, "rule": 0.02,
               "benchmark": 0.005}]  # fmt: skip
    rows = {r["regime"]: r for r in checks.regime_lines(months)}
    stress = rows["credit stress: HYG down, IEF up"]
    assert stress["months"] == 1 and stress["hyg share"] == 0.0
    assert math.isclose(stress["mean gap"], 0.01)
    assert math.isclose(rows["rates up: HYG up, IEF down"]["summed gap"], 0.015)
    assert rows["both down"]["hyg share"] == 1.0


def test_leave_out_gives_the_named_years_the_benchmarks_returns():
    rng = np.random.default_rng(2)
    bench = rng.normal(0.0002, 0.005, 600)
    rule = bench.copy()
    years = np.array([2008] * 200 + [2009] * 200 + [2022] * 200)
    rule[:200] += 0.002
    rows = {r["years"]: r for r in checks.leave_out_lines(rule, bench, np.zeros(600), years)}
    assert rows["none"]["difference"] > 0
    assert math.isclose(rows["2008"]["difference"], 0.0, abs_tol=1e-12)
    assert rows["2022"]["difference"] == rows["none"]["difference"]


def test_after_tax_reads_the_excess_from_the_checks_reason():
    reason = "its mean excess is 0.000020 a period"
    good = [{"name": "excess after costs and tax", "reason": reason}]
    assert study.after_tax(good) == 0.00002
    with pytest.raises(ValueError, match="no excess"):
        study.after_tax([{"name": "excess after costs and tax", "reason": "changed"}])


def test_drawdown_line_names_the_peak_and_the_trough():
    days = _weekdays(date(2021, 1, 4), date(2021, 1, 15))
    values = np.array([0.01, 0.01, -0.1, -0.1, 0.05, 0.3, 0.0, 0.0, 0.0, 0.0])
    line = study.drawdown_line("rule", values, days)
    assert line["peak"] == days[1].isoformat() and line["trough"] == days[3].isoformat()
    assert math.isclose(line["depth"], 1 - 0.9 * 0.9)


def _record() -> tuple[dict, np.ndarray, np.ndarray]:
    """A small record of the rule, with HYG's and IEF's returns on its days."""
    days = _weekdays(date(2007, 4, 2), date(2026, 1, 30))
    n = len(days)
    rng = np.random.default_rng(3)
    hyg, ief = rng.normal(0.0002, 0.006, n), rng.normal(0.0001, 0.004, n)
    hyg[:20] = np.nan
    month = np.array([d.year * 12 + d.month for d in days])
    held = (month % 3 == 0).astype(int)
    held[: study.first_choice(days, hyg)] = 0
    rule = np.where(held == 1, np.nan_to_num(hyg), ief)
    bench = np.where(np.isnan(hyg), ief, 0.5 * np.nan_to_num(hyg) + 0.5 * ief)
    side = {"periods": 1, "sharpe": 0.1, "benchmark sharpe": 0.1, "mean excess": 0.0}
    record = {
        "run": "2026-01-31T00:00:00+00:00", "periods": n, "verdict": "paper trade",
        "series": [[d.isoformat(), r, b] for d, r, b in zip(days, rule, bench, strict=True)],
        "bills": [0.00005] * n,
        "strategy, net": {"sharpe": 0.4, "a year": 0.05, "volatility": 0.07,
                          "max drawdown": -0.2},
        "buy and hold": {"sharpe": 0.3, "a year": 0.03, "volatility": 0.06,
                         "max drawdown": -0.15},
        "metrics": {"dsr": 0.99, "costs": 0.1, "turnover": 0.01, "mean gross exposure": 1.0,
                    "beta, market": 0.02, "in-market excess over benchmark": 0.00001,
                    "exposure null p-value": 0.001},
        "factors": {"FF5 + momentum": {"alpha": [0.03, 0.01], "loadings": {}, "r2": 0.02}},
        "out of sample": {"split": "2009-12-31", "before": side, "after": side},
        "checks": [{"name": "bad tick", "passed": False, "reason": ""},
                   {"name": "excess after costs and tax", "passed": True,
                    "reason": "its mean excess over the benchmark is -0.000020 a period"}],
    }  # fmt: skip
    return record, hyg, ief


def test_results_start_at_the_first_choice_and_find_the_holdings(monkeypatch):
    monkeypatch.setattr(checks, "DRAWS", 20)
    monkeypatch.setattr(checks, "REPLICATES", 20)
    record, hyg, ief = _record()
    lines = study.results(record, hyg, ief)
    kinds = [x["kind"] for x in lines]
    for kind in ("record", "holdings", "full", "period", "year", "leave out", "signal",
                 "regime", "bootstrap", "timing", "drawdown", "paper trade", "path"):  # fmt: skip
        assert kind in kinds
    holdings = next(x for x in lines if x["kind"] == "holdings")
    assert holdings["matched"] == 1.0
    assert lines[0]["checks failed"] == ["bad tick"] and lines[0]["suspect ticks"] == 1
    assert lines[0]["excess after tax"] == -0.00002
    paths = [x for x in lines if x["kind"] == "path"]
    # HYG has 20 days of NaN, and then the window: the first choice is in late 2007.
    assert paths[0]["month"].startswith("2007-1")
    assert {x["period"] for x in lines if x["kind"] == "timing"} == {"all", "2010-2026"}
    years = [x for x in lines if x["kind"] == "year"]
    assert years[0]["year"] == 2007 and years[-1]["year"] == 2026


@pytest.mark.parametrize("name", list(figures.FIGURES))
def test_figures_draw_from_the_results(name, monkeypatch):
    monkeypatch.setattr(checks, "DRAWS", 20)
    monkeypatch.setattr(checks, "REPLICATES", 20)
    record, hyg, ief = _record()
    lines = json.loads(json.dumps(study.results(record, hyg, ief)))
    svg = figures.FIGURES[name](lines)
    assert svg.startswith("<svg") and "</svg>" in svg
