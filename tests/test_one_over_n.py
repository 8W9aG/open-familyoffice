"""The 1/N benchmark beside buy and hold, and which tickers buy and hold starts with (#1184)."""

import importlib
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import one_over_n
from open_familyoffice.harness import CAPITAL, Market, benchmark_runs
from open_familyoffice.labels import summary, text
from tests.test_harness import FREE, _span_market

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
backtest = importlib.import_module("backtest")


def test_a_late_listing_is_named_and_1n_is_reported():
    m = _span_market()  # EARLY trades from day 0, LATE lists on day 2
    runs = benchmark_runs(m, ["EARLY", "LATE"], FREE, CAPITAL)
    metrics, (check,) = one_over_n.report(runs, ["EARLY", "LATE"], m)
    years = (m.times[-1] - m.times[0]).days / one_over_n.YEAR
    found = summary(runs[1].returns, years, runs[1].bills)
    assert metrics["1/N: a year"].value == pytest.approx(found["a year"])
    assert metrics["1/N: Sharpe"].value == pytest.approx(found["sharpe"])
    assert metrics["1/N: drawdown"].value == pytest.approx(found["max drawdown"])
    assert check.name == "benchmark tickers" and not check.passed
    assert check.reason.endswith("buy and hold holds EARLY only, from 2024-01-01: LATE list "
                                 "later, and 1/N holds each from its listing")  # fmt: skip
    assert "(#1184)" in check.reason


def test_the_warning_names_each_ticker_held_at_the_first_bar_and_each_later_one():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(5)]
    starts = {"A": 0, "B": 0, "C": 1, "D": 2}  # C lists at the second bar, D at the third
    closes = {t: {d: 10.0 + i for i, d in enumerate(times) if i >= s} for t, s in starts.items()}
    m = Market(times, closes, {t: {} for t in starts}, {t: {} for t in starts})
    runs = benchmark_runs(m, list(starts), FREE, CAPITAL)
    _, (check,) = one_over_n.report(runs, list(starts), m)
    assert check.reason.endswith("buy and hold holds A, B only, from 2024-01-01: C, D list "
                                 "later, and 1/N holds each from its listing")  # fmt: skip


def test_a_universe_listed_from_the_start_passes_and_one_ticker_has_no_1n():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(4)]
    closes = {t: {d: 10.0 + i + (t == "B") * i for i, d in enumerate(times)} for t in "AB"}
    m = Market(times, closes, {"A": {}, "B": {}}, {"A": {}, "B": {}})
    metrics, (check,) = one_over_n.report(benchmark_runs(m, ["A", "B"], FREE, CAPITAL),
                                          ["A", "B"], m)  # fmt: skip
    assert check.passed and check.reason.endswith("buy and hold holds every ticker from the start")
    assert set(metrics) == {"1/N: a year", "1/N: Sharpe", "1/N: drawdown"}
    assert one_over_n.report(benchmark_runs(m, ["A"], FREE, CAPITAL), ["A"], m) == ({}, ())


def test_the_1n_sharpe_ratio_is_over_the_bills():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(6)]
    steps = (0.01, -0.004, 0.012, 0.003, -0.002)
    closes = {t: {d: 10.0 * math.prod(1 + s * (1 + (t == "B")) for s in steps[:i])
                  for i, d in enumerate(times)} for t in "AB"}  # fmt: skip
    m = Market(times, closes, {"A": {}, "B": {}}, {"A": {}, "B": {}},
               cash=dict.fromkeys(times, 0.002))  # fmt: skip
    runs = benchmark_runs(m, ["A", "B"], FREE, CAPITAL)
    assert runs[1].bills and all(b == 0.002 for b in runs[1].bills)
    metrics, _ = one_over_n.report(runs, ["A", "B"], m)
    years = (m.times[-1] - m.times[0]).days / one_over_n.YEAR
    over_bills = summary(runs[1].returns, years, runs[1].bills)["sharpe"]
    assert metrics["1/N: Sharpe"].value == pytest.approx(over_bills)
    assert over_bills < summary(runs[1].returns, years)["sharpe"]  # the bills lower it


def test_a_flat_1n_has_no_sharpe_ratio():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(3)]
    closes = {t: dict.fromkeys(times, 10.0) for t in "AB"}
    m = Market(times, closes, {"A": {}, "B": {}}, {"A": {}, "B": {}})
    metrics, _ = one_over_n.report(benchmark_runs(m, ["A", "B"], FREE, CAPITAL), ["A", "B"], m)
    assert set(metrics) == {"1/N: a year", "1/N: drawdown"}  # no variance: no Sharpe ratio


def test_the_metrics_read_as_a_signed_percent_and_a_ratio():
    assert text("1/N: a year", 0.0512) == "+5.1%" and text("1/N: Sharpe", 0.4213) == "0.42"
    assert text("1/N: drawdown", -0.547) == "-54.7%"


ROWS = [["2024-01-01T00:00:00+00:00", 0.1, 0.0], ["2025-01-01T00:00:00+00:00", -0.1, 0.2]]
REASON = "a warning that doesn't change the verdict (#1184): buy and hold holds GLD only"
SHORT = {"name": "benchmark tickers", "passed": False, "reason": REASON}
RESULT = {"metrics": {"1/N: a year": {"value": 0.05}, "1/N: Sharpe": {"value": 0.42},
                      "1/N: drawdown": {"value": -0.547}, "sharpe": {"value": 1.0}},
          "checks": [{"name": "tax", "passed": True, "reason": "x"}, SHORT]}  # fmt: skip


def test_the_table_has_a_1n_column_and_says_what_buy_and_hold_holds():
    lines = backtest.table(ROWS, RESULT).splitlines()
    assert lines[2] == "| Metric | Strategy, net | Buy and hold | 1/N |"
    assert lines[3] == "| --- | --- | --- | --- |"
    assert "| Total | -1.0% | +20.0% | — |" in lines
    assert "| A year | " in lines[5] and lines[5].endswith(" | +5.0% |")
    assert "| Sharpe ratio | +0.00 | +1.41 | +0.42 |" in lines
    assert "| Max drawdown | -10.0% | 0.0% | -54.7% |" in lines
    assert lines[-1] == f"Buy and hold: {SHORT['reason']}." and lines[-2] == ""
    plain = backtest.table(ROWS).splitlines()
    assert plain[2] == "| Metric | Strategy, net | Buy and hold |" and len(plain) == 10
    passed = {**RESULT, "checks": [{**SHORT, "passed": True}]}
    assert not backtest.table(ROWS, passed).splitlines()[-1].startswith("Buy and hold:")


def test_split_and_short_read_the_evaluation():
    assert backtest.split(RESULT) == {"a year": 0.05, "sharpe": 0.42, "max drawdown": -0.547}
    assert backtest.split({"metrics": {"sharpe": {"value": 1.0}}}) == {} == backtest.split({})
    assert backtest.short(RESULT) == SHORT["reason"]
    assert backtest.short({"checks": []}) is None and backtest.short({}) is None
    assert math.isclose(backtest.split(RESULT)["a year"], 0.05)
