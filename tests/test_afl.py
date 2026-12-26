"""Tests for AFL Tables' season pages as match rows (#1504).

The pages here are made up, in AFL Tables' markup: no data from the site is in the repo.
"""

from __future__ import annotations

import io
from datetime import UTC, datetime

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import afl, football

PULLED = datetime(2026, 12, 18, 9, tzinfo=UTC)


def _team(name, quarters, points, details, shade=""):
    scores = " ".join(f"&nbsp;{q}" for q in quarters)
    return (f'<tr{shade}><td width=16%><a href="../teams/x_idx.html">{name}</a></td>'
            f"<td nowrap width=20% align=center><tt>{scores} </tt></td>"
            f"<td width=5% align=center> {points}</td><td>{details}</td></tr>")  # fmt: skip


def _match(home, away, when, venue, crowd="40,012"):
    """One match's table, with the home team first, as AFL Tables gives it."""
    att = f" <b>Att: </b>{crowd}" if crowd else ""
    first = f'{when}{att} <b>Venue:</b> <a href="../venues/v.html">{venue}</a>'
    second = '<b>X</b> won by <b>1 pt </b>[<a href="../stats/games/x.html">Match stats</a>]'
    return ('<table  style="font: 12px Verdana;"  width=100% border=1>'
            + _team(*home, first) + _team(*away, second) + "</table>")  # fmt: skip


BYE = ('<table  style="font: 12px Verdana;"  width=100% border=1><tr><td width=16%>'
       '<a href="../teams/adelaide_idx.html">Adelaide</a></td>'
       "<td colspan=3 width=80%>Bye</td></tr></table>")  # fmt: skip
ROUND = ('<table  style="font: 12px Verdana;" border=2 width=100%><tr><td align=center>'
         "<b>Round 1</td></tr></table>")  # fmt: skip
PAGE = "".join([
    ROUND,
    _match(("Sydney", ["3.3", "4.3", "7.10", "12.14"], 86),
           ("Melbourne", ["1.6", "2.8", "7.8", "9.10"], 64),
           "Thu 07-Mar-2024 7:30 PM (6:30 PM)", "S.C.G."),
    _match(("Fremantle", ["2.1", "5.3", "8.4", "10.6"], 66),
           ("Kangaroos", ["1.1", "2.2", "3.3", "4.4"], 28),
           "Sun 17-Mar-2024 3:50 PM (5:50 PM)", "Perth Stadium"),
    _match(("Essendon", ["6.1", "7.6", "9.11", "12.13"], 85),
           ("Collingwood", ["2.6", "6.11", "9.12", "12.13"], 85),
           "Thu 25-Apr-2024 3:20 PM", "M.C.G.", crowd=""),
    BYE,
    _match(("Carlton", ["1.0", "2.0", "3.0", "4.0"], 24),
           ("Richmond", ["1.0", "1.0", "1.0", "1.0"], 6),
           "Sat 06-Apr-2024 7:40 PM (7:10 PM)", "Nowhere Oval"),
    _match(("Geelong", ["1.0", "2.0", "3.0", "4.0"], 24),
           ("Hawthorn", ["1.0", "1.0", "1.0", "1.0"], 6),
           "Sat 13-Apr-2024 1:45 PM", "Somewhere Else"),
    _match(("St Kilda", ["1.0", "2.0", "3.0", "4.0"], 24),
           ("Adelaide", ["1.0", "1.0", "1.0", "1.0"], 6),
           "Sat 20-Apr-2024", "M.C.G."),
    '<a name="fin"></a>',
    _match(("Sydney", ["3.1", "4.3", "5.4", "9.6", "10.6"], 66),
           ("Brisbane Lions", ["4.3", "11.7", "16.11", "9.6", "9.8"], 62),
           "Sat 28-Sep-2024 2:30 PM", "M.C.G.", crowd="100,013"),
])  # fmt: skip


def test_rows_give_each_match_with_its_quarters_points_venue_and_crowd():
    found = afl.rows(PAGE, 2024)
    assert len(found) == 7  # the bye is not a match
    first = found[0]
    assert first == {
        "division": "AFL", "season": "2024", "date": "2024-03-07",
        "kickoff": "2024-03-07T08:30:00+00:00", "home": "Sydney", "away": "Melbourne",
        "home_goals": 86, "away_goals": 64,
        "home_quarters": [[3, 3], [4, 3], [7, 10], [12, 14]],
        "away_quarters": [[1, 6], [2, 8], [7, 8], [9, 10]],
        "venue": "S.C.G.", "attendance": 40012, "final": False, "odds": {},
    }  # fmt: skip


def test_the_venue_s_zone_gives_utc_with_its_daylight_saving():
    found = {(r["home"]): r for r in afl.rows(PAGE, 2024)}
    assert found["Fremantle"]["kickoff"] == "2024-03-17T07:50:00+00:00"  # Perth, UTC+8
    assert found["Essendon"]["kickoff"] == "2024-04-25T05:20:00+00:00"  # Melbourne, AEST
    assert found["Sydney"]["kickoff"] == "2024-09-28T04:30:00+00:00"  # Melbourne, AEST
    assert afl.rows(PAGE, 2024)[0]["kickoff"] == "2024-03-07T08:30:00+00:00"  # Sydney, AEDT


def test_an_unknown_venue_takes_the_page_s_aest_time():
    found = {(r["home"]): r for r in afl.rows(PAGE, 2024)}
    assert found["Carlton"]["kickoff"] == "2024-04-06T09:10:00+00:00"  # 7:10 PM in brackets
    assert found["Geelong"]["kickoff"] == "2024-04-13T03:45:00+00:00"  # no brackets: local


def test_a_match_with_no_time_keeps_its_date_only():
    found = {(r["home"]): r for r in afl.rows(PAGE, 2024)}
    assert found["St Kilda"]["kickoff"] is None
    assert found["St Kilda"]["date"] == "2024-04-20"


def test_a_drawn_match_a_renamed_club_a_missing_crowd_and_a_final():
    found = afl.rows(PAGE, 2024)
    drawn = found[2]
    assert drawn["home_goals"] == drawn["away_goals"] == 85
    assert drawn["attendance"] is None
    assert found[1]["away"] == "North Melbourne"  # "Kangaroos" on the page
    assert [r["final"] for r in found] == [False] * 6 + [True]
    assert len(found[-1]["home_quarters"]) == 5  # extra time


def test_a_page_with_no_finals_has_none():
    assert not any(r["final"] for r in afl.rows(PAGE.replace('<a name="fin">', ""), 2024))


def test_a_match_with_no_date_is_refused():
    page = _match(("A", ["1.0"], 6), ("B", ["0.0"], 0), "Sat 2024 2:30 PM", "M.C.G.")
    with pytest.raises(ValueError, match="^2024: A v B has no date in "):
        afl.rows(page, 2024)


def test_a_line_with_no_points_is_not_a_match():
    page = _match(("A", ["1.0"], "?"), ("B", ["0.0"], 0), "Sat 06-Apr-2024 2:30 PM", "M.C.G.")
    assert afl.rows(page, 2024) == []


def test_a_match_with_no_venue_has_an_empty_one_and_takes_aest():
    page = _match(("A", ["1.0"], 6), ("B", ["0.0"], 0), "Sat 06-Apr-2024 2:30 PM", "M.C.G.")
    page = page.replace("<b>Venue:</b>", "")
    row = afl.rows(page, 2024)[0]
    assert row["venue"] == "" and row["kickoff"] == "2024-04-06T04:30:00+00:00"


def test_rows_keep_in_the_football_store_and_replay_reads_the_winner(tmp_path):
    found = afl.rows(PAGE, 2024)
    assert football.save(tmp_path, afl.DIVISION, found, PULLED) == 7
    assert football.save(tmp_path, afl.DIVISION, found, PULLED) == 0
    matches = betting.load_matches(tmp_path, [afl.DIVISION], PULLED)
    assert [m.outcome for m in matches if m.home == "Essendon"] == [1]  # the draw
    assert [m.outcome for m in matches if m.home == "Fremantle"] == [0]
    assert (tmp_path / "matches" / "AFL.jsonl").is_file()


def test_every_current_club_has_its_odds_api_name():
    assert len(afl.ODDS_API_TEAMS) == 18
    for club, name in afl.ODDS_API_TEAMS.items():
        assert afl.team(name) == club
    assert afl.team("Greater Western Sydney Giants") == "Greater Western Sydney"
    assert afl.team("GWS GIANTS") == "Greater Western Sydney"  # its name in the quotes (#3977)
    assert afl.team("Tasmania Devils") is None
    assert set(afl.ODDS_API_TEAMS) >= set(afl.RENAMED.values())


def test_fetch_sends_a_generic_agent_and_caps_the_page(monkeypatch):
    opened = []

    def urlopen(request, timeout):
        opened.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO("caf\xe9".encode("latin-1"))

    caps = []
    real = afl.web.read
    monkeypatch.setattr(afl.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(
        afl.web, "read", lambda r, what, cap: caps.append((what, cap)) or real(r, what, cap)
    )
    assert afl.fetch(2024) == "caf\xe9"
    assert opened == [("https://afltables.com/afl/seas/2024.html", afl.AGENT, 60)]
    assert caps == [("https://afltables.com/afl/seas/2024.html", afl.MAX_BYTES)]


def test_fetch_refuses_a_season_before_the_first():
    with pytest.raises(ValueError, match="^season 1896: AFL Tables starts in 1897$"):
        afl.fetch(1896)


@pytest.mark.parametrize(("spec", "years"), [("2026", [2026]), ("1897-1899", [1897, 1898, 1899])])
def test_seasons_read_a_year_or_a_range(spec, years):
    assert list(afl.seasons(spec)) == years


MALFORMED = [("", "a year such as"), ("20x6", "a year such as"), ("2026-", "a year such as"),
             ("2026-2025", "the last year is before the first")]  # fmt: skip


@pytest.mark.parametrize(("spec", "why"), MALFORMED)
def test_seasons_refuse_a_malformed_spec(spec, why):
    with pytest.raises(ValueError, match=f"^seasons {spec!r}: {why}"):
        afl.seasons(spec)


def test_pull_keeps_each_season_and_waits_between_pages(tmp_path, monkeypatch):
    pages, waits, bars = [], [], []

    class Bar:
        def __init__(self, what, total):
            bars.append((what, total))

        def step(self):
            bars.append("step")

    monkeypatch.setattr(afl, "Progress", Bar)

    def get(year):
        pages.append(year)
        return afl.rows(PAGE if year == 2024 else "", year)

    lines = afl.pull(tmp_path, [2024, 2025], get=get, pause=2.5, sleep=waits.append,
                     clock=lambda: PULLED)  # fmt: skip
    assert lines == [
        "AFL 2024: 7 matches, 7 new or changed",
        "AFL 2025: 0 matches, 0 new or changed",
    ]
    assert pages == [2024, 2025] and waits == [2.5]
    kept = football.read(tmp_path, "AFL", PULLED)
    assert {(r["pulled"], r["season"]) for r in kept} == {(PULLED.isoformat(), "2024")}
    assert bars == [("AFL Tables seasons", 2), "step", "step"]
    assert afl.PAUSE >= 1  # fetch slowly, as the issue asks


def test_a_season_s_rows_are_its_page_downloaded_and_read(monkeypatch):
    asked = []
    monkeypatch.setattr(afl, "fetch", lambda season: asked.append(season) or PAGE)
    assert afl.season_rows(2024) == afl.rows(PAGE, 2024)
    assert asked == [2024]


def test_the_command_pulls_into_the_store(tmp_path, monkeypatch):
    from click.testing import CliRunner

    from open_familyoffice.commands import afl_tables

    seen = []
    monkeypatch.setattr(afl, "pull", lambda root, years: seen.append((root, list(years))) or ["x"])
    result = CliRunner().invoke(afl_tables.command, ["2023-2024", "--store", str(tmp_path)])
    assert result.exit_code == 0 and result.output == "x\n"
    assert seen == [(tmp_path, [2023, 2024])]
