"""Tests of the measures and helpers of the paper on ``crypto-mayer-multiple`` (#2011)."""

# Reads data: backtests/crypto-mayer-multiple.json, units

from __future__ import annotations

import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import mayer_multiple_model as mm  # noqa: E402
import mayer_multiple_study as ms  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL, Market, Run  # noqa: E402


def _times(n, start="2016-12-30"):
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [first + timedelta(days=i) for i in range(n)]


def test_multiple_reads_the_last_window_and_needs_a_full_one():
    assert mm.multiple([1.0, 2.0, 3.0], 3) == pytest.approx(1.5)
    assert mm.multiple([5.0, 1.0, 2.0, 3.0], 3) == pytest.approx(1.5)
    assert mm.multiple([1.0, 2.0], 3) is None


def test_quarter_starts_split_the_days_by_calendar_quarter():
    times = [t.isoformat() for t in _times(5)]  # 30 Dec 2016 to 3 Jan 2017
    assert mm.quarter_starts(times) == [("2016Q4", 0, 2), ("2017Q1", 2, 5)]


def test_compound_and_log_gap():
    assert mm.compound([0.1, -0.1]) == pytest.approx(-0.01)
    assert mm.log_gap([0.1, 0.0], [0.0, 0.0]) == pytest.approx(math.log(1.1))
    assert mm.log_gap([0.1, 0.2], [0.0, 0.0], 1) == pytest.approx(math.log(1.2))
    assert mm.log_gap([0.1, 0.2], [0.0, 0.0], 0, 1) == pytest.approx(math.log(1.1))


def test_attribution_steps_telescope_to_the_whole_gap():
    runs = {"a": [0.1, 0.05], "b": [0.02, 0.0], "c": [-0.01, 0.03]}
    steps = mm.attribution(runs, ["a", "b", "c"])
    assert [(s["from"], s["to"]) for s in steps] == [("a", "b"), ("b", "c")]
    total = sum(s["log_gap"] for s in steps)
    assert total == pytest.approx(mm.log_gap(runs["a"], runs["c"]))
    assert math.prod(s["wealth_ratio"] for s in steps) == pytest.approx(math.exp(total))


def _quarter_case():
    """Times over a quarter's turn, closes for two coins, and one run."""
    times = [t.isoformat() for t in _times(5)]  # periods: 30 Dec, 31 Dec, 1, 2 and 3 Jan
    closes = {
        "A": {times[0]: 1.0, times[1]: 1.0, times[2]: 4.0, times[3]: 4.0, times[4]: 8.0},
        "B": {times[3]: 2.0, times[4]: 3.0},  # listed later: no close at the quarter's start
    }
    return times, closes, {"rule": [0.1, 0.0, 0.5, 1.0]}


def test_quarter_rows_read_the_multiple_at_each_start_and_flag_the_cap():
    times, closes, runs = _quarter_case()
    rows = mm.quarter_rows(times, closes, runs, window=2, cap=1.5)
    assert [r["quarter"] for r in rows] == ["2016Q4", "2017Q1"]
    first, second = rows
    assert first["multiple"] == {"A": None, "B": None}  # one close of A, and none of B
    assert first["out"] == []
    assert first["coin"] == {"A": 3.0, "B": None}  # 1 at 30 Dec to 4 at 1 Jan; B has no close
    assert first["runs"]["rule"] == pytest.approx(0.1)
    # At 1 Jan, A's last two closes are 1 and 4: 4 over 2.5 is 1.6, at the cap or above.
    assert second["multiple"]["A"] == pytest.approx(1.6)
    assert second["out"] == ["A"]
    assert second["multiple"]["B"] is None
    assert second["coin"]["A"] == pytest.approx(1.0)  # 4 to 8
    assert second["periods"] == 2
    assert second["runs"]["rule"] == pytest.approx(1.5 * 2.0 - 1)


def test_quarter_rows_read_closes_from_before_the_first_time():
    times, closes, runs = _quarter_case()
    early = (datetime.fromisoformat(times[0]) - timedelta(days=1)).isoformat()
    closes["A"] = {early: 3.0, **closes["A"]}
    rows = mm.quarter_rows(times, closes, runs, window=2, cap=10.0)
    assert rows[0]["multiple"]["A"] == pytest.approx(0.5)  # 1 over the mean of 3 and 1


def test_gate_counts_the_starts_read_and_closed():
    times, closes, runs = _quarter_case()
    got = mm.gate(mm.quarter_rows(times, closes, runs, window=2, cap=1.5))
    assert got["quarters"] == 2
    assert got["coins"]["A"] == {"read": 1, "closed": ["2017Q1"], "highest": pytest.approx(1.6),
                                 "highest quarter": "2017Q1"}  # fmt: skip
    assert got["coins"]["B"] == {"read": 0, "closed": [], "highest": None,
                                 "highest quarter": None}  # fmt: skip
    assert mm.gate([]) == {"quarters": 0, "coins": {}}


def test_annual_sharpe_scales_the_daily_ratio():
    values = [0.01, -0.01, 0.02, 0.0]
    daily = np.mean(values) / np.std(values, ddof=1)
    assert mm.annual_sharpe(values) == pytest.approx(daily * math.sqrt(365))


def test_sharpe_gap_is_zero_for_the_same_series_and_brackets_a_real_gap():
    rng = np.random.default_rng(3)
    a = list(rng.normal(0.002, 0.02, 400))
    same = mm.sharpe_gap(a, a, block=10, replicates=200, seed=0)
    assert same["gap"] == pytest.approx(0.0)
    assert same["low"] == pytest.approx(0.0) and same["high"] == pytest.approx(0.0)
    assert same["at or below zero"] == 1.0
    b = [x - 0.003 for x in a]
    got = mm.sharpe_gap(a, b, block=10, replicates=200, seed=0)
    assert got["gap"] > 0 and got["low"] <= got["gap"] <= got["high"]
    assert 0.0 <= got["at or below zero"] < 0.5


def test_free_and_bare_take_away_each_cost():
    model = ms.free(VENUES["ibkr-us-stocks"])
    assert model.fee(100.0, 10.0, False) == 0.0
    m = Market(times=_times(2), closes={"A": {}}, dividends={}, spreads={"A": {"2017-01": 0.01}},
               fees={"A": "coinbase-advanced-us"})  # fmt: skip
    got = ms.bare(m)
    assert got.spreads == {"A": {}} and got.fees == {}
    assert m.spreads == {"A": {"2017-01": 0.01}}


def test_variant_changes_only_the_copy():
    unit = units.load().strategies[ms.UNIT]
    got = ms.variant(unit, cap=3.0, window=100)
    assert got.parameters["cap"] == 3.0 and got.parameters["window"] == 100
    assert unit.parameters["cap"] == 2.4 and unit.parameters["window"] == 200


NAMES = ("rule", "rule-gross", "no-cap", "equal-quarterly", "equal-daily",
         "equal-quarterly-gross", "equal-daily-gross", "btc")  # fmt: skip


def _runs(times):
    """Small runs on the same days, with every name that the line builders read."""
    n = len(times) - 1
    rng = np.random.default_rng(7)
    out = {}
    for name in NAMES:
        returns = tuple(float(x) for x in rng.normal(0.002, 0.03, n))
        out[name] = Run(times=tuple(t.isoformat() for t in times[1:]), returns=returns,
                        turnover=0.01, costs=0.02 * CAPITAL, trades=(), short=False,
                        held=tuple({"BTC-USD": 0.5, "ETH-USD": 0.5} for _ in range(n)),
                        bills=tuple([0.0001] * n))  # fmt: skip
    return out


def _market(times):
    """A market of the two coins on ``times``, with rising closes."""
    closes = {t: {d: 100.0 * k**i for i, d in enumerate(times)}
              for k, t in ((1.01, "BTC-USD"), (1.1, "ETH-USD"))}  # fmt: skip
    return Market(times=times, closes=closes, dividends={}, spreads={})


def test_run_and_summary_lines_measure_each_run_and_period():
    times = _times(400, "2017-12-01")
    runs = _runs(times)
    bills = list(runs["rule"].bills)
    lines = ms.run_lines(runs, bills)
    spans = {(x["name"], x["span"]) for x in lines}
    assert ("rule", "all") in spans and ("rule", "2016-2017") in spans
    assert ("btc", "2018-2026") in spans
    early = next(x for x in lines if x["name"] == "rule" and x["span"] == "2016-2017")
    assert early["periods"] == 30  # the runs end each period from 2 to 31 December 2017
    costs, *trade = ms.summary_lines(runs, bills)[:3], ms.summary_lines(runs, bills)[3:]
    assert [c["name"] for c in costs] == ["rule", "equal-quarterly", "equal-daily"]
    spans = [x["span"] for x in trade[0]]
    assert spans == ["all", "2018-2026"]
    first = trade[0][0]
    assert first["years"] == pytest.approx((1.6449 + 0.8416) ** 2 / first["sharpe"] ** 2)


def test_attribution_lines_chain_the_runs_and_bootstrap_each_benchmark():
    times = _times(120)
    runs = _runs(times)
    lines = ms.attribution_lines(runs, list(runs["rule"].bills))
    head, *boot = lines
    assert head["chain"] == list(ms.CHAIN)
    assert sum(s["log_gap"] for s in head["steps"]) == pytest.approx(head["total_log_gap"])
    assert head["reset_gross_log_gap"] == pytest.approx(
        mm.log_gap(runs["equal-quarterly-gross"].returns, runs["equal-daily-gross"].returns)
    )
    assert [b["against"] for b in boot] == ["no-cap", "equal-quarterly", "equal-daily", "btc"]


def test_quarter_fill_multiple_and_curve_lines():
    times = _times(30)
    runs, m = _runs(times), _market(times)
    unit = units.load().strategies[ms.UNIT]
    small = ms.variant(unit, cap=1.05, window=3)
    gate, *quarters = ms.quarter_lines(runs, m, small)
    assert gate["experiment"] == "gate" and gate["quarters"] == 2
    assert [q["quarter"] for q in quarters] == ["2016Q4", "2017Q1"]
    assert all(q["experiment"] == "quarter" for q in quarters)
    fills = ms.fill_lines(runs["rule"], m, CAPITAL, last="2016Q4")
    assert [f["quarter"] for f in fills] == ["2016Q4"]
    assert fills[0]["capital"] == CAPITAL and len(fills[0]["held"]) == 4
    mult = ms.multiple_line(m, small, every=7)
    assert mult["window"] == 3 and mult["cap"] == 1.05
    assert mult["BTC-USD"][0][0] == times[2].date().isoformat()
    assert sum(mult["above"]["ETH-USD"].values()) > 0  # ether's closes rise faster
    curves = ms.curve_line(runs)
    assert set(curves) == {"experiment", "rule", "no-cap", "equal-quarterly", "equal-daily",
                           "btc"}  # fmt: skip


def test_quarter_lines_refuse_misaligned_times():
    times = _times(10)
    runs, m = _runs(times), _market(times)
    unit = units.load().strategies[ms.UNIT]
    with pytest.raises(SystemExit):
        ms.quarter_lines(runs, _market(times[1:] + [times[-1] + timedelta(days=1)]), unit)
    assert ms.quarter_lines(runs, m, unit)[0]["experiment"] == "gate"


def test_record_line_keeps_the_verdict_and_counts_the_bad_ticks():
    import json

    recorded = json.loads(ms.RECORD.read_text())
    line = ms.record_line(recorded)
    assert line["verdict"] == recorded["verdict"]
    assert line["periods"] == recorded["periods"]
    assert line["bad_ticks"] == sum(c["name"] == "bad tick" for c in recorded["checks"])
    assert all(c["name"] != "bad tick" for c in line["checks"])
