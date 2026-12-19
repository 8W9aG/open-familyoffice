"""Tests of the study of The Odds API's market average against football-data's (#3594)."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import odds_average_study as study  # noqa: E402

HEADER = "Div,Date,Time,HomeTeam,AwayTeam,PPH,PPD,PPA,AvgH,AvgD,AvgA"
# Two matches at one kick-off. Avg makes a bet on the first's home team, and none on the second.
FIXTURES = "\n".join([
    HEADER,
    "E0,20/12/2026,15:00,Leeds,Everton,2.4,3.5,3.5,2.0,3.5,3.5",
    "E0,20/12/2026,15:00,Fulham,Brentford,4.6,3.5,3.5,5.0,3.5,3.5",
    "E0,20/12/2026,17:30,Wolves,Burnley,2.0,3.5,3.5,,,",  # no Avg: left out
    "SP1,20/12/2026,20:00,Betis,Sevilla,2.0,3.5,3.5,2.0,3.5,3.5",
])  # fmt: skip
KICKOFF = "2026-12-20T15:00:00Z"


def _event(eid, home, away, prices, kickoff=KICKOFF):
    books = [{"key": key, "markets": [{"key": "h2h", "outcomes": [
        {"name": home, "price": h}, {"name": "Draw", "price": 3.5},
        {"name": away, "price": 3.5}]}]} for key, h in prices.items()]  # fmt: skip
    return {"id": eid, "commence_time": kickoff, "home_team": home, "away_team": away,
            "bookmakers": books}  # fmt: skip


EVENTS = [
    # Leeds: the mean of three books, 2.4, sets a bound of 2.73, above WH's 2.5: no bet.
    _event(
        "a",
        "Leeds United",
        "Everton",
        {
            "williamhill": 2.5,
            "ladbrokes_uk": 2.4,
            "betvictor": 2.3,
            "paddypower": 2.4,
            "betfair_ex_uk": 9.0,
        },
    ),  # fmt: skip
    # Fulham: the mean, 2.33, is far below Avg, so the rule bets at WH's 4.0.
    _event(
        "b", "Fulham", "Brentford", {"williamhill": 4.0, "ladbrokes_uk": 1.5, "betvictor": 1.5}
    ),  # fmt: skip
    _event(
        "c",
        "Wolverhampton",
        "Burnley",
        {"williamhill": 2.0, "ladbrokes_uk": 2.0, "betvictor": 2.0},
        "2026-12-20T17:30:00Z",
    ),
    _event("d", "Arsenal", "Chelsea", {"williamhill": 2.0}, "2026-12-20T15:00:00Z"),
]


def test_similar_names_count_a_word_of_the_other_as_the_same():
    assert study.similar("Leeds", "Leeds United") == 1.0
    assert study.similar("Wolves", "Wolverhampton") == pytest.approx(10 / 19)
    assert study.similar("Fulham", "Chelsea") < study.MIN_SIMILAR


def test_pair_needs_the_same_kick_off_and_alike_names_and_uses_an_event_once():
    rows = study.by_division(FIXTURES)["E0"]
    found = study.pair(rows, EVENTS)
    assert [(r["home"], e["id"]) for r, e in found] == [("Leeds", "a"), ("Fulham", "b"),
                                                        ("Wolves", "c")]  # fmt: skip
    assert study.pair(rows[:1], [EVENTS[0], EVENTS[0]])[0][1]["id"] == "a"
    assert study.pair([{**rows[0], "kickoff": None}], EVENTS) == []
    assert study.pair(rows[:1], [EVENTS[3]]) == []  # Arsenal v Chelsea isn't alike


def test_the_fixtures_keep_each_division_and_the_drift_books_prices():
    found = study.by_division(FIXTURES)
    assert set(found) == {"E0", "SP1"}
    assert found["E0"][0]["odds"]["PP.pre.H"] == 2.4
    assert found["E0"][0]["odds"]["Avg.pre.H"] == 2.0


def test_compare_counts_the_bets_kept_and_added_and_the_drift():
    rows = study.by_division(FIXTURES)["E0"]
    cells = study.compare(rows, EVENTS, 3)
    named = cells["named 4"]
    assert named["matches"] == 2  # Wolves has no Avg
    assert (named["bets"], named["same"], named["new"]) == (1, 0, 1)
    assert named["books"] == 3.0
    assert cells["regions"]["books"] == 3.5  # Paddy Power counts; the exchange doesn't
    drift = cells["drift"]
    assert drift["matches"] == 1 and drift["gap"] == 0.0 and drift["bias"] == 0.0
    assert drift["books"] is None
    assert study.compare(rows, EVENTS, 5) == {"drift": drift}  # too few books for any mean


def test_the_gap_and_the_bias_are_in_points_of_implied_probability():
    assert study.implied_gap((2.0, 4.0, 4.0), (2.5, 4.0, 4.0)) == pytest.approx(10 / 3)
    assert study.implied_bias((2.0, 4.0, 4.0), (2.5, 4.0, 4.0)) == pytest.approx(10 / 3)
    assert study.implied_bias((2.5, 4.0, 4.0), (2.0, 4.0, 4.0)) == pytest.approx(-10 / 3)


def test_main_writes_a_line_per_division_and_set_and_totals_them(tmp_path, capsys):
    out = tmp_path / "out.jsonl"
    asked = []

    def pull(division):
        asked.append(division)
        return EVENTS if division == "E0" else []

    text = study.main([], pull, FIXTURES, out)
    assert asked == ["E0", "SP1"]
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert {x["division"] for x in lines} == {"E0"}
    assert [x["set"] for x in lines] == ["named 4", "requested", "regions", "drift"]
    assert "| named 4 | 2 | 3.0 |" in text
    assert "| drift | 1 |  | 0.00 | +0.00 | 0 | 0 | 0 |" in text
    assert "D1: no match in fixtures.csv" in capsys.readouterr().err
    assert study.table([]).count("\n") == 1  # only the header


def test_a_cached_pull_reads_the_day_s_file(tmp_path, monkeypatch):
    monkeypatch.setattr(study, "CACHE", tmp_path)
    path = tmp_path / "2026-12-19" / "E0.json"
    path.parent.mkdir()
    path.write_text(json.dumps(EVENTS[:1]))
    assert study.cached_pull(date(2026, 12, 19))("E0") == EVENTS[:1]


def test_a_cached_pull_asks_once_with_both_regions_and_keeps_the_reply(tmp_path, monkeypatch):
    monkeypatch.setattr(study, "CACHE", tmp_path)
    asked = []
    monkeypatch.setattr(study.odds_api, "request",
                        lambda url, query: asked.append((url, query)) or EVENTS)  # fmt: skip
    pull = study.cached_pull(date(2026, 12, 19))
    assert pull("E0") == EVENTS and pull("E0") == EVENTS
    [(url, query)] = asked
    assert url.endswith("/soccer_epl/odds") and query["regions"] == "uk,eu"
    assert json.loads((tmp_path / "2026-12-19" / "E0.json").read_text()) == EVENTS
