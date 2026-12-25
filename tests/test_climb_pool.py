"""The climb over every kind of strategy, in the shared pool of sleeves (#3483)."""

# Reads data: units

from __future__ import annotations

import json
import math
import random
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pytest
from click.testing import CliRunner

from open_familyoffice import cli, units
from open_familyoffice.pooling import climb_pool, climb_report, sleeves
from open_familyoffice.pooling.climb_pool import achievable, calendar_of, climb, path, size
from open_familyoffice.pooling.sleeves import Sleeve, from_record

DAYS = [(date(2000, 1, 1) + timedelta(days=k)).isoformat() for k in range(4000)]
RISK = 0.10 / math.sqrt(365.25)  # 10% a year, a day


def _sleeve(mu, sd, every=1, exposure=1.0, seed=0, label="candidate"):
    rng = random.Random(seed)
    days = DAYS[::every]
    return Sleeve(tuple(days), tuple(rng.gauss(mu, sd) for _ in days),
                  (exposure,) * len(days), label)  # fmt: skip


# sleeves


def test_a_record_s_hours_add_up_to_its_days_and_take_the_largest_exposure():
    record = {"verdict": "candidate", "bills": [0.0001, 0.0001, 0.0002],
              "series": [["2025-01-06T14:00:00+00:00", 0.01, 0.0],
                         ["2025-01-06T15:00:00+00:00", -0.002, 0.0],
                         ["2025-01-07T14:00:00+00:00", 0.003, 0.0]],
              "exposures": [0.5, 1.5, 0.0]}  # fmt: skip
    s = from_record(record)
    assert s is not None and s.days == ("2025-01-06", "2025-01-07")
    assert s.excess == pytest.approx((0.0078, 0.0028)) and s.exposures == (1.5, 0.0)
    assert s.label == "candidate"
    no_bills = from_record({k: v for k, v in record.items() if k != "bills"})
    assert no_bills is not None and no_bills.excess == pytest.approx((0.008, 0.003))


def test_a_record_without_exposures_or_a_series_gives_no_sleeve():
    row = [["2025-01-06T00:00:00+00:00", 0.01, 0.0]]
    assert from_record({"series": row}) is None  # before #3483
    assert from_record({"series": row, "exposures": [0.5, 0.5]}) is None  # another length
    assert from_record({"series": [], "exposures": []}) is None


def test_load_reads_each_record_and_names_those_left_out(tmp_path):
    good = {"series": [["2025-01-06T00:00:00+00:00", 0.01, 0.0]], "exposures": [1.0]}
    (tmp_path / "a.json").write_text(json.dumps(good))
    (tmp_path / "b.json").write_text(json.dumps({"series": good["series"]}))
    found, left = sleeves.load(tmp_path, ["a", "b", "c"])
    assert set(found) == {"a"} and left == ["b", "c"]


def test_a_sleeve_must_span_most_of_the_window():
    s = Sleeve(("2020-01-01", "2020-12-31"), (0.0, 0.0), (1, 1), "x")
    assert sleeves.covers(s, "2020-01-01", "2020-12-31")
    assert sleeves.covers(s, "2020-01-01", "2021-01-31")  # 365 of 396 days
    assert not sleeves.covers(s, "2020-01-01", "2021-03-31")  # 365 of 455 days
    assert sleeves.covers(s, "2020-06-01", "2020-06-01")  # a window of no days
    assert sleeves.covers(s, "2020-03-01", "2020-12-31", share=1.0)


def test_since_keeps_the_days_from_a_date_and_the_calendar_joins_the_sleeves():
    s = Sleeve(("2025-01-01", "2025-01-03", "2025-01-05"), (0.1, 0.2, 0.3), (1, 1, 0), "x")
    kept = sleeves.since(s, "2025-01-02")
    assert kept is not None and kept.days == ("2025-01-03", "2025-01-05")
    assert kept.excess == (0.2, 0.3) and kept.exposures == (1, 0)
    assert sleeves.since(s, "2025-01-01") == s
    assert sleeves.since(s, "2025-01-06") is None
    t = Sleeve(("2025-01-02",), (0.5,), (1,), "y")
    days = sleeves.calendar([s, t])
    assert days == ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-05"]
    assert sleeves.on(t, days) == [0.0, 0.5, 0.0, 0.0]


# The calendar and the pool's path


def test_the_calendar_counts_its_days_a_year():
    assert climb_pool.per_year(DAYS[:366]) == pytest.approx(365.25)
    assert climb_pool.per_year(DAYS[:1]) == 1.0
    assert climb_pool.per_year([]) == 1.0


def test_each_sleeve_is_sized_to_the_risk_target_on_its_own_dates():
    assert size([0.01, -0.01], 0.02) == pytest.approx(2.0)
    assert size([0.0, 0.0], 0.02) == 0.0 and size([0.01], 0.02) == 0.0
    late = Sleeve(tuple(DAYS[100:200]), tuple([0.01, -0.01] * 50), (0.5,) * 100, "x")
    flat = Sleeve(tuple(DAYS[:10]), (0.0,) * 10, (1.0,) * 10, "x")
    cal = calendar_of({"late": late, "flat": flat}, DAYS[:300], 0.02)
    # The days before and after its dates don't count; a sleeve with no spread is left out.
    assert cal.sizes == {"late": pytest.approx(2.0)} and set(cal.sleeves) == {"late"}
    assert cal.exposures["late"] == pytest.approx([1.0] * 100)
    assert cal.excess["late"][100] == pytest.approx(0.02)


def test_the_path_of_an_empty_pool_is_flat_and_the_pool_shares_the_cap():
    a = Sleeve(tuple(DAYS[:4]), (0.01, -0.01, 0.01, -0.01), (1.0,) * 4, "x")
    b = Sleeve(tuple(DAYS[:4]), (0.02, -0.02, 0.02, -0.02), (1.0,) * 4, "x")
    cal = calendar_of({"a": a, "b": b}, DAYS[:4], 0.01)
    excess, use = path(cal, [], 1.0)
    assert not excess.any() and not use.any()
    # Sized to 0.01 a day, a asks for 1 and b for 0.5. Of a budget of 1, each gets 2/3.
    one, used = path(cal, ["a", "b"], 1.0)
    assert used == pytest.approx([1.0] * 4) and one == pytest.approx([0.04 / 3, -0.04 / 3] * 2)
    two, used = path(cal, ["a", "b"], 2.0)  # a budget of 2 holds both
    assert used == pytest.approx([1.5] * 4) and two == pytest.approx([0.02, -0.02] * 2)


def test_achievable_scales_to_the_risk_or_the_cap_and_is_0_with_nothing():
    excess = np.array([0.02, 0.0, 0.02, 0.0])  # mean 0.01, spread 0.01
    assert float(achievable(excess, np.full(4, 0.5), 0.02, 10.0)) == pytest.approx(0.02)
    assert float(achievable(excess, np.full(4, 0.5), 0.02, 0.5)) == pytest.approx(0.01)
    assert float(achievable(np.zeros(4), np.zeros(4), 0.02, 1.0)) == 0.0
    rows = achievable(np.array([excess, np.zeros(4)]), np.array([np.ones(4), np.ones(4)]),
                      0.02, 1.0)  # fmt: skip
    assert rows == pytest.approx([0.01, 0.0])


# The climb


def _world():
    return {"good": _sleeve(0.0008, 0.01, seed=1), "bet": _sleeve(0.002, 0.01, 7, 0.05, 2),
            "good2": _sleeve(0.0008, 0.01, seed=3), "noise": _sleeve(0.0, 0.01, seed=4),
            "bad": _sleeve(-0.0005, 0.01, seed=5)}  # fmt: skip


def test_the_climb_adds_the_earning_sleeves_and_stops_before_noise():
    cal = calendar_of(_world(), DAYS, RISK)
    seen = []
    steps = climb(cal, RISK, 1.0, reps=60, tick=seen.append)
    chosen = [s.chosen for s in steps]
    assert set(chosen[:-1]) == {"bet", "good", "good2"} and chosen[-1] is None
    assert seen == steps and steps[1].pool == (chosen[0],)
    assert all(steps[0].low[s] is not None for s in steps[0].scores)
    assert steps[-1].scores["bad"].value < 0


def test_a_start_pool_is_kept_and_a_climb_over_one_sleeve_ends_when_it_joins():
    cal = calendar_of({"good": _sleeve(0.0006, 0.01, seed=1)}, DAYS, RISK)
    steps = climb(cal, RISK, 1.0, reps=30)
    assert [s.chosen for s in steps] == ["good"]
    assert climb(cal, RISK, 1.0, start=["good"], reps=30) == []


def test_the_summary_gives_the_pool_s_figures_a_year():
    cal = calendar_of(_world(), DAYS, RISK)
    one = climb_pool.summary(cal, ["good"], RISK, 1.0)
    own = np.asarray(cal.excess["good"])
    assert one.sharpe == pytest.approx(own.mean() / own.std() * math.sqrt(cal.per_year))
    assert one.excess == pytest.approx(0.10 * one.sharpe, rel=1e-6)  # the risk binds
    assert one.scale == pytest.approx(1.0, rel=0.05) and one.peak == pytest.approx(
        cal.sizes["good"])  # fmt: skip
    none = climb_pool.summary(cal, [], RISK, 1.0)
    assert (none.sharpe, none.excess, none.scale, none.peak) == (0.0, 0.0, 0.0, 0.0)


def test_a_step_scores_each_rise_with_its_error_and_its_5_percent_quantile():
    base = (1.0, np.array([1.0, 1.0, 1.0, 1.0]))
    runs = {("a",): (1.5, np.array([1.1, 1.2, 1.3, 1.8])),
            ("b",): (1.9, np.array([0.5, 2.0, 2.0, 2.0]))}  # fmt: skip
    found, after = climb_pool.step([], ["a", "b"], lambda m: runs[tuple(m)], base)
    rise = np.array([0.1, 0.2, 0.3, 0.8])
    assert found.scores["a"].value == pytest.approx(0.5)
    assert found.scores["a"].se == pytest.approx(rise.std(ddof=1))
    assert found.low["a"] == pytest.approx(np.quantile(rise, 0.05))
    assert found.chosen == "a" and after is runs["a",]  # b's best is higher, but its low isn't
    assert found.pool == ()


def test_every_control_of_the_registry_is_known_by_its_ending():
    strategies = units.load().strategies
    controls = {s for s in strategies if sleeves.is_control(s)}
    said = {s for s, u in strategies.items() if "no skill in the choice" in u.description}
    assert said <= controls and "insider-copy-hashed" in controls


def test_the_same_seed_gives_the_same_report():
    a, b = (climb_report.run("p", _world(), DAYS, 0.10, (1.0,), 20, 3, lambda _line: None)
            for _ in range(2))  # fmt: skip
    assert climb_report.dumps(a) == climb_report.dumps(b)


# The report and the command


def test_the_report_runs_each_cap_and_records_each_candidate_as_a_trial(tmp_path):
    lines = []
    report = climb_report.run("p", _world(), DAYS, 0.10, (1.0, 3.0), 40, 0, lines.append)
    assert [c["cap"] for c in report["climbs"]] == [1.0, 3.0]
    first = report["climbs"][0]
    lead = first["members"][0]
    assert set(first["members"]) == {"bet", "good", "good2"}
    assert first["labels"][lead] == "candidate"
    assert first["steps"][0]["chosen"] == lead and len(first["steps"][0]["best"]) == 5
    assert [s["step"] for s in first["steps"]] == list(range(len(first["steps"])))
    assert any("none adds" in line for line in lines)
    assert any(line.startswith(f"cap 3: step 0: {lead} (candidate)") for line in lines)
    kept = json.loads(climb_report.dumps(report))
    assert "_steps" not in kept and kept["days"] == [DAYS[0], DAYS[-1], len(DAYS)]
    assert (kept["reps"], kept["seed"]) == (40, 0)
    other = climb_report.run("p", _world(), DAYS, 0.10, (1.0,), 40, 7, lines.append)
    assert other["climbs"][0]["steps"][0]["best"] != first["steps"][0]["best"]  # the seed is used
    written = climb_report.record(tmp_path, "p", report, datetime(2026, 12, 18, tzinfo=UTC))
    steps = report["_steps"]
    assert written == sum(len(s.scores) for found in steps.values() for s in found)


def test_the_report_holds_every_figure_under_its_name_and_says_the_pool_s():
    lines = []
    report = climb_report.run("p", _world(), DAYS, 0.10, (1.0,), 40, 0, lines.append)
    assert set(report) == {"pool", "risk", "days", "candidates", "reps", "seed", "climbs",
                           "per_year", "search", "_steps"}  # fmt: skip
    assert (report["pool"], report["risk"], report["candidates"]) == ("p", 0.10, len(_world()))
    (one,) = report["climbs"]
    assert set(one) == {"cap", "members", "sharpe", "excess", "scale", "peak", "mean_use",
                        "search", "sizes", "labels", "steps"}  # fmt: skip
    for k, (row, step) in enumerate(zip(one["steps"], report["_steps"][1.0], strict=True)):
        ranked = sorted(step.scores, key=lambda c: -step.scores[c].value)[:5]
        assert set(row) == {"step", "chosen", "pool", "candidates", "best", "after"}
        assert (row["step"], row["chosen"], row["pool"]) == (k, step.chosen, k)
        assert row["candidates"] == len(step.scores)
        assert row["best"] == [
            {"strategy": c, "label": _world()[c].label, "score": step.scores[c].value,
             "se": step.scores[c].se, "low": step.low[c]} for c in ranked]  # fmt: skip
    assert lines[0] == f"cap 1: climbing over {len(_world())} strategies on {len(DAYS)} days"
    assert lines[-2] == f"cap 1: step {len(one['members'])}: none adds; the pool stops"
    assert lines[-1] == (
        f"cap 1: {len(one['members'])} members, Sharpe {one['sharpe']:.2f}, "
        f"{one['excess']:+.2%} a year over bills at k={one['scale']:.2f}, "
        f"mean capital in use {one['mean_use'] * one['scale']:.2f}")  # fmt: skip


def test_the_command_climbs_from_the_records(tmp_path, monkeypatch):
    world = {"good": _sleeve(0.0006, 0.01, seed=1), "bet": _sleeve(0.002, 0.01, 7, 0.05, 2)}
    for sid, s in world.items():
        rows = [[f"{d}T00:00:00+00:00", x, 0.0] for d, x in zip(s.days, s.excess, strict=True)]
        (tmp_path / f"{sid}.json").write_text(json.dumps(
            {"verdict": "candidate", "series": rows, "exposures": list(s.exposures)}))  # fmt: skip
    (tmp_path / "good-hashed.json").write_text((tmp_path / "good.json").read_text())  # a control
    ids = ("good", "bet", "old", "good-hashed")
    reg = type("R", (), {"strategies": dict.fromkeys(ids)})()
    monkeypatch.setattr(units, "load", lambda *_a: reg)
    monkeypatch.setattr("open_familyoffice.backtests.BACKTESTS", tmp_path)
    monkeypatch.setattr("open_familyoffice.store.pullcache.CACHE", tmp_path / "cache")  # no series
    out = tmp_path / "climb.json"
    result = CliRunner().invoke(cli.main, ["climb-pool", "p", "--cap", "2", "--reps", "30",
                                           "--since", "2001-01-01", "--store", str(tmp_path),
                                           "--out", str(out)])  # fmt: skip
    assert result.exit_code == 0, result.output
    assert result.output.startswith(
        f"2 strategies over 2001-01-01 to {DAYS[-1]}; 0 span too "
        "little of it, 1 have no exposures in their records"
    )
    assert json.loads(out.read_text())["climbs"][0]["cap"] == 2.0
    late = CliRunner().invoke(cli.main, ["climb-pool", "p", "--since", DAYS[-2]])
    assert late.exit_code == 0, late.output  # a window of one day: every sleeve spans it
    after = CliRunner().invoke(cli.main, ["climb-pool", "p", "--since", "2030-01-01"])
    assert after.exit_code == 1 and "no record spans the window from 2030-01-01" in after.output
    monkeypatch.setattr("open_familyoffice.backtests.BACKTESTS", tmp_path / "none")
    empty = CliRunner().invoke(cli.main, ["climb-pool", "p"])
    assert empty.exit_code == 1 and "no record has exposures" in empty.output


def test_one_draw_gives_no_standard_error():
    cal = calendar_of({"good": _sleeve(0.0006, 0.01, seed=1)}, DAYS, RISK)
    steps = climb(cal, RISK, 1.0, reps=1)
    assert steps[0].scores["good"].se is None


def test_a_flat_pool_with_no_capital_scores_0_and_a_low_cap_sets_the_scale():
    assert achievable(np.array([0.01, 0.01]), np.zeros(2), RISK, 1.0) == 0.0
    cal = calendar_of(_world(), DAYS, RISK)
    small = climb_pool.summary(cal, ["good"], RISK, 0.01)
    assert small.peak < 1 and small.scale == pytest.approx(0.01 / small.peak)


def test_a_sleeve_of_one_day_does_not_span_a_window_of_two():
    one = Sleeve(("2000-01-02",), (0.0,), (1.0,), "x")
    assert not sleeves.covers(one, "2000-01-01", "2000-01-02")
