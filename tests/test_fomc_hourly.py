"""Tests of the measures, experiment builders, and figures for ``pre-fomc-drift-hourly`` (#2054)."""

# Reads data: backtests, papers/pre-fomc-drift-hourly

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fomc_hourly_experiments as he  # noqa: E402
import fomc_hourly_figures as hf  # noqa: E402
import fomc_hourly_model as hm  # noqa: E402

from open_familyoffice.evaluation.harness import CAPITAL, Market, Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo("America/New_York")


def test_windows_from_mask_groups_contiguous_runs():
    mask = [False, True, True, False, True, False, True, True, True]
    assert hm.windows_from_mask(mask) == [(1, 3), (4, 5), (6, 9)]
    assert hm.windows_from_mask([False, False]) == []


def test_window_excess_compounds_with_and_without_exit_bar():
    rets = [0.0, 0.01, 0.02, -0.001, 0.0]
    bills = [0.0001] * 5
    gross = hm.window_excess(rets, bills, 1, 3, include_exit=False)
    net = hm.window_excess(rets, bills, 1, 3, include_exit=True)
    assert gross == pytest.approx((1.01 * 1.02 - 1.0) - (1.0001**2 - 1.0))
    assert net == pytest.approx((1.01 * 1.02 * 0.999 - 1.0) - (1.0001**3 - 1.0))


def test_series_stats_handles_empty_singleton_and_series():
    empty = hm.series_stats([])
    assert empty["count"] == 0 and empty["mean"] == 0.0 and empty["t"] == 0.0
    one = hm.series_stats([0.02])
    assert one["count"] == 1 and one["mean"] == 0.02 and one["sd"] == 0.0 and one["t"] == 0.0
    got = hm.series_stats([0.01, 0.03, -0.01, 0.01])
    assert got["count"] == 4 and got["mean"] == pytest.approx(0.01)
    assert got["hit_rate"] == pytest.approx(0.75)
    assert got["sum"] == pytest.approx(0.04)
    sd = math.sqrt((0.0**2 + 0.02**2 + 0.02**2 + 0.0**2) / 3)
    assert got["t"] == pytest.approx(0.01 / (sd / 2.0))


def _hourly_grid(days: int, start: str = "2020-01-06") -> list[datetime]:
    """Synthetic regular-session NY hourly bar grid (09:30 to 15:30 ET) for ``days`` weekdays."""
    d = datetime.fromisoformat(start).replace(tzinfo=NY)
    hours = (9, 10, 11, 12, 13, 14, 15)
    out: list[datetime] = []
    added = 0
    while added < days:
        if d.weekday() < 5:
            out.extend(d.replace(hour=h, minute=30) for h in hours)
            added += 1
        d += timedelta(days=1)
    return out


def test_candidate_windows_finds_complete_five_bar_windows():
    ny = _hourly_grid(4)
    spy = [0.001] * len(ny)
    bills = [0.0001] * len(ny)
    cands = hm.candidate_windows(ny, spy, bills)
    # Day 0 has no prior 15:30 bar, so days 1, 2, 3 each form a complete 5-bar window.
    assert len(cands) == 3
    assert cands[0]["eve"] == pytest.approx(0.0009)
    assert cands[0]["night"] == pytest.approx(0.0009)
    assert cands[0]["morning"] == pytest.approx((1.001**3 - 1.0) - (1.0001**3 - 1.0))
    assert cands[0]["excess"] == pytest.approx((1.001**5 - 1.0) - (1.0001**5 - 1.0))
    # A 09:30..12:30 sequence that crosses a day boundary must be skipped.
    split = [
        datetime(2020, 1, 6, 15, 30, tzinfo=NY),
        datetime(2020, 1, 7, 9, 30, tzinfo=NY),
        datetime(2020, 1, 7, 10, 30, tzinfo=NY),
        datetime(2020, 1, 7, 11, 30, tzinfo=NY),
        datetime(2020, 1, 8, 12, 30, tzinfo=NY),
    ]
    assert hm.candidate_windows(split, [0.0] * 5, [0.0] * 5) == []


def test_random_and_shift_placebos_and_null_summary():
    vals = [0.001 * i for i in range(10)]
    a = hm.random_placebo(vals, 3, reps=25, seed=0)
    assert a == hm.random_placebo(vals, 3, reps=25, seed=0) and len(a) == 25
    assert a != hm.random_placebo(vals, 3, reps=25, seed=1)
    shifted = hm.shift_placebo(vals, [0, 5], shifts=[1, 2])
    assert shifted == pytest.approx([0.0035, 0.0045])
    summ = hm.null_summary(0.004, [0.001, 0.002, 0.004, 0.006])
    assert summ["size"] == 4 and summ["p_value"] == pytest.approx(0.5)


def test_paper_trade_length_and_breakeven_spread():
    got = hm.paper_trade_length(1.0)
    assert got["years"] == pytest.approx(hm.FIXED_NUMERATOR)
    assert got["windows"] == pytest.approx(hm.FIXED_NUMERATOR * 8.0)
    assert hm.paper_trade_length(0.0) == {"years": None, "windows": None}
    assert hm.paper_trade_length(-0.2) == {"years": None, "windows": None}
    assert hm.breakeven_spread(0.0013, 0.00004) == pytest.approx(0.00126)
    assert hm.breakeven_spread(0.0001, 0.0005) == 0.0


def _synthetic_runs() -> tuple[dict[str, Run], list[float], list[datetime]]:
    """Build synthetic hourly runs across three spans with two FOMC windows."""
    ny = (
        _hourly_grid(6, "2000-06-05")
        + _hourly_grid(6, "2012-06-04")
        + _hourly_grid(6, "2022-06-06")
    )
    times = tuple(t.astimezone(UTC).isoformat() for t in ny)
    n = len(ny)
    bills = tuple([0.00005] * n)
    spy_r = [0.0002 + (0.0005 if t.hour == 9 else -0.0005 if t.hour == 15 else 0.0) for t in ny]
    # Mark three 5-bar windows (one per span) starting at index 6, 48, 90 (each is a 15:30 bar).
    starts = [6, 48, 90]
    in_spy = [False] * n
    for s in starts:
        for k in range(s, s + 5):
            in_spy[k] = True
    held = tuple({"SPY": 1.0} if m else {} for m in in_spy)
    gross = tuple(spy_r[i] if in_spy[i] else bills[i] for i in range(n))
    net_list = list(gross)
    for s in starts:
        net_list[s] -= 0.0001
        net_list[s + 5] -= 0.0001
    net_run = Run(
        times=times, returns=tuple(net_list), turnover=0.01, costs=0.001 * CAPITAL,
        trades=((),) * 6, short=False, held=held, bills=bills, financing=0.0,
    )  # fmt: skip
    gross_run = Run(
        times=times, returns=gross, turnover=0.01, costs=0.0,
        trades=((),) * 6, short=False, held=held, bills=bills, financing=0.0,
    )  # fmt: skip
    hold_run = Run(
        times=times, returns=tuple(spy_r), turnover=0.0, costs=0.0,
        trades=((),), short=False, held=tuple({"SPY": 1.0} for _ in range(n)),
        bills=bills, financing=0.0,
    )  # fmt: skip
    return {"rule-net": net_run, "rule-gross": gross_run, "hold": hold_run}, spy_r, ny


def test_spy_bar_returns_include_dividends():
    t0 = datetime(2020, 1, 2, 19, 30, tzinfo=UTC)
    t1 = datetime(2020, 1, 3, 14, 30, tzinfo=UTC)
    t2 = datetime(2020, 1, 3, 15, 30, tzinfo=UTC)
    m = Market(
        times=[t0, t1, t2],
        closes={"SPY": {t0: 100.0, t1: 101.0, t2: 102.0}},
        dividends={"SPY": {t1: 1.0}},
        spreads={}, fees={}, highs={}, lows={}, volumes={}, cash={}, carry={},
        dividend_sources={}, multipliers={}, pay_lags={}, rolls={}, roll_events={},
    )  # fmt: skip
    got = he.spy_bar_returns(m, [t1.isoformat(), t2.isoformat()])
    assert got == pytest.approx([0.02, 102.0 / 101.0 - 1.0])


def test_experiment_builders_run_on_synthetic_hourly_data(monkeypatch):
    runs, spy_r, ny = _synthetic_runs()
    monkeypatch.setattr(he, "REPS", 20)
    r_lines = he.run_lines(runs, 1759.0)
    assert [x["name"] for x in r_lines] == ["rule-net", "rule-gross", "hold", "bills"]
    w_lines = he.window_lines(runs, ny)
    assert w_lines[-1]["experiment"] == "window_days" and w_lines[-1]["count"] == 3
    p_lines = he.part_lines(runs, spy_r, ny)
    assert len(p_lines) == len(he.PART_SPANS) and p_lines[-1]["count"] == 3
    pl_lines = he.placebo_lines(runs, spy_r, ny)
    assert [x["experiment"] for x in pl_lines] == ["placebo", "placebo", "placebo", "placebo_night"]
    c_line = he.cost_line(runs, spy_r, 1759.0)
    assert c_line["trades"] == 6 and c_line["rt_pre_2001"] > 0
    pt_line = he.paper_trade_line(runs, 1759.0)
    assert set(pt_line["spans"]) == {"2000-2026", "2000-2011", "2011-2026", "2021-2026"}
    # A window ending at the very end of the series has no post-statement bars.
    assert he._post_bars(spy_r, list(runs["rule-net"].bills), ny, len(spy_r)) == {}


def test_record_line_reads_committed_family():
    recorded = json.loads(he.RECORD.read_text())
    family = {k: json.loads((ROOT / "backtests" / f"{k}.json").read_text()) for k in he.FAMILY}
    got = he.record_line(recorded, family)
    assert got["verdict"] == "candidate" and got["trials"] == 5
    assert all(c["name"] != "bad tick" for c in got["checks"])
    assert [f["unit"] for f in got["family"]] == list(he.FAMILY)


def test_figures_draw_from_recorded_results():
    path = ROOT / "papers" / he.UNIT / "results.jsonl"
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    for draw in (hf.windows, hf.parts, hf.placebo):
        assert draw(lines).startswith("<svg")
