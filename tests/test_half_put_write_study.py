"""Tests of the study behind the paper on the half put-writing portfolio (#4195)."""

# Reads data: backtests/portfolios/options-weekly-put-write-half-fixed-weights-buffer.json
# Reads data: papers/options-weekly-put-write-half-fixed-weights-buffer, units

from __future__ import annotations

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import half_put_write_figures as figures  # noqa: E402
import half_put_write_lab as lab  # noqa: E402
import half_put_write_measures as measures  # noqa: E402
import half_put_write_study as study  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.harness import Market  # noqa: E402

DAYS = 400


def _run(seed: int, mean: float = 0.0005, drag: float = 0.0) -> dict:
    """A made-up run from the claim's first day.

    Args:
        seed: The seed of its returns.
        mean: The mean return of a day.
        drag: The costs of a day.
    """
    times = [(date(2007, 2, 6) + timedelta(days=d)).isoformat() for d in range(DAYS)]
    returns = np.random.default_rng(seed).normal(mean, 0.01, DAYS)
    return {"times": times, "returns": returns, "bills": np.full(DAYS, 1e-4),
            "drags": np.full(DAYS, drag), "fills": 2, "capped": 0,
            "traded": ["2007-01-01", times[5]]}  # fmt: skip


@pytest.fixture(scope="module")
def rows():
    text = (ROOT / "papers" / lab.UNIT / "results.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_steps_are_a_share_of_each_months_mean_price_and_carry_over_a_gap():
    closes = {"2020-01-02": 90.0, "2020-01-03": 110.0, "2020-03-02": 50.0}
    months = dict.fromkeys(("2019-12", "2020-01", "2020-02", "2020-03"), 0.5)
    got = lab.step_spreads(closes, 0.1, months, 3)
    assert got == pytest.approx({"2019-12": 0.0, "2020-01": 0.003, "2020-02": 0.003,
                                 "2020-03": 0.006})  # fmt: skip


def test_a_level_changes_the_futures_spreads_only():
    m = Market([], {}, {}, {"GC": {"2020-01": 0.004}, "IEF": {"2020-01": 0.001}},
               multipliers={"GC": 100.0})  # fmt: skip
    raw = {"GC": {"2020-01-02": 1000.0}}
    half = lab.at_level(m, raw, "50%").spreads
    assert half == {"GC": {"2020-01": 0.002}, "IEF": {"2020-01": 0.001}}
    steps = lab.at_level(m, raw, lab.STEPS3).spreads
    assert steps["GC"]["2020-01"] == pytest.approx(3 * 0.1 / 1000)
    assert steps["IEF"] == m.spreads["IEF"]
    assert lab.at_level(m, raw, lab.RECORDED).spreads == m.spreads


def test_a_book_leaves_out_a_member_with_no_weight():
    got = lab.book({lab.PUT: 1.0, lab.BONDS: 0.0}, None)
    assert [(h.strategy, h.weight) for h in got.holdings] == [(lab.PUT, 1.0)]
    assert got.buffer is None


def test_the_studys_own_book_is_the_registered_portfolio():
    weights, buffer = study.books()[measures.OWN]
    assert lab.book(weights, buffer) == lab.units.load().portfolios[lab.UNIT]


def test_every_curve_book_is_fully_invested():
    for name, (weights, buffer) in study.books().items():
        if name.startswith("curve"):
            assert sum(weights.values()) == pytest.approx(1) and buffer == 0.25


def test_a_replay_refuses_other_days_and_a_far_return():
    run = SimpleNamespace(times=("a", "b"), returns=(0.1, 0.2))
    rec = {"portfolio": "p", "series": [["a", 0.1, 0.0], ["b", 0.2, 0.0]]}
    assert lab.matches(run, rec) == 0
    with pytest.raises(SystemExit, match="a day differs"):
        lab.matches(run, rec | {"series": [["a", 0.1, 0.0], ["b", 0.21, 0.0]]})
    with pytest.raises(SystemExit, match="days differ"):
        lab.matches(run, rec | {"series": [["a", 0.1, 0.0]]})


def test_a_cut_keeps_its_span_and_compounds_its_months():
    run = _run(0)
    returns, bills, ppy = measures.cut(run, ("2007-02-06", "2007-03-01"))
    assert len(returns) == len(bills) == 23 and ppy == pytest.approx(365.25)
    monthly, _, year = measures.cut(run, ("2007-02-06", "2007-03-01"), "monthly")
    assert year == 12 and monthly == pytest.approx([np.prod(1 + returns) - 1])


def test_costs_split_into_fills_and_rolls():
    runs = {(measures.OWN, lab.RECORDED): _run(0, drag=3e-4)}
    free = {(measures.OWN, lab.RECORDED, "all"): _run(0, drag=1e-4),
            (measures.OWN, lab.RECORDED, "futures"): _run(0, drag=1.5e-4),
            (measures.OWN, lab.RECORDED, "NG"): _run(0, drag=2e-4)}  # fmt: skip
    cost, roll = measures.cost_rows(runs, free)
    assert cost["total"] == pytest.approx(3e-4 * 365.25)
    assert cost["fills"] + cost["rolls"] == pytest.approx(cost["total"])
    assert cost["futures_rolls"] == pytest.approx(1.5e-4 * 365.25)
    assert cost["index_rolls"] == pytest.approx(0.5e-4 * 365.25)
    assert cost["trades"] == pytest.approx(365.25 / DAYS)  # the fill before the span is left out
    assert roll["ticker"] == "NG" and roll["cost"] == pytest.approx(1e-4 * 365.25)


def test_the_check_reads_the_hardest_test():
    easy, hard = {"gap": 0.2, "p": 0.01}, {"gap": 0.1, "p": 0.3}
    task = ("gap", measures.OWN, lab.RECORDED, "all 20", "1997-01-01", 0, False)
    got = study.gap_rows({task: {"tests": [easy, hard], "capped": 4},
                          ("book", "x", "y"): {}})  # fmt: skip
    assert len(got) == 1 and got[0]["p"] == 0.3 and got[0]["gap"] == 0.1


def test_every_versus_task_pairs_the_portfolio_with_a_rival_on_the_same_days():
    names = [measures.HALF, lab.PUT, measures.PARENT, "no buffer", "without bonds",
             "without commodities", "without put-writing", measures.OWN]  # fmt: skip
    runs = {(n, level): _run(k) for k, n in enumerate(names) for level in study.BOTH}
    tasks = measures.versus_tasks(runs)
    assert len({t[:4] for t in tasks}) == len(tasks) == 2 * (2 * 7 + 1)
    assert all(len(t[4]) == len(t[5]) == len(t[6]) for t in tasks)


def test_a_hurdle_is_the_correlation_times_the_ratio_of_the_rest(rows):
    got = [r for r in rows if r["kind"] == "hurdle"]
    assert got and all(r["hurdle"] == pytest.approx(r["corr"] * r["rest"]) for r in got)


def test_every_alpha_passes_and_shrinks_at_a_lower_spread(rows):
    got = {r["level"]: r for r in rows if r["kind"] == "alpha"}
    assert set(got) == set(lab.LEVELS) and all(r["picked"] == 1 for r in got.values())
    assert got["none"]["t"] < got[lab.STEPS3]["t"] < got[lab.RECORDED]["t"]


def test_the_wide_count_has_every_trial_of_the_members_families(rows):
    families = measures.searched(units.load().strategies)
    assert set(lab.MEMBERS) < set(families) and "put-write-variance-managed" in families
    wide = [r for r in rows if r["kind"] == "trials" and "families" in r["counted"]]
    assert wide and all(r["trials"] == len(families) + 2 for r in wide)


def test_the_benchmark_row_is_near_the_records_own_benchmark(rows):
    # The rows fill nothing on a bar of volume 0, and the record does since #4191.
    committed = lab.record(lab.UNIT)
    held = np.array([row[2] for row in committed["series"]])
    path = np.cumprod(1 + held)
    fall = float((path / np.maximum.accumulate(path) - 1).min())
    want = {"kind": "span", "book": "all 20", "span": "full", "freq": "daily"}
    want["level"] = lab.RECORDED
    row = next(r for r in rows if want.items() <= r.items())
    assert row["max_drawdown"] == pytest.approx(fall, abs=2e-3)


def test_the_row_without_volume_0_gives_the_records_own_check(rows):
    committed = lab.record(lab.UNIT)
    want = {"kind": "gap", "level": lab.RECORDED, "volume 0 left out": True}
    [row] = [r for r in rows if want.items() <= r.items()]
    reason = next(c["reason"] for c in committed["checks"] if "excess" in c["name"])
    # The row is from before #4243, which moved the record's p-value in its fourth decimal.
    gap, p = re.search(r"by ([\d.]+), one-sided p ([\d.]+)", reason).groups()
    assert (row["gap"], row["p"]) == pytest.approx((float(gap), float(p)), abs=5e-4)


def test_the_recorded_levels_deflated_ratio_is_near_the_records(rows):
    # The level reads volume 0 as no trade, and the record does not since #4191.
    level = next(r for r in rows if r["kind"] == "level" and r["level"] == lab.RECORDED)
    assert level["dsr"] == pytest.approx(lab.record(lab.UNIT)["metrics"]["dsr"], abs=1e-3)


def test_the_verdicts_check_passes_at_the_estimate_and_fails_at_three_steps(rows):
    p = {r["level"]: r["p"] for r in rows if r["kind"] == "level"}
    assert p[lab.RECORDED] < figures.LEVEL < p[lab.STEPS3]


def test_three_steps_are_a_small_share_of_the_estimate(rows):
    assert 0 < figures.steps_share(rows) < 50
