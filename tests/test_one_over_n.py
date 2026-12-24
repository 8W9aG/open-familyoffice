"""The 1/N benchmark beside buy and hold, and which tickers buy and hold starts with (#1184)."""

import importlib
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice.costs.fxcarry import resized
from open_familyoffice.evaluation import one_over_n
from open_familyoffice.evaluation.harness import CAPITAL, Market, benchmark_runs, simulate
from open_familyoffice.site.labels import summary, text
from tests.test_harness import FREE, _span_market

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
backtest = importlib.import_module("backtest")


def test_a_late_listing_is_named_and_1n_is_reported():
    m = _span_market()  # EARLY trades from day 0, LATE lists on day 2
    runs = benchmark_runs(m, ["EARLY", "LATE"], FREE, CAPITAL)
    metrics, (check,) = one_over_n.report(runs, ["EARLY", "LATE"], m)
    years = (m.times[-1] - m.times[0]).days / one_over_n.YEAR
    found = summary(runs[2].returns, years, runs[2].bills)
    assert metrics["1/N: a year"].value == pytest.approx(found["a year"])
    assert metrics["1/N: Sharpe"].value == pytest.approx(found["sharpe"])
    assert metrics["1/N: drawdown"].value == pytest.approx(found["max drawdown"])
    assert check.name == "benchmark tickers" and not check.passed
    assert check.reason.endswith("buy and hold holds EARLY from 2024-01-01: LATE list later, and "
                                 "buy and hold buys each at its listing with an equal share of "
                                 "the book (#1422)")  # fmt: skip
    assert "(#1184)" in check.reason


def test_the_warning_names_each_ticker_held_at_the_first_bar_and_each_later_one():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(5)]
    starts = {"A": 0, "B": 0, "C": 1, "D": 2}  # C lists at the second bar, D at the third
    closes = {t: {d: 10.0 + i for i, d in enumerate(times) if i >= s} for t, s in starts.items()}
    m = Market(times, closes, {t: {} for t in starts}, {t: {} for t in starts})
    runs = benchmark_runs(m, list(starts), FREE, CAPITAL)
    _, (check,) = one_over_n.report(runs, list(starts), m)
    assert check.reason.endswith("buy and hold holds A, B from 2024-01-01: C, D list later, and "
                                 "buy and hold buys each at its listing with an equal share of "
                                 "the book (#1422)")  # fmt: skip


def _staggered():
    """A and B list on the first day, C on the second and D on the third, over five days."""
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(5)]
    starts = {"A": 0, "B": 0, "C": 1, "D": 2}
    closes = {t: {d: 10.0 + i * (1 + n) for i, d in enumerate(times) if i >= s}
              for n, (t, s) in enumerate(starts.items())}  # fmt: skip
    return Market(times, closes, {t: {} for t in starts}, {t: {} for t in starts})


def test_buy_and_hold_shares_the_book_equally_at_each_listing_then_drifts():
    m = _staggered()
    run = simulate(m, one_over_n.buy_and_hold(list("ABCD"), m), FREE, CAPITAL)
    assert run.held[0] == pytest.approx({"A": 0.5, "B": 0.5})
    assert run.held[1] == pytest.approx(dict.fromkeys("ABC", 1 / 3))
    assert run.held[2] == pytest.approx(dict.fromkeys("ABCD", 1 / 4))
    assert run.held[3] != pytest.approx(dict.fromkeys("ABCD", 1 / 4))  # no new listing: drift
    assert {t.day for t in run.trades} == {d.date() for d in m.times[:3]}


def test_buy_and_hold_returns_the_drifted_weights_when_nothing_lists():
    m = _staggered()
    policy = one_over_n.buy_and_hold(list("ABCD"), m)
    assert policy(m.times[0], {}) == {"A": 0.5, "B": 0.5}
    drifted = {"A": 0.6, "B": 0.4}
    assert policy(m.times[0], drifted) is drifted
    assert policy(m.times[1], drifted) == dict.fromkeys("ABC", 1 / 3)
    assert policy(m.times[1], drifted) is drifted  # C is bought: no second share-out
    unpriced = datetime(2023, 12, 31, tzinfo=UTC)  # no ticker has a close: not a listing
    assert policy(unpriced, drifted) is drifted
    assert policy(m.times[0], {}) == {"A": 0.5, "B": 0.5}  # a new start forgets C
    assert policy(m.times[1], drifted) == dict.fromkeys("ABC", 1 / 3)


def test_buy_and_hold_with_no_market_shares_once_among_every_ticker():
    policy = one_over_n.buy_and_hold(["A", "B"])
    now = datetime(2024, 1, 1, tzinfo=UTC)
    assert policy(now, {}) == {"A": 0.5, "B": 0.5}
    drifted = {"A": 0.7, "B": 0.3}
    assert policy(now + timedelta(days=1), drifted) is drifted


def test_reset_goes_back_to_the_newest_equal_shares():
    m = _staggered()
    run = simulate(m, one_over_n.reset(list("ABCD"), m, "daily"), FREE, CAPITAL)
    assert all(h == pytest.approx(dict.fromkeys("ABCD", 1 / 4)) for h in run.held[2:])


def test_reset_drifts_after_a_reset_until_the_next_period():
    days = (30, 31, 32, 33, 34)  # 30 and 31 Jan, then 1 to 3 Feb: a monthly reset on 1 Feb only
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d - 1) for d in days]
    closes = {"A": {t: 100.0 * 1.2**i for i, t in enumerate(times)},
              "B": dict.fromkeys(times, 100.0)}  # fmt: skip
    m = Market(times, closes, {"A": {}, "B": {}}, {"A": {}, "B": {}})
    run = simulate(m, one_over_n.reset(["A", "B"], m, "monthly"), FREE, CAPITAL)
    assert run.held[2] == pytest.approx({"A": 0.5, "B": 0.5})
    assert run.held[3]["A"] > 0.5  # 2 Feb is in the same month: the weights drift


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
    assert runs[2].bills and all(b == 0.002 for b in runs[2].bills)
    metrics, _ = one_over_n.report(runs, ["A", "B"], m)
    years = (m.times[-1] - m.times[0]).days / one_over_n.YEAR
    over_bills = summary(runs[2].returns, years, runs[2].bills)["sharpe"]
    assert metrics["1/N: Sharpe"].value == pytest.approx(over_bills)
    assert over_bills < summary(runs[2].returns, years)["sharpe"]  # the bills lower it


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


# A forward is resized to its newest equal share, not to its first one (#4138)


def _forwards(*unfunded):
    """A from 30 January and B from 31 January, with bills of 1% a period, over five days."""
    times = [datetime(2024, 1, 30, tzinfo=UTC) + timedelta(days=d) for d in range(5)]
    closes = {"A": dict.fromkeys(times, 10.0), "B": dict.fromkeys(times[1:], 20.0)}
    empty = {t: {} for t in closes}
    return Market(times, closes, empty, dict(empty), cash=dict.fromkeys(times[1:], 0.01),
                  carry={t: {} for t in unfunded})  # fmt: skip


def test_a_pair_is_resized_to_its_share_after_a_later_listing_so_the_book_is_not_levered():
    m = _forwards("A", "B")
    policy = resized(one_over_n.buy_and_hold(["A", "B"], m), m.carry, "monthly")
    run = simulate(m, policy, FREE, CAPITAL)
    assert run.held[0] == pytest.approx({"A": 1.0})
    assert run.held[1] == pytest.approx({"A": 0.5, "B": 0.5})  # B lists on 31 January
    assert run.held[2] == pytest.approx({"A": 0.5, "B": 0.5})  # 1 February: the resize
    assert max(sum(h.values()) for h in run.held) == pytest.approx(1.0)
    assert run.held[3] == pytest.approx({"A": 0.5 / 1.01, "B": 0.5 / 1.01}, rel=1e-3)  # no resize


def test_a_pair_that_lists_after_a_stock_is_resized_and_the_stock_drifts():
    m = _forwards("B")
    policy = resized(one_over_n.buy_and_hold(["A", "B"], m), m.carry, "monthly")
    assert policy(m.times[0], {}) == {"A": 1.0}
    assert policy(m.times[1], {"A": 1.0}) == {"A": 0.5, "B": 0.5}
    assert policy(m.times[2], {"A": 0.6, "B": 0.4}) == {"A": 0.6, "B": 0.5}


def test_a_listing_starts_the_resize_clock_again():
    m = _forwards("A", "B")
    m.closes["B"].pop(m.times[1])  # B lists on 1 February, the first time of a new month
    policy = resized(one_over_n.buy_and_hold(["A", "B"], m), m.carry, "monthly")
    policy(m.times[0], {})
    assert policy(m.times[2], {"A": 1.0}) == {"A": 0.5, "B": 0.5}
    drifted = {"A": 0.6, "B": 0.3}
    assert policy(m.times[3], drifted) is drifted  # the listing was February's resize
