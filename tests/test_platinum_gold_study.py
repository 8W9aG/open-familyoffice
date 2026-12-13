"""Tests of the study behind the paper on ``platinum-cheap-against-gold`` (#2909)."""

from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hyg_ief_checks as checks  # noqa: E402
import platinum_gold_gap as gap  # noqa: E402
import platinum_gold_study as study  # noqa: E402


def _weekdays(first: date, last: date) -> list[date]:
    """Each weekday from ``first`` to ``last``.

    Args:
        first: The first day.
        last: The last day.
    """
    days = (first + timedelta(days=k) for k in range((last - first).days + 1))
    return [d for d in days if d.weekday() < 5]


def _line(day: date, close: float) -> dict:
    """A stored line of one day, with every price at ``close``.

    Args:
        day: The day.
        close: The price.
    """
    values = dict.fromkeys(gap.PRICES, close) | {"Volume": 10.0}
    return {"seen_at": "2026-01-01T00:00:00+00:00", "time": f"{day.isoformat()}T04:00:00+00:00",
            "values": values}  # fmt: skip


def test_day_of_reads_a_lines_day():
    assert gap.day_of({"time": "2008-07-29T04:00:00+00:00"}) == date(2008, 7, 29)


def test_the_geometric_bridge_fills_golds_days_between_the_two_closes():
    hole = (date(2008, 7, 1), date(2008, 7, 4))
    platinum = [_line(date(2008, 6, 30), 90.0), _line(hole[0], 100.0), _line(hole[1], 25.0)]
    gold = [_line(d, 1.0) for d in _weekdays(date(2008, 6, 30), hole[1])]
    out = gap.bridged(platinum, gold, hole)
    assert [gap.day_of(x) for x in out] == _weekdays(date(2008, 6, 30), hole[1])
    closes = [x["values"]["Close"] for x in out]
    # Two days inside the hole, so three equal steps in the log from 100 to 25.
    assert np.allclose(closes, [90.0, 100.0, 100 * 0.25 ** (1 / 3), 100 * 0.25 ** (2 / 3), 25.0])
    new = out[2]
    assert new["values"]["Open"] == new["values"]["Low"] == new["values"]["Close"]
    assert new["values"]["Volume"] == 0.0
    assert new["seen_at"] == platinum[1]["seen_at"]
    assert new["time"] == "2008-07-02T04:00:00+00:00"


def test_the_front_bridge_puts_the_whole_fall_on_the_first_day():
    hole = (date(2008, 7, 1), date(2008, 7, 4))
    platinum = [_line(hole[0], 100.0), _line(hole[1], 25.0)]
    gold = [_line(d, 1.0) for d in _weekdays(hole[0], hole[1])]
    out = gap.bridged(platinum, gold, hole, front=True)
    assert [x["values"]["Close"] for x in out] == [100.0, 25.0, 25.0, 25.0]


@pytest.mark.parametrize("days", [(date(2008, 7, 1), date(2008, 7, 2), date(2008, 7, 4)),
                                  (date(2008, 7, 1),), (date(2008, 7, 4),)])  # fmt: skip
def test_a_bridge_needs_the_hole_and_both_its_ends(days):
    hole = (date(2008, 7, 1), date(2008, 7, 4))
    with pytest.raises(ValueError, match="do not have the hole"):
        gap.bridged([_line(d, 1.0) for d in days], [], hole)


def test_a_decision_is_stale_when_platinums_bar_is_days_older_than_golds():
    platinum = [date(2008, 1, 28), date(2008, 2, 29)]
    gold = [date(2008, 1, 31), date(2008, 2, 4), date(2008, 2, 29)]
    decisions = [date(2008, 1, 2), date(2008, 2, 5), date(2008, 3, 3)]
    out = gap.stale_months(platinum, gold, decisions)
    # January has no bar before it; February's platinum is 7 days older than gold; March is fresh.
    assert out == [{"decision": "2008-02-05", "platinum": "2008-01-28", "gold": "2008-02-04"}]


def test_held_flags_mark_every_day_of_each_spell():
    assert study.held_flags([[1, 2], [4, 4]], 6).tolist() == [0, 1, 1, 0, 1, 0]


def test_month_rows_take_the_position_at_each_months_end():
    days = [date(2020, 1, 30), date(2020, 1, 31), date(2020, 2, 3)]
    rows = study.month_rows(days, np.array([0, 1, 0]), {"x": np.array([0.1, 0.1, -0.5])})
    assert [r["held"] for r in rows] == [1, 0]
    assert math.isclose(rows[0]["x"], 0.21) and math.isclose(rows[1]["x"], -0.5)


def test_signal_line_compares_held_and_out_months_over_bills():
    months = [{"held": 1, "platinum": p, "bills": 0.001} for p in (0.031, 0.011)]
    months += [{"held": 0, "platinum": p, "bills": 0.001} for p in (-0.009, -0.029, 0.001)]
    line = study.signal_line(months, "all")
    assert (line["held"], line["out"]) == (2, 3)
    assert math.isclose(line["mean held"], 0.02) and math.isclose(line["mean out"], -0.04 / 3)
    assert math.isclose(line["difference"], 0.02 + 0.04 / 3)
    error = math.sqrt(np.var([0.03, 0.01], ddof=1) / 2 + np.var([-0.01, -0.03, 0.0], ddof=1) / 3)
    assert math.isclose(line["t"], (0.02 + 0.04 / 3) / error)


def _record() -> dict:
    """A small record of the rule, with a hole in platinum's days in 2008."""
    days = [d for d in _weekdays(date(2004, 1, 5), date(2026, 12, 11))
            if not gap.HOLE[0] < d < gap.HOLE[1]]  # fmt: skip
    n = len(days)
    rng = np.random.default_rng(4)
    plat = rng.normal(0.0002, 0.015, n)
    month = np.array([d.year * 12 + d.month for d in days])
    held = (month % 4 != 0).astype(int)
    edges = np.flatnonzero(np.diff(np.r_[0, held, 0]))
    trades = [[int(a), int(b) - 1] for a, b in zip(edges[::2], edges[1::2], strict=True)]
    bills = np.full(n, 0.0001)
    rule = np.where(held == 1, plat, bills)
    side = {"periods": 1, "sharpe": 0.1, "benchmark sharpe": 0.1, "mean excess": 0.0}
    run = {"sharpe": 0.4, "a year": 0.05, "volatility": 0.2, "max drawdown": -0.3}
    return {
        "run": "2026-12-12T00:00:00+00:00", "periods": n, "verdict": "paper trade",
        "series": [[f"{d.isoformat()}T04:00:00+00:00", r, p]
                   for d, r, p in zip(days, rule, plat, strict=True)],
        "bills": bills.tolist(), "trades": trades,
        "strategy, net": run, "buy and hold": run | {"sharpe": 0.2},
        "metrics": {"dsr": 0.98, "costs": 0.1, "turnover": 0.01, "mean gross exposure": 0.7,
                    "beta, market": 0.2, "in-market excess over benchmark": 0.00001,
                    "exposure null p-value": 0.01},
        "factors": {"FF5 + momentum": {"alpha": [0.07, 0.04], "loadings": {}, "r2": 0.05}},
        "out of sample": {"split": "2019-12-31", "before": side, "after": side | {"sharpe": 0.6}},
        "checks": [{"name": "excess after costs and tax", "passed": True,
                    "reason": "its mean excess over the benchmark is 0.000120 a period"}],
    }  # fmt: skip


def test_results_hold_every_kind_and_both_spans_of_each_test(monkeypatch):
    monkeypatch.setattr(checks, "DRAWS", 20)
    monkeypatch.setattr(checks, "REPLICATES", 20)
    record = _record()
    lines = study.results(record)
    kinds = [x["kind"] for x in lines]
    for kind in ("record", "full", "period", "year", "leave out", "signal", "bootstrap",
                 "timing", "drawdown", "paper trade", "path"):  # fmt: skip
        assert kind in kinds
    assert kinds.index("path") == len(kinds) - sum(k == "path" for k in kinds)
    assert {x["years"] for x in lines if x["kind"] == "leave out"} == set(study.LEAVE_OUT)
    timing = [x for x in lines if x["kind"] == "timing"]
    assert [x["period"] for x in timing] == ["all", "without 2008, 2025 and 2026"]
    assert all("held months" in x and "hyg months" not in x for x in timing)
    # The episodes hold 35 months of the record: August 2008 is in the hole.
    assert timing[1]["months"] == timing[0]["months"] - 35
    years = [x for x in lines if x["kind"] == "year"]
    assert years[0]["year"] == 2004 and years[-1]["year"] == 2026
    assert {x["period"] for x in lines if x["kind"] == "period"} == {p for p, _, _ in study.PERIODS}


def test_paper_trade_years_are_none_for_a_sharpe_ratio_at_or_below_zero():
    days = _weekdays(date(2019, 1, 1), date(2021, 12, 31))
    n = len(days)
    rng = np.random.default_rng(5)
    rule = rng.normal(0.001, 0.01, n)
    series = {"rule": rule, "platinum": rule + 0.002}
    lines = study.risk_lines(series, np.zeros(n), days)
    trades = [x for x in lines if x["kind"] == "paper trade"]
    less = [x for x in trades if x["of"] == "rule less platinum"]
    assert all(x["sharpe"] < 0 and x["years"] is None for x in less)
    over = [x for x in trades if x["of"] == "rule over bills" and x["sharpe"] > 0]
    assert over and all(x["years"] > 0 for x in over)


def test_the_hole_line_measures_the_bar_and_the_months_without_platinum():
    record = _record()
    days = [gap.day_of({"time": row[0]}) for row in record["series"]]
    k = days.index(gap.HOLE[1])
    record["series"][k][2] = -0.4
    gold = _weekdays(date(2004, 1, 5), date(2026, 12, 11))
    line = study.hole_line(record, days, gold)
    assert line["bar"] == -0.4
    assert line["gold days inside"] == sum(gap.HOLE[0] < d < gap.HOLE[1] for d in gold)
    assert "2008-08" in line["months without platinum"]
    assert line["stale decisions"][0]["decision"] == gap.HOLE[1].isoformat()
    in_2008 = [i for i, d in enumerate(days) if d.year == 2008]
    plat = np.array([record["series"][i][2] for i in in_2008])
    assert math.isclose(line["2008"]["platinum"], float(np.prod(1 + plat) - 1))
    plat[in_2008.index(k)] = 0.0
    assert math.isclose(line["2008 without the bar"]["platinum"], float(np.prod(1 + plat) - 1))


def test_a_bridge_line_gives_the_runs_measures_and_its_spells_in_2008():
    record = _record()
    line = study.bridge_line("front", record)
    assert line["run"] == "front" and line["verdict"] == "paper trade"
    assert line["after"] == 0.6 and line["benchmark sharpe"] == 0.2
    assert line["2008 spells"]
    assert all("2008" in (a[:4], b[:4]) for a, b in line["2008 spells"])
