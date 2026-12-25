"""Tests of the measures of the paper on ``kalshi-payrolls-two-year-yield`` (#3171)."""

# Reads data: backtests

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gdp_stock_quarter_measures as gm  # noqa: E402
import payrolls_two_year_measures as pm  # noqa: E402
import payrolls_two_year_study as study  # noqa: E402

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade  # noqa: E402
from open_familyoffice.evaluation.stats.metrics import dsr, psr  # noqa: E402
from open_familyoffice.store.store import Bar  # noqa: E402
from open_familyoffice.strategies.kalshi import kalshi_payrolls_two_year_yield as rule  # noqa: E402

CLOSES = datetime(2025, 3, 7, 13, 30, tzinfo=UTC)  # the report of 7 March 2025
DECIDED = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T100000"


def _contract(trades=(), market=MARKET, closes=CLOSES):
    return Contract(market, "KXPAYROLLS", closes - timedelta(days=30), closes, tuple(trades),
                    None, None)  # fmt: skip


def _params(before, after, lookback=None):
    bars = [Bar("2025-01-31T00:00:00+00:00", {"value": before}),
            Bar("2025-02-28T00:00:00+00:00", {"value": after})]  # fmt: skip
    params = {SIGNALS: {rule.SIGNAL: bars}}
    return params if lookback is None else {**params, "lookback": lookback}


def _pos(*, side=YES, cost=50.0, payout=1.0, move=0.15, closes=CLOSES, market=MARKET,
         decided=DECIDED):  # fmt: skip
    return pm.Position(market, side, decided, closes, 100.0, cost, 0.0, payout, move, 0.5, cost)


def _release(month, year=2025):
    return datetime(year, month, 6, 13, 30, tzinfo=UTC)


def test_noter_keeps_the_rule_orders_and_notes_the_change():
    c = _contract([Trade(DECIDED - timedelta(hours=1), 0.40, 5, True)])
    noter = pm.Noter(rule.step)
    orders, state = noter(DECIDED, [c], _params(4.0, 4.2), "kept")
    assert orders == [Order(MARKET, YES, rule.STAKE)] and state == "kept"
    assert noter.notes[(MARKET, YES, DECIDED)] == pytest.approx(0.2)


def test_noter_reads_the_look_back_of_the_params():
    noter = pm.Noter(lambda *a: ([Order(MARKET, NO, 0.05)], None))
    noter(DECIDED, [], _params(4.0, 3.7, lookback=40))  # no bar is 40 days before the last
    assert noter.notes == {}
    noter(DECIDED, [], _params(4.0, 3.7, lookback=28))
    assert noter.notes[(MARKET, NO, DECIDED)] == pytest.approx(-0.3)


def test_noter_skips_orders_when_the_change_is_unknown():
    noter = pm.Noter(lambda *a: ([Order(MARKET, NO, 0.05)], None))
    assert noter(DECIDED, [], {})[0] == [Order(MARKET, NO, 0.05)]
    assert noter.notes == {}


def test_position_keys_by_the_release_day():
    p = _pos()
    assert p.release == "2025-03-07" and p.quarter == p.release
    assert p.ret == pytest.approx(1.0) and p.profit == pytest.approx(50.0)


def test_as_releases_keeps_every_field():
    old = gm.Position(MARKET, NO, DECIDED, CLOSES, 10.0, 4.6, 0.1, 0.0, -0.2, 0.4, 5.0)
    [new] = pm.as_releases([old])
    assert isinstance(new, pm.Position) and new.release == "2025-03-07"
    assert (new.side, new.quantity, new.cost, new.fees, new.payout, new.move, new.last,
            new.budget) == (NO, 10.0, 4.6, 0.1, 0.0, -0.2, 0.4, 5.0)  # fmt: skip


def test_groups_split_by_side_move_year_and_best_releases():
    march = [_pos(cost=40.0, move=0.12), _pos(cost=40.0, move=0.12)]  # 120 profit
    april = [_pos(side=NO, payout=0.0, move=-0.25, closes=_release(4))]  # -50
    january = [_pos(side=NO, payout=1.0, cost=80.0, move=-0.5, closes=_release(1, 2026))]  # 20
    lines = {x["group"]: x for x in pm.groups([*march, *april, *january, _pos(payout=None)])}
    assert lines["all"]["count"] == 4 and lines["all"]["releases"] == 3
    assert "quarters" not in lines["all"]
    assert lines["bought yes"]["count"] == 2 and lines["bought no"]["count"] == 2
    assert lines["move 0.10 to 0.20"]["count"] == 2
    assert lines["move 0.20 to 0.40"]["count"] == 1
    assert lines["move 0.40 to 10.00"]["count"] == 1
    assert lines["year 2025"]["count"] == 3 and lines["year 2026"]["count"] == 1
    assert lines["without the 1 best releases"]["count"] == 2
    assert lines["without the 1 best releases"]["releases"] == 2
    assert lines["without the 3 best releases"]["count"] == 0


def test_groups_leave_a_position_with_no_move_out_of_the_move_bands():
    lines = {x["group"]: x for x in pm.groups([_pos(move=None)])}
    assert lines["all"]["count"] == 1 and lines["move 0.10 to 0.20"]["count"] == 0


def test_release_rows_and_line_name_the_release():
    rows = pm.release_rows([_pos(cost=40.0), _pos(side=NO, payout=0.0, closes=_release(4))])
    assert [r["release"] for r in rows] == ["2025-03-07", "2025-04-06"]
    assert "quarter" not in rows[0] and rows[0]["profit"] == pytest.approx(60.0)
    line = pm.releases_line(rows)
    assert line["experiment"] == "releases" and line["count"] == 2 and line["made_money"] == 1


def test_position_rows_in_decision_order():
    rows = pm.position_rows([_pos(decided=DECIDED + timedelta(days=1), market="B"),
                             _pos(market="A")])  # fmt: skip
    assert [r["market"] for r in rows] == ["A", "B"]
    assert rows[0]["release"] == "2025-03-07" and rows[0]["move"] == 0.15
    assert rows[0]["profit"] == pytest.approx(50.0) and "quarter" not in rows[0]


def _record(verdict, returns, bills):
    times = [f"2025-01-{d + 1:02d}T00:00:00+00:00" for d in range(len(returns))]
    rows = [[t, r, b] for t, r, b in zip(times, returns, bills, strict=True)]
    return {"verdict": verdict, "series": rows, "bills": list(bills)}


def test_excess_takes_the_bills_from_each_return():
    rec = _record("rejected", [0.03, -0.01], [0.01, 0.01])
    assert pm.excess(rec) == pytest.approx({"2025-01-01T00:00:00+00:00": 0.02,
                                            "2025-01-02T00:00:00+00:00": -0.02})  # fmt: skip


def test_family_line_deflates_over_every_rule_on_the_shared_days():
    bills = [0.001] * 6
    a = [0.004, -0.001, 0.006, 0.0, 0.005, 0.002]
    b = [0.002, 0.0, -0.002, 0.003, 0.001, -0.001]
    c = [-0.001, 0.002, 0.001, -0.002, 0.0, 0.003, 0.5]  # one more day, which isn't shared
    records = {"a": _record("paper trade", a, bills), "b": _record("rejected", b, bills),
               "c": _record("rejected", c, [*bills, 0.001])}  # fmt: skip
    line = pm.family_line("a", records)
    assert line["trials"] == 3 and line["periods"] == 6 and line["selected"] == "a"
    assert [u["unit"] for u in line["units"]] == ["a", "b", "c"]
    assert line["units"][0]["verdict"] == "paper trade"
    ex = [x - 0.001 for x in a]
    assert line["psr"] == pytest.approx(psr(ex))
    assert line["dsr"] == pytest.approx(dsr(ex, 3, line["variance"]))
    assert line["dsr"] < line["psr"]
    assert 1 <= line["independent"] <= 3
    want = (dsr(ex, line["independent"], line["variance"]) if line["independent"] > 1
            else psr(ex))  # fmt: skip
    assert line["dsr_independent"] == pytest.approx(want)


def test_family_line_with_one_independent_trial_gives_the_psr(monkeypatch):
    monkeypatch.setattr(pm, "dsr_trials", lambda rows: 1)
    bills = [0.001] * 4
    records = {"a": _record("paper trade", [0.004, -0.001, 0.006, 0.0], bills),
               "b": _record("rejected", [0.002, 0.0, -0.002, 0.003], bills)}  # fmt: skip
    line = pm.family_line("a", records)
    assert line["independent"] == 1 and line["dsr_independent"] == pytest.approx(line["psr"])


def test_family_reads_the_recorded_runs_of_every_payrolls_rule():
    line = study.family()
    rec = json.loads(study.RECORD.read_text())
    assert line["trials"] == 1 + len(study.OTHERS) and line["selected"] == study.UNIT
    # One trial, so the DSR is the PSR. The record keeps its returns to 7 decimals.
    assert line["psr"] == pytest.approx(rec["metrics"]["dsr"], abs=1e-5)
    assert line["dsr"] < line["dsr_independent"] < line["psr"]
