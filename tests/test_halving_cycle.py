"""Tests of the measures and helpers of the paper on ``btc-halving-cycle`` (#2960)."""

# Reads data: backtests/btc-halving-cycle.json, units

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import halving_cycle_model as hm  # noqa: E402
import halving_cycle_study as hs  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL, Market, Run, Settings  # noqa: E402

HALVINGS = ["2016-07-09T16:46:13+00:00", "2020-05-11T19:23:43+00:00"]


def test_in_window_counts_a_halving_at_the_time_but_not_at_the_window_end():
    times = ["2016-07-09T16:46:13+00:00", "2016-07-09T16:46:12+00:00",
             "2016-07-10T16:46:13+00:00", "2016-07-11T16:46:13+00:00",
             "2020-05-12T00:00:00+00:00"]  # fmt: skip
    assert hm.in_window(times, HALVINGS, 48) == [True, False, True, False, True]
    assert hm.window_sizes([True, False]) == [1.0, 0.0]


def test_last_halving_and_months_since():
    assert hm.last_halving("2016-01-01T00:00:00+00:00", HALVINGS) is None
    assert hm.months_since("2016-01-01T00:00:00+00:00", HALVINGS) is None
    assert hm.last_halving("2020-05-11T19:23:43+00:00", HALVINGS) == HALVINGS[1]
    assert hm.months_since("2016-08-09T00:00:00+00:00", HALVINGS) == 0
    assert hm.months_since("2016-08-10T00:00:00+00:00", HALVINGS) == 1
    assert hm.months_since("2020-05-01T00:00:00+00:00", HALVINGS) == 45


def test_profile_bins_the_months_and_gives_each_mean_and_median():
    rows = hm.profile([0, 1, 5, 6, 13], [0.1, 0.3, 0.2, -0.1, 0.4], 6)
    assert [(r["from"], r["to"], r["months"]) for r in rows] == [(0, 5, 3), (6, 11, 1),
                                                                 (12, 17, 1)]  # fmt: skip
    assert rows[0]["mean"] == pytest.approx(0.2) and rows[0]["median"] == pytest.approx(0.2)
    assert rows[1]["mean"] == pytest.approx(-0.1)


def test_model_handles_empty_and_single_item_inputs():
    assert hm.in_window([], HALVINGS, 48) == []
    assert hm.in_window(["2016-07-10T00:00:00+00:00"], [], 48) == [False]
    assert hm.last_halving("2016-07-10T00:00:00+00:00", []) is None
    assert hm.months_since("2016-07-10T00:00:00+00:00", []) is None
    assert hm.profile([], [], 6) == []
    assert hm.profile([3], [0.25], 6) == [
        {"from": 0, "to": 5, "months": 1, "mean": 0.25, "median": 0.25}
    ]
    assert hm.window_sizes([]) == []
    assert hm.window_sizes([True]) == [1.0]


def _times(n, start):
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [first + timedelta(days=i) for i in range(n)]


def _run(times, returns, size=0.4):
    n = len(returns)
    return Run(times=tuple(t.isoformat() for t in times[1:]), returns=tuple(returns),
               turnover=0.01, costs=0.02 * CAPITAL, trades=(), short=False,
               held=tuple({"BTC-USD": size} for _ in range(n)),
               bills=tuple([0.0001] * n))  # fmt: skip


RUN_NAMES = (*hs.NAMES, "rule-gross", "control-gross")


def _runs(times):
    """Small runs on the same days, with every name that the line builders read."""
    rng = np.random.default_rng(7)
    n = len(times) - 1
    return {k: _run(times, [float(x) for x in rng.normal(0.002, 0.03, n)]) for k in RUN_NAMES}


def test_run_gap_and_summary_lines_measure_each_run():
    times = _times(400, "2019-06-01")
    runs = _runs(times)
    bills = list(runs["rule"].bills)
    lines = hs.run_lines(runs, bills)
    spans = {(x["name"], x["span"]) for x in lines}
    assert ("control", "all") in spans and ("rule", "before") in spans
    assert all("exposure" in x for x in lines if x["span"] == "all")
    after = next(x for x in lines if x["name"] == "rule" and x["span"] == "after")
    assert after["start"] == hs.SOURCE
    assert [b["against"] for b in hs.gap_lines(runs, bills)] == ["control", "inverted", "btc"]
    summary = hs.summary_lines(runs, bills)
    assert [x["name"] for x in summary if x["experiment"] == "costs"] == ["rule", "control"]
    curves = next(x for x in summary if x["experiment"] == "curves")
    assert set(curves) == {"experiment", *hs.NAMES}
    trade = [x for x in summary if x["experiment"] == "paper_trade"]
    assert [x["span"] for x in trade] == ["rule", "rule over control", "rule over btc"]
    for x in trade:
        if x["sharpe"] <= 0:
            assert x["years"] is None
        else:
            assert x["years"] == pytest.approx((1.6449 + 0.8416) ** 2 / x["sharpe"] ** 2,
                                               rel=1e-3)  # fmt: skip


# A made-up halving in October 2019 puts months in and out of the window before the split.
LAB_HALVINGS = sorted([*HALVINGS, "2019-10-15T00:00:00+00:00"])


def _lab(times):
    """A lab on a small market of BTC-USD, with one decision a month."""
    closes = {"BTC-USD": {d: 100.0 * 1.01**i for i, d in enumerate(times)}}
    m = Market(times=times, closes=closes, dividends={}, spreads={"BTC-USD": {}})
    unit = units.load().strategies[hs.UNIT]
    days = [t.isoformat() for t in times[:-1] if t.day == 1]
    sizes = hm.window_sizes(hm.in_window(days, LAB_HALVINGS, 24 * 90))
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    bare = hs.Lab(unit, settings, m, _run(times, [0.0] * (len(times) - 1)), days, sizes,
                  LAB_HALVINGS)  # fmt: skip
    return hs.Lab(unit, settings, m, bare.sized(sizes), days, sizes, LAB_HALVINGS)


def test_month_and_placebo_lines_on_a_small_lab(monkeypatch):
    times = _times(200, "2019-10-01")  # Oct 2019 to Apr 2020, then the halving of May 2020
    times += _times(150, "2020-04-18")[1:]
    times = sorted(set(times))
    lab = _lab(times)
    runs = {k: lab.rule for k in RUN_NAMES}
    runs["btc"] = lab.sized([1.0] * len(lab.days))
    monkeypatch.setattr(hs, "DRAWS", 3)
    lines = hs.month_lines(lab, runs)
    splits = [x for x in lines if x["experiment"] == "split"]
    assert [x["span"] for x in splits] == ["all", "before", "after"]
    months = [x for x in lines if x["experiment"] == "month"]
    assert [m["in_window"] for m in months] == [s > 0 for s in lab.sizes]
    assert sum(m["days"] for m in months) == len(times) - 1
    cycles = [x for x in lines if x["experiment"] == "cycle"]
    assert [c["halving"] for c in cycles] == ["2016-07-09", "2019-10-15", "2020-05-11"]
    assert sum(c["months"] for c in cycles) == len(months)
    profile = next(x for x in lines if x["experiment"] == "profile")
    assert sum(r["months"] for r in profile["rows"]) == len(months)
    bills = list(lab.rule.bills)
    placebo = hs.placebo_line(lab, runs, bills)
    assert placebo["draws"] == 3 and len(placebo["values"]) == 3
    assert len(placebo["shifted_values"]) == len(lab.days) - 1


def test_record_line_keeps_the_verdict_and_counts_the_bad_ticks():
    recorded = json.loads(hs.RECORD.read_text())
    line = hs.record_line(recorded)
    assert line["verdict"] == recorded["verdict"]
    assert line["bad_ticks"] == sum(c["name"] == "bad tick" for c in recorded["checks"])
    assert all(c["name"] != "bad tick" for c in line["checks"])
