"""Tests of the study of the credits that the tick's odds pulls need (#3598)."""

# Reads data: docs/analyses/odds-api-credits.jsonl, docs/analyses/odds-api-credits.md, units

from __future__ import annotations

import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import odds_credits_study as study  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import betting  # noqa: E402
from open_familyoffice.data.markets import football  # noqa: E402

FRIDAY = datetime(2026, 3, 6, 20, 0, tzinfo=UTC)
DAY = timedelta(hours=24)


def test_a_round_costs_one_quote_and_a_bet_adds_its_close_and_its_score():
    times = {"fri": FRIDAY, "sat": FRIDAY + timedelta(hours=20)}
    assert study.credits(times, set(), DAY) == {("2026-03", "quote"): 1}
    spent = study.credits(times, {"sat"}, DAY)
    # The scores are pulled at the first tick after the kick-off, and a day later with the result.
    assert spent == {("2026-03", "quote"): 1, ("2026-03", "close"): 1, ("2026-03", "scores"): 4}
    assert study.credits({}, set(), DAY) == {}


def test_a_wider_need_starts_more_pulls():
    times = {k: FRIDAY + timedelta(hours=12 * k) for k in range(4)}
    narrow = study.credits(times, set(), DAY)["2026-03", "quote"]
    assert narrow < study.credits(times, set(), 2 * DAY)["2026-03", "quote"]


def test_the_history_costs_four_credits_a_day(monkeypatch):
    monkeypatch.setattr(study.paper, "STANDING", {"AFL": timedelta(hours=6)})
    assert [study.history(m) for m in ("2026-02", "2026-04", "2026-12")] == [112, 120, 124]


def _line(within, month, total):
    return {"within": within, "month": month, "quote": total - 130, "close": 5, "scores": 5,
            "history": 120, "total": total}  # fmt: skip


def test_the_table_leaves_the_break_out_of_the_means_and_counts_months_over_the_plan():
    lines = [_line(24, "2026-03", 200), _line(24, "2026-04", 501), _line(24, "2026-06", 130)]
    rows = study.table([*lines, _line(48, "2026-03", 500)]).splitlines()
    assert rows[2] == "| 24 hours | 220 | 5 | 5 | 120 | 350 | 501 (2026-04) | 1 of 3 |"
    assert rows[3] == "| 48 hours | 370 | 5 | 5 | 120 | 500 | 500 (2026-03) | 0 of 1 |"


def test_kickoffs_are_read_for_each_league_of_both_strategies(tmp_path):
    row = {"division": "P1", "season": "2526", "date": "2026-03-06", "home": "A", "away": "B",
           "home_goals": 1, "away_goals": 0, "kickoff": FRIDAY.isoformat(), "odds": {}}  # fmt: skip
    old = {**row, "date": "2018-03-06", "kickoff": None}  # football-data gave no time then
    football.save(tmp_path, "P1", [row, old], FRIDAY)
    found = study.kickoffs(tmp_path, FRIDAY + DAY)
    assert len(found) == 13 and found["P1"] == {("2026-03-06", "A", "B"): FRIDAY}
    assert found["E0"] == {}


def test_the_bets_are_those_of_the_strategies_backtests(tmp_path, monkeypatch):
    matches = [betting.Match("P1", "2526", date(2026, 3, d), "A", "B", 1, 0, {"PS.pre.H": 2.0})
               for d in (6, 7)]  # fmt: skip
    monkeypatch.setattr(betting, "load_matches", lambda *_: matches)

    def step(history, upcoming, params, state):
        bets = (betting.Bet(0, 1.0, "PS", 2.0),) if upcoming[0].played.day == 7 else ()
        return [betting.Forecast(m.key, (0.5, 0.3, 0.2), bets) for m in upcoming], state

    monkeypatch.setattr(betting, "step_for", lambda s: step)
    assert study.placed(tmp_path, FRIDAY) == {("2026-03-07", "A", "B")}
    monkeypatch.setattr(betting, "step_for", lambda s: None)
    with pytest.raises(ValueError, match="has no step"):
        study.placed(tmp_path, FRIDAY)


def test_main_writes_a_line_for_each_schedule_and_month(tmp_path, monkeypatch):
    monkeypatch.setattr(study, "kickoffs", lambda *_: {"P1": {"a": FRIDAY}, "E0": {"b": FRIDAY}})
    monkeypatch.setattr(study, "placed", lambda *_: {"a"})
    monkeypatch.setattr(study.paper, "STANDING", {"AFL": timedelta(hours=6)})
    out = tmp_path / "lines.jsonl"
    text = study.main([str(tmp_path)], out)
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert [x["within"] for x in lines] == [24, 48]
    assert lines[0] == {"within": 24, "month": "2026-03", "quote": 2, "close": 1, "scores": 4,
                        "history": 124, "total": 131}  # fmt: skip
    assert text == study.table(lines)


def test_the_committed_lines_fit_the_free_plan_and_the_page_has_their_table():
    lines = [json.loads(x) for x in study.OUT.read_text().splitlines()]
    assert max(x["total"] for x in lines if x["within"] == 24) < study.FREE
    assert study.table(lines) in study.OUT.with_suffix(".md").read_text()
    assert set(study.STRATEGIES) <= set(units.load().strategies)
