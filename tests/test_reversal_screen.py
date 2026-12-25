"""The screen for a reverse that makes money after costs (scripts/reversal_screen.py, #2267)."""

# Reads data: docs/analyses/reversal-screen.jsonl, docs/analyses/reversal-screen.md

import importlib.util
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "reversal_screen", ROOT / "scripts" / "reversal_screen.py"
)
script = importlib.util.module_from_spec(_SPEC)
sys.modules["reversal_screen"] = script  # dataclasses read the module
_SPEC.loader.exec_module(script)

TIMES = [f"2020-01-{day:02d}T00:00:00+00:00" for day in range(1, 31)]


def speed(reason):
    return {"name": script.SPEED, "passed": True, "reason": reason}


def record(name, returns, bills, reason, costs=0.0, verdict="rejected"):
    return {"strategy": name, "verdict": verdict, "run": "2020-02-01T00:00:00+00:00",
            "fingerprint": "f", "checks": [speed(reason)] if reason else [],
            "series": [[TIMES[i], r, 0.0] for i, r in enumerate(returns)],
            "bills": bills, "metrics": {"costs": costs},
            "trades": [[0, len(returns) - 1]]}  # fmt: skip


def test_costs_from_the_share_give_back_the_share():
    net, share = -0.3, 1.6
    costs = script.costs_from_share(share, net)
    assert costs / (net + costs) == pytest.approx(share)


def test_the_check_gives_an_interval_around_the_rounded_share():
    found = script.from_check("a warning (#391): its costs take 1,200% of its Sharpe", -1.1)
    assert found.source == "check"
    assert found.low == pytest.approx(script.costs_from_share(12.005, -1.1))
    assert found.high == pytest.approx(script.costs_from_share(11.995, -1.1))
    assert found.low < 1.2 < found.high


def test_a_small_share_never_gives_negative_costs():
    found = script.from_check("its costs take 0% of its Sharpe ratio before costs", 2.0)
    assert found.low == 0.0
    assert found.high == pytest.approx(script.costs_from_share(0.005, 2.0))


def test_the_check_gives_nothing_when_the_sum_before_costs_isnt_positive():
    reason = "its return before costs isn't positive, so its costs take all of its Sharpe ratio"
    assert script.from_check(reason, -1.0) is None
    assert script.from_check("no share here", -1.0) is None


def test_the_bounds_read_the_highest_wealth_and_the_net_loss():
    found = script.bounds([1.0, -0.5, -0.5], 0.4)  # the wealth goes 2, 1, 0.5
    assert (found.low, found.high, found.source) == (0.2, 0.2, "bounds")


def test_the_bounds_upper_end_is_the_net_loss():
    found = script.bounds([-0.1, -0.2], 0.01)
    assert found.low == pytest.approx(0.01)
    assert found.high == pytest.approx(0.3)


def test_years_spans_first_to_last():
    assert script.years(["2021-01-01T00:00:00+00:00", "2022-01-01T06:00:00+00:00"]) == 1.0


def losing(n=30, edge=-0.01):
    """A position that loses ``edge`` a period before costs, with noise and no bills."""
    return [edge + (0.001 if i % 2 else -0.001) for i in range(n)], [0.0] * n


def test_a_signal_that_loses_before_costs_is_a_candidate():
    returns, bills = losing()
    row = script.screen("x", returns, bills, script.Costs(0.01, 0.01, "check"), 1.0)
    assert row.status == "candidate"
    assert row.gross[0] == pytest.approx(-0.01 + 0.01 / 30)
    assert row.reversed == pytest.approx((0.3 - 0.02, 0.3 - 0.02))
    assert row.t[1] < script.T_LEVEL
    assert row.sharpe > 0


def test_a_loss_from_costs_is_out():
    returns, bills = losing()
    costs = script.Costs(0.3, 0.3, "check")  # the costs take the whole loss
    assert script.screen("x", returns, bills, costs, 1.0).status == "out"


def test_the_bills_count_as_the_position_earning_nothing():
    returns, bills = [0.001] * 30, [0.002] * 30  # earns less than the bills: E < 0
    returns = [r + (0.0001 if i % 2 else -0.0001) for i, r in enumerate(returns)]
    row = script.screen("x", returns, bills, script.Costs(0.0, 0.0, "check"), 1.0)
    assert row.gross[0] == pytest.approx(-0.001)
    assert row.status == "candidate"


def test_an_interval_that_spans_the_line_is_undecided():
    returns, bills = losing()
    row = script.screen("x", returns, bills, script.Costs(0.01, 0.2, "bounds"), 1.0)
    assert row.reversed[0] < 0 < row.reversed[1]
    assert row.status == "undecided"


def test_a_weak_signal_is_out():
    returns, bills = losing(edge=-0.00001)
    assert script.screen("x", returns, bills, script.Costs(0, 0, "check"), 1.0).status == "out"


def test_flat_returns_have_no_t_or_sharpe():
    row = script.screen("x", [0.0] * 3, [0.0] * 3, script.Costs(0, 0, "check"), 1.0)
    assert row.t == (0.0, 0.0)
    assert row.sharpe == 0.0
    assert row.status == "out"


def test_the_reverse_pays_the_costs_twice():
    assert script.reversed_returns([0.01, -0.02], [0.001, 0.001], [0.002, 0.0]) == pytest.approx(
        [0.001 - 0.01 - 0.004, 0.001 + 0.02]
    )


def test_more_trials_deflate_more():
    values = [0.001 + (0.01 if i % 3 else -0.02) for i in range(200)]
    few = script.deflated(values, 2, 0.5, 1.0)
    many = script.deflated(values, 500, 0.5, 1.0)
    assert 0 <= many < few <= 1


def test_only_rejected_price_records_are_screened():
    returns, bills = losing()
    reason = "its costs take 50% of its Sharpe ratio before costs"
    records = [record("a", returns, bills, reason), record("bet", returns, bills, None),
               record("good", returns, bills, reason, verdict="candidate")]  # fmt: skip
    assert [r["strategy"] for r in script.priced(records)] == ["a"]


def test_the_run_deflates_a_candidate_with_cached_drags():
    returns, bills = losing()
    lost = "its return before costs isn't positive, so its costs take all of its Sharpe ratio"
    noise = [0.001 * (i % 5 - 2) for i in range(30)]
    records = [
        record("a", returns, bills, lost, costs=0.01),
        record("b", noise, [0.0] * 30, "its costs take 50% of its Sharpe ratio"),
    ]
    drags = {"a": [0.0005] * 30}
    rows = script.run(records, lambda r: drags.get(r["strategy"]))
    a, b = rows
    assert a.costs == script.Costs(0.015, 0.015, "cache")
    assert a.status == "candidate"
    assert len(a.dsr) == 2 and all(0 <= v <= 1 for v in a.dsr)
    assert a.trades == script.per_trade(returns, bills, drags["a"], [[0, 29]])
    assert b.dsr is None
    assert b.costs.source == "check"


def test_the_run_keeps_the_bounds_without_a_cache():
    returns, bills = losing()
    lost = "its return before costs isn't positive, so its costs take all of its Sharpe ratio"
    rows = script.run([record("a", returns, bills, lost, costs=0.01)], lambda r: None)
    assert rows[0].costs.source == "bounds"
    assert rows[0].dsr is None


def test_a_cache_reads_only_the_records_own_run(tmp_path, monkeypatch):
    from open_familyoffice.phases import simulated

    class Run:
        times = (TIMES[0], TIMES[1], TIMES[2])
        drags = (0.1, 0.2, 0.3)
        returns = (0.0, 0.0, 0.5)

    class Sim:
        run = Run()

    class Found:
        simulated = Sim()
        fingerprint = "f"

    monkeypatch.setattr(simulated, "load", lambda kind, unit, at: Found())
    rec = record("a", [0.0, 0.0], [0.0, 0.0], None)
    assert script.cached_drags(rec) == [0.1, 0.2]
    assert script.cached_drags({**rec, "fingerprint": "other"}) is None
    assert script.cached_drags({**rec, "series": rec["series"][1:]}) == [0.2]
    late = [["2030-01-01T00:00:00+00:00", 0.0, 0.0]]
    assert script.cached_drags({**rec, "series": late}) is None
    moved = [[t, 0.01, 0.0] for t, _, _ in rec["series"]]
    assert script.cached_drags({**rec, "series": moved}) is None
    monkeypatch.setattr(script, "REVISED", 0.5)
    one = [rec["series"][0], [TIMES[1], 0.01, 0.0]]
    assert script.cached_drags({**rec, "series": one}) == [0.1, 0.2]
    monkeypatch.setattr(script, "REVISED", 0.001)
    monkeypatch.setattr(simulated, "load", lambda kind, unit, at: None)
    assert script.cached_drags(rec) is None


def test_main_writes_one_line_a_screened_record(tmp_path, monkeypatch, capsys):
    returns, bills = losing()
    (tmp_path / "a.json").write_text(
        json.dumps(
            record("a", returns, bills, "its costs take 10% of its Sharpe ratio before costs")
        )
    )
    monkeypatch.setattr(script, "RECORDS", tmp_path)
    monkeypatch.setattr(script, "OUT", tmp_path / "out.jsonl")
    monkeypatch.setattr(script, "cached_drags", lambda r: None)
    script.main()
    lines = (tmp_path / "out.jsonl").read_text().splitlines()
    assert [json.loads(line)["id"] for line in lines] == ["a"]
    assert "screened 1 rejected price records" in capsys.readouterr().out
    assert math.isfinite(json.loads(lines[0])["sharpe"])


def test_the_robust_variance_ignores_an_outlier():
    assert script.robust_variance([0.0, 1.0, 2.0, 100.0]) == pytest.approx(1.4826**2)


def test_a_trade_sums_its_periods_before_costs():
    found = script.per_trade([0.01, -0.02, 0.03], [0.0, 0.001, 0.0], [0.001, 0.0, 0.0],
                             [[0, 1], [2, 2]])  # fmt: skip
    assert found[0] == 2
    assert found[1] == pytest.approx(((0.011 - 0.021) + 0.03) / 2)
    assert found[2] == 0.5
    assert script.per_trade([0.0], [0.0], [0.0], []) == (0, 0.0, 0.0)


def test_a_candidate_from_the_check_reads_its_drags_for_the_dsr():
    returns, bills = losing()
    noise = [0.001 * (i % 5 - 2) for i in range(30)]
    reason = "its costs take 1% of its Sharpe ratio before costs"
    records = [record("a", returns, bills, reason), record("b", noise, [0.0] * 30, reason)]
    rows = script.run(records, lambda r: [0.0] * 30 if r["strategy"] == "a" else None)
    assert rows[0].status == "candidate"
    assert rows[0].costs.source == "check"
    assert rows[0].dsr is not None


def test_the_page_names_each_candidate_of_the_committed_screen():
    rows = [json.loads(line) for line in script.OUT.read_text().splitlines()]
    page = (ROOT / "docs" / "analyses" / "reversal-screen.md").read_text()
    candidates = [r["id"] for r in rows if r["status"] == "candidate"]
    assert candidates
    assert all(f"`{name}`" in page for name in candidates)
    assert f"| Screened | {len(rows)} |" in page


def test_a_record_without_the_speed_check_has_no_costs():
    returns, bills = losing()
    assert script.costs_of(record("bet", returns, bills, None), None) is None
