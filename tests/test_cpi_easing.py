"""Tests of the measures and figures of the paper on ``vwehx-cpi-easing`` (#2685)."""

# Reads data: backtests/vwehx-cpi-easing.json, papers/vwehx-cpi-easing

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cpi_easing_experiments as ce  # noqa: E402
import cpi_easing_figures as cf  # noqa: E402
import lending_experiments as le  # noqa: E402
from test_lending import _runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _obs(month: str, value: float, known: str) -> dict:
    stamp = datetime.fromisoformat(known).replace(tzinfo=UTC).timestamp()
    return {"time": f"{month}-01T00:00:00+00:00", "values": {"known": stamp, "value": value}}


def test_as_read_keeps_the_latest_vintage_public_by_the_end_of_the_day():
    obs = [_obs("2020-01", 100.0, "2020-02-12"), _obs("2020-01", 101.0, "2020-03-12"),
           _obs("2020-02", 102.0, "2020-03-12"), _obs("2020-03", 103.0, "2020-04-14")]  # fmt: skip
    assert ce.as_read(obs, "2020-02-12") == [100.0]
    assert ce.as_read(obs, "2020-03-11") == [100.0]
    assert ce.as_read(obs, "2020-03-12") == [101.0, 102.0]
    assert ce.as_read(obs, "2020-05-01") == [101.0, 102.0, 103.0]


def test_signal_rows_read_three_and_twelve_months_and_compare_with_the_state():
    months = [f"{2019 + (m // 12)}-{m % 12 + 1:02d}" for m in range(13)]
    # Prices that rise 1% a month for nine months, then stay flat: inflation slows.
    values = [100 * 1.01 ** min(m, 9) for m in range(13)]
    obs = [_obs(mo, v, "2020-01-20") for mo, v in zip(months, values, strict=True)]
    rows = [{"start": "2020-04-02", "held": True}, {"start": "2020-07-02", "held": False}]
    got = ce.signal_rows(obs, rows, ["2020-04-01", "2020-07-01"])
    assert got[0]["three"] == pytest.approx(0.0)
    assert got[0]["twelve"] == pytest.approx(1.01**9 - 1)
    assert got[0]["easing"] is True and got[1]["easing"] is True
    line = ce.signal_line(got)
    assert (line["agree"], line["quarters"]) == (1, 2)


def _row(start: str, held: bool, fund: float, bills: float = 0.01) -> dict:
    return {"start": start, "held": held, "fund": fund, "bills": bills, "excess": fund - bills}


def test_episodes_join_the_runs_in_bills_and_close_the_last_at_the_end():
    rows = [_row("2000-01-03", False, 0.02), _row("2000-04-03", True, 0.05),
            _row("2000-07-03", False, -0.10), _row("2000-10-02", False, 0.0),
            _row("2001-01-02", True, 0.03), _row("2001-04-02", False, 0.04)]  # fmt: skip
    got = ce.episodes(rows, "2001-06-29")
    assert [(e["start"], e["end"], e["quarters"]) for e in got] == [
        ("2000-01-03", "2000-04-03", 1), ("2000-07-03", "2001-01-02", 2),
        ("2001-04-02", "2001-06-29", 1)]  # fmt: skip
    assert got[1]["fund"] == pytest.approx(0.9 * 1.0 - 1)
    assert got[1]["bills"] == pytest.approx(1.01**2 - 1)
    assert got[1]["index"] == 2


def test_episode_line_counts_the_long_and_the_losing_runs():
    rows = [_row(f"20{y:02d}-01-01", False, -0.05) for y in range(4)]
    rows += [_row("2004-01-01", True, 0.0), _row("2005-01-01", False, 0.0)]
    got = ce.episode_line(rows, "2005-12-31")
    assert (got["count"], got["long"], got["long_losing"], got["single"]) == (2, 1, 1, 1)


def test_year_lines_give_each_calendar_year():
    runs = _runs(800)
    got = ce.year_lines(runs)
    assert [g["year"] for g in got] == [1990, 1991, 1992]
    assert all(set(g) == {"experiment", "year", "rule-net", "hold"} for g in got)


def test_record_line_keeps_the_verdict_the_split_and_the_factors():
    record = json.loads(ce.RECORD.read_text())
    got = ce.record_line(record)
    assert got["verdict"] == record["verdict"] and got["trials"] == ce.TRIALS
    assert got["split"] == record["out of sample"]["split"]
    assert got["bad_ticks"] == sum(c["name"] == "bad tick" for c in record["checks"])
    assert all(c["name"] != "bad tick" for c in got["checks"])
    assert got["factors"] == record["factors"]
    bare = {k: v for k, v in record.items() if k != "factors"}
    assert ce.record_line(bare)["factors"] == {}


def test_paper_trade_line_reads_the_rules_ratios():
    lines = [{"name": "rule-net", "excess_sharpe": 0.5, "monthly_sharpe": 0.25}]
    got = ce.paper_trade_line(lines, 252.0)
    assert got["years_half"] == pytest.approx(4 * got["years"])
    assert got["years_monthly"] == pytest.approx(4 * got["years"])


def test_window_lines_take_the_papers_windows():
    runs = _runs(17_000, start="1980-04-02")
    lines = le.window_lines(runs, 252.0, ce.CYCLES, ce.SPANS, ce.LEFT_OUT)
    windows = [x["window"] for x in lines]
    assert windows == [c[0] for c in ce.CYCLES] + [s[0] for s in ce.SPANS] + [
        w[0] for w in ce.LEFT_OUT]  # fmt: skip
    assert lines[-1]["left_out"] == list(ce.SURGE)


def test_figures_draw_from_the_results():
    path = ce.OUT
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    for draw in (cf.wealth, cf.cycles, cf.years, cf.timing):
        assert draw(lines).startswith("<svg")
    assert cf._series(lines)[2][2] == "VWEHX at 48%"


def test_results_rebuild_every_state_of_the_rule():
    lines = [json.loads(x) for x in ce.OUT.read_text().splitlines()]
    signals = next(x for x in lines if x["experiment"] == "signals")
    assert signals["agree"] == signals["quarters"]


def test_lag_lines_refit_the_rule_on_the_fund_at_each_count_of_lags():
    runs = _runs(400)
    got = ce.lag_lines(runs, list(runs["rule-net"].bills), 252.0)
    assert [g["lags"] for g in got] == list(ce.LAGS)
    assert len({round(g["alpha"], 12) for g in got}) == 1
