"""Tests of the measures and helpers of the paper on ``pre-fomc-drift-overlay`` (#1856)."""

# Reads data: backtests, papers/pre-fomc-drift-overlay

from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_model as cm  # noqa: E402
import fomc_overlay_experiments as fe  # noqa: E402
import fomc_overlay_figures as ff  # noqa: E402
import fomc_overlay_model as fm  # noqa: E402

from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL, Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _days(n, start="1994-01-03"):
    first = datetime.fromisoformat(start).replace(tzinfo=UTC)
    return [(first + timedelta(days=i)).isoformat() for i in range(n)]


def test_overlay_adds_the_extra_only_on_marked_days():
    assert fm.overlay([0.1, 0.2, 0.3], [1.0, 2.0, 3.0], [False, True, False]) == [0.1, 2.2, 0.3]


def test_excess_sharpe_is_the_yearly_mean_over_sd_of_the_excess():
    got = fm.excess_sharpe([0.02, 0.04, 0.03], [0.01, 0.01, 0.01], 4.0)
    assert got == pytest.approx(0.02 / 0.01 * 2)


def test_rotate_moves_marks_later_and_wraps():
    mask = [True, False, False, True]
    assert fm.rotate(mask, 1) == [True, True, False, False]
    assert fm.rotate(mask, 0) == mask and fm.rotate(mask, 4) == mask
    assert fm.rotate(mask, -1) == [False, False, True, True]


def _book(n=400, seed=2):
    rng = np.random.default_rng(seed)
    base = [float(x) for x in rng.normal(0.0004, 0.01, n)]
    extra = [float(x) for x in rng.normal(0.0002, 0.01, n)]
    bills = [0.0001] * n
    mask = [i % 37 == 5 for i in range(n)]
    return base, extra, bills, mask


def test_book_sharpe_matches_the_overlay_ratio():
    base, extra, bills, mask = _book()
    book = fm.Book(base, extra, bills, 252.0)
    days = [i for i, m in enumerate(mask) if m]
    want = fm.excess_sharpe(fm.overlay(base, extra, mask), bills, 252.0)
    assert book.sharpe(days) == pytest.approx(want, rel=1e-9)
    assert book.sharpe([]) == pytest.approx(fm.excess_sharpe(base, bills, 252.0), rel=1e-9)


def test_shift_null_matches_rotated_overlays():
    base, extra, bills, mask = _book()
    book = fm.Book(base, extra, bills, 252.0)
    got = fm.shift_null(book, mask, shifts=[1, 3])
    for k, value in zip([1, 3], got, strict=True):
        want = fm.excess_sharpe(fm.overlay(base, extra, fm.rotate(mask, k)), bills, 252.0)
        assert value == pytest.approx(want, rel=1e-9)


def test_random_null_avoids_eves_and_repeats_with_the_seed():
    base, extra, bills, mask = _book()
    book = fm.Book(base, extra, bills, 252.0)
    a = fm.random_null(book, mask, reps=30, seed=4)
    assert a == fm.random_null(book, mask, reps=30, seed=4) and len(a) == 30
    assert a != fm.random_null(book, mask, reps=30, seed=5)
    # With the extra unit worth nothing off the eves, every draw is the base's ratio.
    flat = [e if m else 0.0 for e, m in zip(extra, mask, strict=True)]
    plain = fm.excess_sharpe(base, bills, 252.0)
    drawn = fm.random_null(fm.Book(base, flat, bills, 252.0), mask, reps=10, seed=0)
    assert drawn == pytest.approx([plain] * 10, rel=1e-9)


def test_null_summary_counts_the_null_at_or_above_the_value():
    got = fm.null_summary(3.0, [1.0, 2.0, 3.0, 4.0])
    assert got["size"] == 4 and got["p_value"] == 0.5 and got["mean"] == 2.5


def test_day_stats_split_marked_from_other_days():
    got = fm.day_stats([0.02, 0.04, -0.01, 0.01, 0.0, 0.0], [True, True, False, False, False,
                                                             False])  # fmt: skip
    assert got["eves"]["days"] == 2 and got["eves"]["mean"] == pytest.approx(0.03)
    assert got["eves"]["hit_rate"] == 1.0 and got["others"]["hit_rate"] == 0.25
    sd_e, sd_o = math.sqrt(2e-4), float(np.std([-0.01, 0.01, 0, 0], ddof=1))
    assert got["welch_t"] == pytest.approx(0.03 / math.sqrt(sd_e**2 / 2 + sd_o**2 / 4))
    assert got["t"] == pytest.approx(0.03 / (sd_e / math.sqrt(2)))


def test_inside_and_a_year():
    times = _days(4, "2011-03-30")
    assert fm.inside(times, [1, 2, 3, 4], "2011-03-31", "2011-04-01") == [2, 3]
    assert fm.a_year([0.001, 0.003], 250.0) == pytest.approx(0.5)
    assert fm.a_year([], 250.0) == 0.0


def test_extra_returns_charge_each_calendar_day():
    times = ["2003-09-11T04:00:00", "2003-09-12T04:00:00", "2003-09-15T04:00:00"]
    got = fm.extra_returns(times, [0.01, 0.01, 0.01], [0.001] * 3, 0.036, 360.0)
    assert got == pytest.approx([0.0089, 0.0089, 0.0087])


def _runs(n=12_000, start="1994-01-03"):
    """Small runs on the same days, with every name that the line builders read."""
    times = tuple(_days(n, start))
    rng = np.random.default_rng(5)
    bills = tuple([0.0001] * n)
    held = tuple({"SPY": 1.0, "IVV": 1.0} if t[:10] >= fe.IVV_START and i % 45 == 7
                 else {"SPY": 1.0} for i, t in enumerate(times))  # fmt: skip
    out = {}
    for name in ("rule-net", "rule-gross", "spy1-net", "spy1-gross", "ivv1-gross", "hold"):
        returns = tuple(float(x) for x in rng.normal(0.0003, 0.01, n))
        out[name] = Run(times=times, returns=returns, turnover=0.01, costs=0.01 * CAPITAL,
                        trades=((),) * 3, short=False, held=held, bills=bills,
                        financing=0.02 * CAPITAL)  # fmt: skip
    mask = fe.eves(out["rule-net"])
    gross = fm.overlay(list(out["spy1-gross"].returns), fe.extra_of(out), mask)
    out["rule-gross"] = replace(out["rule-gross"], returns=tuple(gross))
    return out


def test_eves_read_the_extra_unit():
    runs = _runs(3000)
    mask = fe.eves(runs["rule-net"])
    assert sum(mask) == sum(1 for h in runs["rule-net"].held if "IVV" in h) > 0


def test_extra_of_uses_the_venue_spread():
    runs = _runs(3000)
    v = VENUES["ibkr-us-stocks"]
    got = fe.extra_of(runs)
    assert got[1] == pytest.approx(runs["ivv1-gross"].returns[1] - 0.0001
                                   - v.margin_spread / v.days_in_year)  # fmt: skip


def test_run_lines_measure_each_run_and_regress():
    runs = _runs(800)
    lines = fe.run_lines(runs, 252.0)
    assert [x["name"] for x in lines if x["experiment"] == "run"] == [
        "rule-net", "rule-gross", "spy1-net", "hold"]  # fmt: skip
    assert [x["base"] for x in lines if x["experiment"] == "spanning"] == ["hold", "spy1-net"]
    assert lines[0]["financing"] == pytest.approx(0.02)


def test_record_line_keeps_the_family():
    record = json.loads(fe.RECORD.read_text())
    family = {k: json.loads((ROOT / "backtests" / f"{k}.json").read_text()) for k in fe.FAMILY}
    got = fe.record_line(record, family)
    assert got["verdict"] == record["verdict"] and got["trials"] == 4
    assert got["bad_ticks"] == sum(c["name"] == "bad tick" for c in record["checks"])
    assert all(c["name"] != "bad tick" for c in got["checks"])
    assert [f["unit"] for f in got["family"]] == list(fe.FAMILY)


def test_decomposition_parts_add_up():
    runs = _runs()
    lines = fe.decomposition_lines(runs, 252.0)
    assert [x["window"] for x in lines] == [s[0] for s in fe.SPANS]
    for x in lines:
        assert x["eves_a_year"] + x["exposure_a_year"] == pytest.approx(x["excess_a_year"])
    assert lines[0]["eves"] == 0 and lines[1]["eves"] > 0
    assert set(lines[-1]["sharpe"]) == set(fe.NAMES)


def test_eve_lines_give_spans_then_days():
    runs = _runs()
    lines = fe.eve_lines(runs, 252.0)
    assert [x["experiment"] for x in lines] == ["eves"] * len(fe.EVE_SPANS) + ["eve_days"]
    assert lines[0]["spy"]["eves"]["days"] == len(lines[-1]["rows"])
    assert lines[0]["net_sum"] == pytest.approx(sum(r[3] for r in lines[-1]["rows"]), abs=1e-4)
    largest = lines[-1]["largest"]
    assert len(largest) == fe.LARGEST and largest[0][3] == max(r[3] for r in lines[-1]["rows"])


def test_null_lines_rebuild_the_gross_run_or_stop(monkeypatch):
    runs = _runs(8000)
    monkeypatch.setattr(fe, "REPS", 20)
    lines = fe.null_lines(runs, 252.0)
    assert [x["experiment"] for x in lines] == ["null", "null", "neighbours"]
    assert lines[1]["size"] == 20 and set(lines[2]["shifts"]) == {"-1", "1"}
    bad = replace(runs["rule-gross"], returns=tuple(r + 0.01 for r in runs["rule-gross"].returns))
    with pytest.raises(SystemExit, match="rebuilt"):
        fe.null_lines({**runs, "rule-gross": bad}, 252.0)


def test_null_lines_stop_when_the_fast_ratio_disagrees(monkeypatch):
    runs = _runs(8000)
    monkeypatch.setattr(fm.Book, "sharpe", lambda _self, _days: 99.0)
    with pytest.raises(SystemExit, match="fast"):
        fe.null_lines(runs, 252.0)


def test_cost_line_counts_trades_and_financing():
    runs = _runs(300)
    got = fe.cost_line(runs, 252.0)
    assert got["trades"] == 3 and got["financing"] == pytest.approx(0.02)
    want = cm.cost_share(runs["rule-gross"].returns, runs["rule-net"].returns, ann=252.0)
    assert got["sharpe_share"] == want["sharpe_share"]


def test_paper_trade_line_gives_the_edge_by_span():
    runs = _runs()
    lines = fe.run_lines(runs, 252.0)
    got = fe.paper_trade_line(lines, runs, 252.0)
    assert set(got["edge"]) == {"2000-2026", "2000-2011", "2011-2026"}
    for e in got["edge"].values():
        assert e["years"] is None if e["ir"] <= 0 else e["years"] == pytest.approx(
            cm.paper_trade_years(e["ir"]))  # fmt: skip
    edge = [a - b for a, b in zip(runs["rule-net"].returns, runs["spy1-net"].returns,
                                  strict=True)]  # fmt: skip
    neg = replace(
        runs["rule-net"],
        returns=tuple(b - abs(x) for b, x in zip(runs["spy1-net"].returns, edge, strict=True)),
    )
    got = fe.paper_trade_line(lines, {**runs, "rule-net": neg}, 252.0)
    assert all(e["years"] is None for e in got["edge"].values())


def test_curve_line_gives_paths():
    got = fe.curve_line(_runs(200))
    assert set(got) == {"experiment", *fe.NAMES}


def test_figures_draw_from_the_results():
    path = ROOT / "papers" / fe.UNIT / "results.jsonl"
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    for draw in (ff.eves, ff.placebo, ff.periods):
        assert draw(lines).startswith("<svg")
