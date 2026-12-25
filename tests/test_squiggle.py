"""Upcoming AFL matches from Squiggle (#3509).

The fixture is cut from the API's real replies of December 2026. It has the 2026 Grand Final, two
matches of round 1 of 2027, and two of round 17, whose times are not set. The last game is a final
with no teams.
"""

# Reads data: tests/fixtures

import copy
import io
import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from click.testing import CliRunner

from open_familyoffice.betting import betting
from open_familyoffice.data import squiggle
from open_familyoffice.data.markets import afl
from open_familyoffice.data.markets.fetchers import FetchSkipped

REPLY = (Path(__file__).parent / "fixtures/squiggle/games.json").read_bytes()
GAMES = json.loads(REPLY)["games"]
NOW = datetime(2026, 12, 23, tzinfo=UTC)
CLIENT = "afl fixtures contact@example.org"


def _teams(rows):
    return [(r["home"], r["away"]) for r in rows]


def test_upcoming_gives_the_matches_with_teams_and_a_set_time_in_the_shape_of_afl_rows():
    first, second = squiggle.upcoming(GAMES, NOW)
    assert first == {
        "division": "AFL", "season": "2027", "date": "2027-03-17",
        "kickoff": "2027-03-17T08:30:00+00:00", "home": "Sydney", "away": "Geelong",
        "home_goals": None, "away_goals": None, "home_quarters": None, "away_quarters": None,
        "venue": "S.C.G.", "attendance": None, "final": False, "odds": {},
    }  # fmt: skip
    # 17:10 in Perth, UTC+8, though the reply's zone is Melbourne's.
    assert (second["home"], second["kickoff"]) == ("Fremantle", "2027-03-18T09:10:00+00:00")
    page = "".join(
        f"<tr><td>{t}</td><td><tt> 1.1  2.2</tt></td><td>14</td><td>Thu 05-Mar-2026</td></tr>"
        for t in ("Sydney", "Carlton")
    )
    [played] = afl.rows(f"<table border=1>{page}</table>", 2026)
    assert set(first) == set(played)
    match = betting.from_row(first)
    assert (match.played, match.outcome, match.home_shots) == (date(2027, 3, 17), None, None)


def test_a_match_that_has_started_has_no_row():
    start = datetime.fromisoformat("2027-03-17T08:30:00+00:00")
    assert len(squiggle.upcoming(GAMES, start - timedelta(seconds=1))) == 2
    assert _teams(squiggle.upcoming(GAMES, start)) == [("Fremantle", "Western Bulldogs")]
    assert squiggle.upcoming([], NOW) == []


def test_a_round_gets_rows_when_its_times_are_set():
    found = copy.deepcopy(GAMES)
    late = [g for g in found if g["round"] == 17]
    assert len(late) == 2 and len({g["localtime"] for g in late}) == 1
    late[1]["localtime"] = "2027-07-04 15:15:00"
    late[1]["unixtime"] -= 20 * 3600
    rows = squiggle.upcoming(found, NOW)
    # The rows are in the order of the kick-offs, not of the reply.
    assert _teams(rows)[2:] == [(g["hteam"], g["ateam"]) for g in (late[1], late[0])]
    assert rows[2]["date"] == "2027-07-04"


def test_a_final_has_a_row_when_both_its_teams_are_known():
    found = copy.deepcopy(GAMES)
    [final] = [g for g in found if g["hteam"] is None]
    final["hteam"] = "Sydney"
    assert len(squiggle.upcoming(found, NOW)) == 2
    final["ateam"] = "Carlton"
    for kind in (1, final["is_final"]):  # 1 is a final of a type that Squiggle doesn't give
        final["is_final"] = kind
        last = squiggle.upcoming(found, NOW)[-1]
        assert (last["home"], last["away"], last["final"]) == ("Sydney", "Carlton", True)


def test_fetch_names_its_contact_and_caps_the_reply(monkeypatch):
    opened, caps = [], []

    def urlopen(request, timeout):
        opened.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(REPLY)

    real = squiggle.web.read
    monkeypatch.setenv(squiggle.AGENT, CLIENT)
    monkeypatch.setattr(squiggle.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(
        squiggle.web, "read", lambda r, what, cap: caps.append((what, cap)) or real(r, what, cap)
    )
    assert squiggle.fetch(2027) == GAMES
    url = "https://api.squiggle.com.au/?q=games;year=2027;format=json"
    assert opened == [(url, CLIENT, 60)]
    assert caps == [(url, squiggle.MAX_BYTES)]


@pytest.mark.parametrize("value", [None, "", "a client", "a client at@@example.org"])
def test_with_no_contact_there_is_no_request(value, monkeypatch):
    monkeypatch.delenv(squiggle.AGENT, raising=False)
    if value is not None:
        monkeypatch.setenv(squiggle.AGENT, value)
    monkeypatch.setattr(squiggle.urllib.request, "urlopen", lambda *a, **k: pytest.fail("asked"))
    why = "^no contact: set SQUIGGLE_USER_AGENT to '<name> <address>', as Squiggle requires$"
    with pytest.raises(FetchSkipped, match=why):
        squiggle.fetch(2027)


def test_games_keeps_a_reply_for_twelve_hours_for_each_season(tmp_path):
    asked = []

    def get(season):
        asked.append(season)
        return [{"id": len(asked)}]

    assert squiggle.games(tmp_path, 2027, NOW, get) == [{"id": 1}]
    kept = json.loads((tmp_path / "fixtures/AFL-2027.json").read_text())
    assert kept == {"pulled": NOW.isoformat(), "games": [{"id": 1}]}
    almost = NOW + timedelta(hours=12) - timedelta(seconds=1)
    assert squiggle.games(tmp_path, 2027, almost, get) == [{"id": 1}]
    assert squiggle.games(tmp_path, 2026, almost, get) == [{"id": 2}]
    assert squiggle.games(tmp_path, 2027, NOW + timedelta(hours=12), get) == [{"id": 3}]
    assert asked == [2027, 2026, 2027]


def test_the_command_lists_the_upcoming_matches(tmp_path, monkeypatch):
    from open_familyoffice.commands import afl_fixtures

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return NOW

    seen = []
    monkeypatch.setattr(afl_fixtures, "datetime", Clock)
    monkeypatch.setattr(squiggle, "games", lambda *args: seen.append(args) or GAMES)
    args = ["2027", "--store", str(tmp_path)]
    result = CliRunner().invoke(afl_fixtures.command, args)
    assert result.exit_code == 0
    assert result.output == (
        "2027-03-17T08:30:00+00:00 Sydney v Geelong, S.C.G.\n"
        "2027-03-18T09:10:00+00:00 Fremantle v Western Bulldogs, Perth Stadium\n"
        "2 upcoming matches with a set time\n"
    )
    assert seen == [(tmp_path, 2027, NOW)]


def test_the_command_says_which_contact_is_missing(tmp_path, monkeypatch):
    from open_familyoffice.commands import afl_fixtures

    monkeypatch.delenv(squiggle.AGENT, raising=False)
    result = CliRunner().invoke(afl_fixtures.command, ["2027", "--store", str(tmp_path)])
    assert result.exit_code == 1
    assert result.output.startswith("Error: no contact: set SQUIGGLE_USER_AGENT")
    assert list(tmp_path.iterdir()) == []
