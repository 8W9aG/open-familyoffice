"""Tests of the measures and helpers of the paper on ``crypto-dollar-falling`` (#2961)."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import dollar_falling_figures as df  # noqa: E402
import dollar_falling_model as fm  # noqa: E402
import dollar_falling_study as ds  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import CAPITAL, Market, Run, Settings  # noqa: E402


def _times(n: int, start: str = "2016-12-30") -> list[datetime]:
    """Generate ``n`` consecutive UTC midnight dates."""
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [first + timedelta(days=i) for i in range(n)]


def test_plan_of_handles_open_and_closed_binary_decisions():
    targets = {"a": {"BTC-USD": 1.0}, "b": {}, "c": {"BTC-USD": 0.5, "ETH-USD": 0.5}}
    listed = {"a": ["BTC-USD"], "b": ["BTC-USD", "ETH-USD"], "c": ["BTC-USD", "ETH-USD"]}
    plan = fm.plan_of(targets, listed)
    assert [row["at"] for row in plan] == ["a", "b", "c"]
    assert plan[0] == {"at": "a", "full": {"BTC-USD": 1.0}, "size": 1.0}
    assert plan[1] == {"at": "b", "full": {"BTC-USD": 0.5, "ETH-USD": 0.5}, "size": 0.0}
    assert plan[2]["size"] == pytest.approx(1.0)
    with pytest.raises(ValueError, match="no listed ticker"):
        fm.plan_of({"a": {}}, {"a": []})


def test_vol_matched_size_scales_by_standard_deviation_ratio():
    full = [0.02, -0.02, 0.04, -0.04]
    rule = [0.01, -0.01, 0.02, -0.02]
    assert fm.vol_matched_size(rule, full) == pytest.approx(0.5)
    assert fm.vol_matched_size([0.04, -0.04, 0.08, -0.08], full) == pytest.approx(1.0)
    with pytest.raises(ValueError, match="at least 2"):
        fm.vol_matched_size([0.01], full)
    with pytest.raises(ValueError, match="zero volatility"):
        fm.vol_matched_size(rule, [0.0, 0.0, 0.0, 0.0])


def test_lo_sharpe_returns_daily_iid_and_lo_annualised():
    rng = np.random.default_rng(42)
    rets = [float(x) for x in rng.normal(0.002, 0.02, 200)]
    bills = [0.0001] * 200
    got = fm.lo_sharpe(rets, bills)
    assert got["iid_sharpe"] == pytest.approx(got["daily_sharpe"] * (365.0**0.5))
    assert got["lo_sharpe"] == pytest.approx(got["daily_sharpe"] * got["eta"])
    assert -1.0 < got["rho1"] < 1.0


def test_flip_quarters_time_in_market_and_window_return():
    assert fm.flip_quarters([True, False, True], ["q1", "q2", "q3"], {"q1": False}) == [
        False,
        False,
        True,
    ]
    assert fm.time_in_market([]) == 0.0
    assert fm.time_in_market([{"A": 0.5}, {}, {"A": 0.0}]) == pytest.approx(1 / 3)
    assert fm.window_return([100.0, 105.0, 110.0], 2) == pytest.approx(0.1)
    assert fm.window_return([100.0, 105.0], 2) is None
    assert fm.window_return([0.0, 105.0], 1) is None


def test_free_bare_and_exposure():
    assert ds.free(VENUES["ibkr-us-stocks"]).fee(100.0, 10.0, False) == 0.0
    m = Market(
        times=_times(2),
        closes={"A": {}},
        dividends={},
        spreads={"A": {"2017-01": 0.01}},
        fees={"A": "coinbase-advanced-us"},
    )
    got = ds.bare(m)
    assert got.spreads == {"A": {}} and got.fees == {}


RUN_NAMES = (*ds.NAMES, "rule-gross", "control-gross", "vol-control-gross", "full-gross")


def _run(times: list[datetime], returns: list[float], size: float = 0.5) -> Run:
    """Create a synthetic Run with constant weights and zero trades."""
    n = len(returns)
    return Run(
        times=tuple(t.isoformat() for t in times[1:]),
        returns=tuple(returns),
        turnover=0.01,
        costs=0.02 * CAPITAL,
        trades=(),
        short=False,
        held=tuple({"BTC-USD": size, "ETH-USD": size} for _ in range(n)),
        bills=tuple([0.0001] * n),
    )


def _runs(times: list[datetime]) -> dict[str, Run]:
    """Synthetic runs for every comparator name read by the line builders."""
    rng = np.random.default_rng(7)
    n = len(times) - 1
    return {k: _run(times, [float(x) for x in rng.normal(0.002, 0.03, n)]) for k in RUN_NAMES}


def test_run_tax_gap_and_summary_lines():
    times = _times(400, "2019-12-01")
    runs = _runs(times)
    bills = list(runs["rule"].bills)
    lines = ds.run_lines(runs, bills, 0.46, 0.69)
    spans = {(x["name"], x["span"]) for x in lines}
    assert ("control", "all") in spans and ("vol-control", "all") in spans
    assert ("rule", "2015-2019") in spans
    ctrl = next(x for x in lines if x["name"] == "control" and x["span"] == "all")
    assert ctrl["target_size"] == pytest.approx(0.46)
    assert "lo_sharpe" in ctrl and "time_in_market" in ctrl

    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    tax_out = ds.tax_lines(runs, bills, settings)
    assert [x["name"] for x in tax_out] == list(ds.TAX_NAMES)
    assert all("daily_sharpe_gap_vs_benchmark" in x for x in tax_out)

    attr_b, attr_btc, *boot = ds.gap_lines(runs, bills)
    assert attr_b["target"] == "benchmark" and attr_btc["target"] == "btc"
    assert sum(s["log_gap"] for s in attr_b["steps"]) == pytest.approx(attr_b["total_log_gap"])
    assert "vol-control" in [b["against"] for b in boot]

    summary = ds.summary_lines(runs, bills)
    assert [x["name"] for x in summary if x["experiment"] == "costs"] == [
        "rule",
        "control",
        "vol-control",
        "full",
    ]
    curves = next(x for x in summary if x["experiment"] == "curves")
    assert set(curves) == {"experiment", *ds.NAMES}
    trade = [x for x in summary if x["experiment"] == "paper_trade"]
    assert any(x["span"] == "rule over vol-control" for x in trade)


def _lab(times: list[datetime]) -> ds.Lab:
    """Synthetic Lab with binary open/closed quarterly decisions."""
    closes = {
        t: {d: 100.0 * k**i for i, d in enumerate(times)}
        for k, t in ((1.01, "BTC-USD"), (0.99, "ETH-USD"))
    }
    m = Market(times=times, closes=closes, dividends={}, spreads={t: {} for t in closes})
    unit = units.load().strategies[ds.UNIT]
    starts = [s for _, s, _ in mm.quarter_starts([t.isoformat() for t in times[:-1]])]
    sizes = [0.0, 1.0, 0.0, 1.0][: len(starts)]
    targets = {
        times[s].isoformat(): ({"BTC-USD": 0.5, "ETH-USD": 0.5} if z > 0 else {})
        for s, z in zip(starts, sizes, strict=True)
    }
    listed = {times[s].isoformat(): ["BTC-USD", "ETH-USD"] for s in starts}
    plan = fm.plan_of(targets, listed)
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    dummy = _run(times, [0.0] * (len(times) - 1))
    bare = ds.Lab(unit, settings, m, dummy, dummy, plan, [0.01, -0.02, 0.03, -0.01], {})
    rule = bare.sized([row["size"] for row in plan])
    full = bare.sized([1.0] * len(plan))
    return ds.Lab(unit, settings, m, rule, full, plan, [0.01, -0.02, 0.03, -0.01], {})


def test_quarter_and_placebo_lines_on_small_lab(monkeypatch):
    times = _times(300, "2019-09-01")
    lab = _lab(times)
    assert lab.rose == [True, False, True, False]
    runs = {k: lab.rule for k in RUN_NAMES}
    runs["full"] = lab.sized([1.0] * 4)
    runs["pre-2321"] = lab.rule
    lines = ds.quarter_lines(lab, runs)
    splits = [x for x in lines if x["experiment"] == "split"]
    assert [x["span"] for x in splits] == ["all", "all-pre-2321", "2015-2019", "2020-2026"]
    quarters = [x for x in lines if x["experiment"] == "quarter"]
    assert [q["rose"] for q in quarters] == [True, False, True, False]
    assert sum(q["days"] for q in quarters) == len(times) - 1
    monkeypatch.setattr(ds, "DRAWS", 3)
    placebo = ds.placebo_line(lab, runs, list(lab.rule.bills))
    assert placebo["draws"] == 3 and len(placebo["values"]) == 3
    assert len(placebo["shifted_values"]) == 3


def test_record_and_family_lines():
    recorded = json.loads(ds.RECORD.read_text())
    line = fm.record_line(recorded)
    assert line["verdict"] == recorded["verdict"]
    assert line["bad_ticks"] == sum(c["name"] == "bad tick" for c in recorded["checks"])
    fam = fm.family_lines(ds.ROOT / "backtests")
    assert [f["strategy"] for f in fam] == list(ds.FAMILY)
    assert all("verdict" in f and "dsr" in f for f in fam)


def test_vintage_detail_and_visible_at():
    est = [
        {"time": "2018-09-20T00:00:00+00:00", "values": {"known": 100.0, "value": 100.0}},
        {"time": "2018-09-21T00:00:00+00:00", "values": {"known": 180.0, "value": 102.5}},
        {"time": "2018-09-21T00:00:00+00:00", "values": {"known": 150.0, "value": 102.0}},
        {"time": "2018-09-24T00:00:00+00:00", "values": {"known": 300.0, "value": 101.0}},
    ]
    vis = ds._visible_at(est, 200.0)
    assert set(vis) == {"2018-09-20T00:00:00+00:00", "2018-09-21T00:00:00+00:00"}
    assert vis["2018-09-21T00:00:00+00:00"] == (180.0, 102.5)
    all_obs = {r["time"]: (r["values"]["known"], r["values"]["value"]) for r in est}
    det = fm.vintage_detail("2018-10-01T00:00:00+00:00", vis, all_obs, 1, 0.02)
    assert det["quarter"] == "2018Q4" and det["return_63"] == pytest.approx(0.02)
    assert len(det["next_observations"]) == 1
    assert det["next_observations"][0]["observed"] == "2018-09-24"


def test_quarters_figure_without_2018q4_omits_callout():
    lines = [
        {
            "experiment": "split",
            "span": "all",
            "n_fell": 1,
            "n_rose": 1,
            "mean_fell": 0.2,
            "mean_rose": -0.1,
            "median_fell": 0.2,
            "median_rose": -0.1,
            "welch_t": 1.0,
            "shift_p": 0.5,
        },
        {
            "experiment": "quarter",
            "quarter": "2020Q1",
            "start": "2020-01-01",
            "rose": False,
            "returns": {"full": 0.2},
        },
        {
            "experiment": "quarter",
            "quarter": "2020Q2",
            "start": "2020-04-01",
            "rose": True,
            "returns": {"full": -0.1},
        },
    ]
    svg = df.quarters(lines)
    assert "<svg" in svg and "2018Q4 (−41%, #2321)" not in svg
