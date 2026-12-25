"""Tests of the study of the credits that ATP's pulls at the start need (#3982)."""

# Reads data: docs/analyses

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import odds_credits_atp_study as study  # noqa: E402

from open_familyoffice.data.markets import football  # noqa: E402

NOON = datetime(2026, 3, 6, 12, 0, tzinfo=UTC)
HOUR = timedelta(hours=1)


def _row(name, at, series=None, season="2026", home="A"):
    return {"division": "ATP", "season": season, "date": NOON.date().isoformat(), "home": home,
            "away": "B", "home_goals": 1, "away_goals": 0, "tournament": name, "odds": {},
            "kickoff": at and at.isoformat(), "series": series}  # fmt: skip


def test_the_starts_are_those_of_the_big_tournaments_with_their_qualifying_rounds():
    rows = [_row("Dubai", NOON, "ATP500"), _row("Dubai", NOON - HOUR),
            _row("Small", NOON, "ATP250"), _row("Dubai", None),
            _row("Dubai", NOON, "ATP500", "2021")]  # fmt: skip
    assert study.starts(rows) == {"2026 Dubai": [NOON - HOUR, NOON]}


def test_a_pull_costs_a_credit_for_each_tournament_that_starts_or_for_each_active_one():
    # Two matches share a start. The other tournament is active and starts three hours later.
    times = {"a": [NOON, NOON], "b": [NOON + 3 * HOUR]}
    # Standing pulls: two days before, then one for each day. Then one hour for each start.
    assert study.credits(times, every=False) == {"2026-03": 1 + 2 + 1 + 1}
    assert study.credits(times, every=True) == {"2026-03": 1 + 2 + 2 + 1}
    assert study.credits({}, every=True) == {}


def test_the_table_gives_the_dearest_month_and_the_months_over_the_plan():
    lines = [{"month": "2026-03", "starting": 100, "all": 200, "total": 501},
             {"month": "2026-04", "starting": 120, "all": 180, "total": None}]  # fmt: skip
    rows = study.table(lines).splitlines()
    assert rows[2:] == [
        "| ATP, the tournaments that start | 2 | 110 | 120 (2026-04) | 0 |",
        "| ATP, every active tournament | 2 | 190 | 200 (2026-03) | 0 |",
        "| the first row, with football and AFL | 1 | 501 | 501 (2026-03) | 1 |",
    ]


def test_main_adds_the_other_strategies_credits_of_the_month(tmp_path):
    football.save(tmp_path, "ATP", [_row("Dubai", NOON, "ATP500")], NOON)
    out = tmp_path / "lines.jsonl"
    text = study.main([str(tmp_path)], out)
    [line] = [json.loads(x) for x in out.read_text().splitlines()]
    assert line["month"] == "2026-03" and line["total"] == line["others"] + line["starting"]
    assert text == study.table([line])


def test_the_committed_lines_fit_the_free_plan_and_the_page_has_their_table():
    lines = [json.loads(x) for x in study.OUT.read_text().splitlines()]
    assert max(x["total"] for x in lines if x["total"]) < study.football_study.FREE
    assert study.table(lines) in study.football_study.OUT.with_suffix(".md").read_text()
