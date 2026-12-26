"""Tests for pure measures, study helpers and figures of ``crypto-dollar-rising-year`` (#2962)."""

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import dollar_rising_year_figures as df  # noqa: E402
import dollar_rising_year_study as ds  # noqa: E402
import dollar_year_model as ym  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import CAPITAL, Market, Run, Settings  # noqa: E402


def _times(n: int, start: str = "2019-09-01") -> list[datetime]:
    """Generate ``n`` consecutive UTC midnight timestamps."""
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [first + timedelta(days=i) for i in range(n)]


def test_state_of_classifies_all_four_combinations():
    assert ym.state_of(True, True) == "both_fell"
    assert ym.state_of(True, False) == "q_fell_y_rose"
    assert ym.state_of(False, True) == "q_rose_y_fell"
    assert ym.state_of(False, False) == "both_rose"


def test_build_plan_combines_states_and_checks_invariants():
    full = {"a": {"BTC": 0.5}, "b": {"BTC": 0.5, "ETH": 0.5}, "c": {"BTC": 0.5, "ETH": 0.5},
            "d": {"BTC": 0.5, "ETH": 0.5}}  # fmt: skip
    rule = {"a": {"BTC": 1.0}, "b": {"BTC": 0.5, "ETH": 0.5}, "c": {"BTC": 0.5, "ETH": 0.5},
            "d": {}}  # fmt: skip
    parent = {"a": {"BTC": 1.0}, "b": {"BTC": 0.5, "ETH": 0.5}, "c": {}, "d": {}}
    year = {"a": {"BTC": 1.0}, "b": {}, "c": {"BTC": 0.5, "ETH": 0.5}, "d": {}}
    plan = ym.build_plan(full, rule, parent, year)
    assert [r["state"] for r in plan] == [
        "both_fell",
        "q_fell_y_rose",
        "q_rose_y_fell",
        "both_rose",
    ]
    assert [r["both_rose"] for r in plan] == [False, False, False, True]
    assert [r["size"] for r in plan] == [1.0, 1.0, 1.0, 0.0]
    assert plan[0]["full"] == {"BTC": 1.0}
    assert plan[1]["full"] == {"BTC": 0.5, "ETH": 0.5}

    with pytest.raises(ValueError, match="decision times do not match"):
        ym.build_plan(full, {"a": {"BTC": 1.0}}, parent, year)
    with pytest.raises(ValueError, match="holds nothing"):
        ym.build_plan({"a": {}}, {"a": {}}, {"a": {}}, {"a": {}})
    with pytest.raises(ValueError, match="rule disagrees"):
        ym.build_plan({"a": {"BTC": 1.0}}, {"a": {}}, {"a": {"BTC": 1.0}}, {"a": {}})


def test_welch_gap_and_four_state_summary_handle_normal_and_edge_cases():
    got = ym.welch_gap([1.0, 3.0], [0.0, 2.0])
    assert got["gap"] == pytest.approx(1.0)
    assert got["welch_t"] == pytest.approx(1.0 / math.sqrt(2.0 / 2 + 2.0 / 2))
    assert ym.welch_gap([], [1.0]) == {
        "n_a": 0,
        "n_b": 1,
        "mean_a": 0.0,
        "mean_b": 1.0,
        "gap": 0.0,
        "welch_t": 0.0,
    }
    assert ym.welch_gap([1.0], [])["mean_a"] == 1.0
    assert ym.welch_gap([2.0], [1.0])["welch_t"] == 0.0
    assert ym.welch_gap([1.0, 1.0], [0.0, 0.0])["welch_t"] == 0.0

    summary = ym.four_state_summary(
        [0.5, 0.2, -0.1, -0.3, 0.1, -0.2],
        ["both_fell", "q_fell_y_rose", "q_rose_y_fell", "q_rose_y_fell", "both_rose", "both_rose"],
    )
    assert summary["states"]["both_fell"] == {"n": 1, "mean": 0.5, "median": 0.5, "positive": 1}
    assert summary["states"]["q_rose_y_fell"]["n"] == 2
    assert summary["states"]["q_rose_y_fell"]["positive"] == 0
    assert summary["added_vs_exited"]["gap"] == pytest.approx(-0.2 - (-0.05))
    assert summary["added_vs_parent_held"]["gap"] == pytest.approx(-0.2 - 0.35)

    empty = ym.four_state_summary([0.1], ["both_fell"])
    assert empty["states"]["both_rose"] == {"n": 0, "mean": 0.0, "median": 0.0, "positive": 0}


def test_binary_sizes_maps_flags():
    assert ym.binary_sizes([True, False, True]) == [0.0, 1.0, 0.0]
    assert ym.binary_sizes([True, False], held=0.6, out=0.2) == [0.2, 0.6]


RUN_NAMES = (*ds.NAMES, "rule-gross", "control-gross", "full-gross", "parent-gross")


def _run(times: list[datetime], returns: list[float], size: float = 0.5) -> Run:
    """Create a synthetic ``Run`` on ``times``."""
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
    """Build synthetic runs covering every key used by the study line builders."""
    rng = np.random.default_rng(11)
    n = len(times) - 1
    return {k: _run(times, [float(x) for x in rng.normal(0.002, 0.03, n)]) for k in RUN_NAMES}


def test_run_gap_and_summary_lines_cover_all_comparisons():
    times = _times(400, "2019-12-01")
    runs = _runs(times)
    bills = list(runs["rule"].bills)
    lines = ds.run_lines(runs, bills)
    spans = {(x["name"], x["span"]) for x in lines}
    assert ("rule", "all") in spans and ("year-only", "2015-2019") in spans
    assert ("half", "2020-2026") in spans

    head, *boot = ds.gap_lines(runs, bills)
    assert head["chain"] == list(ds.CHAIN)
    assert sum(s["log_gap"] for s in head["steps"]) == pytest.approx(head["total_log_gap"])
    assert [b["against"] for b in boot] == [
        "control",
        "full",
        "parent",
        "half",
        "year-only",
        "inverted",
        "equal-daily",
        "btc",
    ]

    summary = ds.summary_lines(runs, bills)
    assert [x["name"] for x in summary if x["experiment"] == "costs"] == [
        "rule",
        "control",
        "full",
        "parent",
    ]
    curves = next(x for x in summary if x["experiment"] == "curves")
    assert set(curves) == {"experiment", *ds.NAMES}
    trade = [x for x in summary if x["experiment"] == "paper_trade"]
    assert [x["span"] for x in trade] == ["rule", "rule over control", "rule over full"]
    for row in trade:
        if row["sharpe"] <= 0:
            assert row["years"] is None
        else:
            assert row["years"] == pytest.approx((1.6449 + 0.8416) ** 2 / row["sharpe"] ** 2,
                                                 rel=1e-3)  # fmt: skip


def _lab(times: list[datetime]) -> ds.Lab:
    """Construct a small synthetic ``Lab`` with all four quarterly states and two exits."""
    closes = {
        t: {d: 100.0 * k**i for i, d in enumerate(times)}
        for k, t in ((1.01, "BTC-USD"), (0.99, "ETH-USD"))
    }
    m = Market(times=times, closes=closes, dividends={}, spreads={t: {} for t in closes})
    registry = units.load()
    unit = registry.strategies[ds.UNIT]
    starts = [s for _, s, _ in mm.quarter_starts([t.isoformat() for t in times[:-1]])][:5]
    at = [times[s].isoformat() for s in starts]
    full_t = {k: {"BTC-USD": 0.5, "ETH-USD": 0.5} for k in at}
    # Interleave exits across 2019 and 2020 so both period splits contain held and bill quarters.
    rule_t = {
        at[0]: full_t[at[0]],
        at[1]: {},
        at[2]: full_t[at[2]],
        at[3]: full_t[at[3]],
        at[4]: {},
    }
    parent_t = {at[0]: full_t[at[0]], at[1]: {}, at[2]: full_t[at[2]], at[3]: {}, at[4]: {}}
    year_t = {at[0]: full_t[at[0]], at[1]: {}, at[2]: {}, at[3]: full_t[at[3]], at[4]: {}}
    plan = ym.build_plan(full_t, rule_t, parent_t, year_t)
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    bare = ds.Lab(unit, registry, {}, settings, m, _run(times, [0.0] * (len(times) - 1)), plan)
    rule = bare.sized([row["size"] for row in plan])
    return ds.Lab(unit, registry, {}, settings, m, rule, plan)


def test_quarter_and_placebo_lines_on_small_lab(monkeypatch):
    times = _times(420, "2019-06-01")
    lab = _lab(times)
    assert lab.both_rose == [False, True, False, False, True]
    runs = {k: lab.rule for k in RUN_NAMES}
    runs["full"] = lab.sized([1.0] * 5)
    lines = ds.quarter_lines(lab, runs)
    splits = [x for x in lines if x["experiment"] == "split"]
    assert [x["span"] for x in splits] == ["all", "2015-2019", "2020-2026"]
    four = next(x for x in lines if x["experiment"] == "four_states")
    assert four["states"]["both_rose"]["n"] == 2
    assert all(four["states"][s]["n"] == 1 for s in ym.STATES[:3])
    quarters = [x for x in lines if x["experiment"] == "quarter"]
    assert [q["state"] for q in quarters] == [
        "both_fell",
        "both_rose",
        "q_fell_y_rose",
        "q_rose_y_fell",
        "both_rose",
    ]
    monkeypatch.setattr(ds, "DRAWS", 3)
    placebo = ds.placebo_line(lab, runs, list(lab.rule.bills))
    assert placebo["draws"] == 3 and placebo["closed_quarters"] == 2
    assert len(placebo["values"]) == 3 and len(placebo["shifted_values"]) == 4


def test_record_and_family_lines_read_recorded_backtests():
    recorded = json.loads(ds.RECORD.read_text())
    line = ds.record_line(recorded)
    assert line["verdict"] == recorded["verdict"]
    assert line["metrics"]["exposure null p-value"] == recorded["metrics"]["exposure null p-value"]
    assert line["in_market"] == recorded["in_market"]
    fam = ds.family_lines()
    assert [f["strategy"] for f in fam] == list(ds.FAMILY)
    assert all(f["verdict"] in ("paper trade", "candidate", "rejected") for f in fam)


def test_figures_render_valid_svgs_from_recorded_results():
    lines = [json.loads(x) for x in (df.PAPER / "results.jsonl").read_text().splitlines()]
    for path, fn in df.FIGURES.items():
        svg = fn(lines).strip()
        assert svg.startswith("<svg") and svg.endswith("</svg>")
        if path.name == "quarters.svg":
            assert "@keyframes" in svg and "prefers-reduced-motion" in svg
