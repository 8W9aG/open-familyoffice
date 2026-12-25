"""Tests of the measures and helpers of the paper on ``vwehx-curve-inversion-exit`` (#2570)."""

# Reads data: backtests/vwehx-curve-inversion-exit.json, papers/vwehx-curve-inversion-exit

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import curve_exit_experiments as xe  # noqa: E402
import curve_exit_figures as xf  # noqa: E402
import curve_exit_model as xm  # noqa: E402
import lending_model as lm  # noqa: E402

from open_familyoffice.evaluation.harness import CAPITAL, Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "papers" / "vwehx-curve-inversion-exit" / "results.jsonl"


def _days(n, start="1983-04-05"):
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [(first + timedelta(days=i)).isoformat() for i in range(n)]


def test_exits_group_runs_in_bills_at_both_ends():
    assert xm.exits([False, True, True, False, False, True, False]) == [(0, 1), (3, 5), (6, 7)]
    assert xm.exits([True, True]) == []
    assert xm.exits([False, False]) == [(0, 2)]


def test_exit_rows_compound_each_exit_and_rebuild_the_wealth_ratio():
    times = _days(8)
    asset = [0.01, -0.02, 0.03, 0.00, -0.05, 0.02, 0.01, -0.01]
    bills = [0.001] * 8
    segs = [(0, 2), (2, 4), (4, 6), (6, 8)]
    states = [True, False, False, True]
    (row,) = xm.exit_rows(times, asset, bills, segs, states)
    fund = (1.03) * (1.0) * (0.95) * (1.02) - 1
    bill = 1.001**4 - 1
    assert (row["first"], row["last"], row["quarters"]) == (times[2][:10], times[5][:10], 2)
    assert row["fund"] == pytest.approx(fund)
    assert row["gain"] == pytest.approx((1 + bill) / (1 + fund) - 1)
    rule = math.prod(1 + r for r in lm.timed(asset, bills, segs, states))
    hold = math.prod(1 + r for r in asset)
    assert rule / hold == pytest.approx(1 + row["gain"])


def test_held_through_fills_one_exit_only():
    states = [False, True, False, False, True]
    assert xm.held_through(states, (2, 4)) == [False, True, True, True, True]


def test_sign_p_is_the_binomial_tail():
    assert xm.sign_p(5, 7) == pytest.approx(29 / 128)
    assert xm.sign_p(0, 4) == 1.0
    assert xm.sign_p(4, 4) == pytest.approx(1 / 16)


def test_trigger_reads_the_window_before_the_exit():
    days = [f"2000-01-0{i}" for i in range(1, 8)]
    values = [0.5, -0.1, 0.0, 0.3, 0.2, -0.4, 0.1]
    got = xm.trigger(days, values, "2000-01-06", 4)
    assert got == {"first": "2000-01-02", "last": "2000-01-03", "days": 2, "lowest": -0.1}
    assert xm.trigger(days, values, "2000-01-06", 2) is None


def test_thin_keeps_the_last_value():
    assert xm.thin(["a", "b", "c", "d"], [1, 2, 3, 4], 2) == [["a", 1], ["c", 3], ["d", 4]]
    assert xm.thin(["a", "b", "c"], [1, 2, 3], 2) == [["a", 1], ["c", 3]]


def _runs(n=800, start="2006-01-02"):
    """Small runs on the same days, with every name that the line builders read."""
    times = tuple(_days(n, start))
    rng = np.random.default_rng(7)
    out = {}
    for name in ("rule-net", "rule-gross", "hold", "late-net", "matched"):
        returns = tuple(float(x) for x in rng.normal(0.0003, 0.004, n))
        held = tuple({"VWEHX": 1.0} if (i // 90) % 3 else {} for i in range(n))
        out[name] = Run(times=times, returns=returns, turnover=0.01, costs=0.01 * CAPITAL,
                        trades=((),) * 3, short=False, held=held,
                        bills=tuple([0.0001] * n))  # fmt: skip
    return out


def test_exit_lines_count_the_exits_and_fill_each_in():
    runs = _runs()
    times = runs["rule-net"].times
    decided = [t[:10] for t in times[::90]]
    decided = [(datetime.fromisoformat(d) - timedelta(days=1)).date().isoformat() for d in decided]
    spread = ([t[:10] for t in times], [(-0.2 if i % 50 == 0 else 1.0) for i in range(len(times))])
    exits, without = xe.exit_lines(runs, decided, spread, 252.0)
    assert exits["count"] == len(exits["rows"]) == len(without["rows"]) == 3
    assert exits["sign_p"] == xm.sign_p(exits["wins"], 3)
    assert all(r["trigger"] is None or r["trigger"]["lowest"] == -0.2 for r in exits["rows"])
    assert all(w["first"] == r["first"] for w, r in zip(without["rows"], exits["rows"],
                                                        strict=True))  # fmt: skip


def test_window_lines_give_recessions_then_spans():
    runs = _runs(16_000, "1983-04-05")  # a day a calendar day, to 2027
    lines = xe.window_lines(runs, 252.0)
    kinds = [x["experiment"] for x in lines]
    assert kinds == ["recession"] * len(xe.RECESSIONS) + ["span"] * len(xe.SPANS)
    span = next(x for x in lines if x["window"] == "2007-2026")
    days = [t[:10] for t in runs["rule-net"].times]
    assert span["rule-net"]["days"] == sum("2007-07-03" <= d <= "2026-12-31" for d in days)


def test_measures_and_record_line():
    run = _runs(300)["hold"]
    got = xe.measures("x", run, 252.0, ticker="HYG")
    assert (got["experiment"], got["name"], got["ticker"], got["trades"]) == ("variant", "x",
                                                                              "HYG", 3)  # fmt: skip
    recorded = json.loads((ROOT / "backtests" / "vwehx-curve-inversion-exit.json").read_text())
    line = xe.record_line(recorded)
    assert line["trials"] == 1 and line["verdict"] == recorded["verdict"]
    assert line["bad_ticks"] + len(line["checks"]) == len(recorded["checks"])


def test_figures_draw_from_the_results():
    lines = [json.loads(x) for x in RESULTS.read_text().splitlines()]
    for draw in (xf.spread, xf.wealth, xf.exits, xf.timing):
        svg = draw(lines)
        assert svg.startswith("<svg") and "</svg>" in svg
    assert "@keyframes" in xf.wealth(lines)


def test_quarter_bars_draw_a_negative_mean_below_zero():
    q = {"in": {"mean": 0.011, "quarters": 3}, "out": {"mean": -0.004, "quarters": 2}}
    fig = xf.Figure(["t"], ["s"], "a")
    panel = xf.Panel(fig, (0, 0, 200, 100), (0, 1), (0, 1))
    xf._quarter_bars(fig, panel, q)
    assert any("-0.40" in m for m in fig.marks)
