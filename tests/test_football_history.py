"""The football divisions' team names and match history in the paper trade (#4334)."""

from __future__ import annotations

import urllib.error
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import football_teams, odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import betting as paper
from open_familyoffice.paper_trading import fixtures, history
from open_familyoffice.store.store import Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2026, 12, 26, 9, 7, tzinfo=UTC)
HOUR, DAY = timedelta(hours=1), timedelta(days=1)
KEY = "football-data/SP1"
ATLETICO, BETIS, GETAFE = "Atlético Madrid", "Real Betis", "Getafe"
HEADER = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\n"


def _quote(root, event, kickoff, home=ATLETICO, away=BETIS, division="SP1"):
    row = {"id": event, "kickoff": kickoff.isoformat(), "home": home, "away": away, "books": {}}
    odds_api.save(root, odds_api.ODDS, division, [row], T0 - 20 * DAY)


def _line(at, home="Ath Madrid", away="Betis", goals="1,0"):
    return f"SP1,{at:%d/%m/%Y},{home},{away},{goals}\n"


def _keep(root, *lines):
    rows = football.rows(HEADER + "".join(lines), "SP1", "2627")
    football.save(root, "SP1", rows, T0 - 30 * DAY)


class Files:
    """A fake of ``football.fetch``, which keeps what it was asked for."""

    def __init__(self, *lines, error=None):
        self.text, self.error, self.asked = HEADER + "".join(lines), error, []

    def __call__(self, division, season):
        self.asked.append((division, season))
        if self.error:
            raise self.error
        return self.text


def _pull(root, files, now=T0):
    return history.pull(Store(root), "SP1", now, None, files)


@pytest.mark.parametrize(("name", "expected"), [
    ("Atlético Madrid", "Ath Madrid"),
    ("Wolverhampton Wanderers", "Wolves"),
    ("Sporting Lisbon", "Sp Lisbon"),
    ("Basaksehir", "Buyuksehyr"),
    ("Getafe", "Getafe"),  # one name at both sources
    ("A New Club", "A New Club"),
])  # fmt: skip
def test_a_club_gets_its_football_data_name(name, expected):
    assert football_teams.team(name) == expected


def test_two_names_of_the_table_never_mean_one_club_by_mistake():
    names = football_teams.ODDS_API_TEAMS
    assert len(set(names.values())) == len(names)
    assert all(k != v for k, v in names.items())


def test_a_football_quote_joins_the_history_by_both_teams():
    row = {"kickoff": T0.isoformat(), "home": ATLETICO, "away": BETIS, "books": {}}
    match = fixtures.fixture(row, "SP1")
    assert (match.home, match.away) == ("Ath Madrid", "Betis")
    assert fixtures.fixture(row, "AFL").home == ATLETICO  # another sport has its own names


def test_a_finished_match_with_no_result_pulls_its_season_once(tmp_path):
    _keep(tmp_path, _line(T0 - 6 * DAY, "Getafe", "Sevilla"))
    store = Store(tmp_path)
    store.pulled(history.source("SP1"), T0 - DAY)
    _quote(tmp_path, "a", T0 - 2 * DAY)
    files = Files(_line(T0 - 2 * DAY))
    assert _pull(tmp_path, files) == "ok"
    assert files.asked == [("SP1", "2627")]
    logged = Store(tmp_path).pulls()[-1]
    assert (logged["dataset"], logged["symbol"], logged["status"]) == ("football-data", "SP1", "ok")
    kept = football.read(tmp_path, "SP1", T0)[-1]
    assert (kept["home"], kept["home_goals"], kept["pulled"]) == ("Ath Madrid", 1, T0.isoformat())
    assert _pull(tmp_path, files, T0 + DAY) == "not due"  # the history has the match now
    assert len(files.asked) == 1


def test_a_row_without_a_result_is_still_a_gap(tmp_path):
    _keep(tmp_path, _line(T0 - 2 * DAY, goals=","), _line(T0 - 3 * DAY, "Getafe", "Sevilla"))
    Store(tmp_path).pulled(history.source("SP1"), T0 - DAY)
    _quote(tmp_path, "a", T0 - 2 * DAY)
    assert _pull(tmp_path, Files()) == "ok"


def test_a_failed_pull_waits_six_hours(tmp_path):
    _quote(tmp_path, "a", T0 - DAY)
    files = Files(error=OSError("late"))
    assert _pull(tmp_path, files) == "error: OSError: late"
    assert _pull(tmp_path, files, T0 + 6 * HOUR - timedelta(seconds=1)) == "not due"
    assert _pull(tmp_path, files, T0 + 6 * HOUR) == "error: OSError: late"
    assert len(files.asked) == 2


@pytest.mark.parametrize(("age", "pulled", "status"), [
    (1, False, "ok"),  # never pulled by the tick: the odds table can't show older gaps
    (1, True, "not due"),
    (7, True, "not due"),
    (8, True, "ok"),
    (None, True, "ok"),  # no result at all
])  # fmt: skip
def test_an_old_history_is_pulled_before_a_coming_match(tmp_path, age, pulled, status):
    if age is not None:
        _keep(tmp_path, _line(T0 - age * DAY, "Getafe", "Sevilla"))
    if pulled:
        Store(tmp_path).pulled(history.source("SP1"), T0 - DAY)
    _quote(tmp_path, "next", T0 + DAY)
    files = Files()
    assert _pull(tmp_path, files) == status
    assert files.asked == ([("SP1", "2627")] if status == "ok" else [])


def test_an_old_history_with_no_coming_match_is_left_alone(tmp_path):
    files = Files()
    assert _pull(tmp_path, files) == "not due"
    _quote(tmp_path, "now", T0)  # it starts now, so it isn't decided any more
    assert _pull(tmp_path, files) == "not due"
    assert files.asked == []


def test_the_seasons_of_a_gap_and_of_the_coming_match_are_pulled_in_order(tmp_path):
    now = datetime(2027, 7, 10, tzinfo=UTC)
    _quote(tmp_path, "next", now + DAY)
    _quote(tmp_path, "last", datetime(2027, 6, 20, tzinfo=UTC))
    files = Files()
    assert _pull(tmp_path, files, now) == "ok"
    assert files.asked == [("SP1", "2627"), ("SP1", "2728")]


@pytest.mark.parametrize(("code", "finished", "status"), [
    (404, False, "ok"),  # August: no file until the season's first results
    (404, True, "error: HTTPError: HTTP Error 404: gone"),
    (500, False, "error: HTTPError: HTTP Error 500: gone"),
])  # fmt: skip
def test_only_a_season_with_no_finished_match_may_have_no_file(tmp_path, code, finished, status):
    _quote(tmp_path, "next", T0 + DAY)
    if finished:
        _quote(tmp_path, "last", T0 - DAY)
    files = Files(error=urllib.error.HTTPError("url", code, "gone", None, None))
    assert _pull(tmp_path, files) == status


def test_a_season_with_no_file_does_not_stop_the_next_one(tmp_path):
    now = datetime(2027, 6, 30, 23, tzinfo=UTC)
    _quote(tmp_path, "old", now + HOUR / 2)
    _quote(tmp_path, "new", now + 2 * HOUR)
    asked = []

    def files(_division, season):
        asked.append(season)
        if season == "2627":
            raise urllib.error.HTTPError("url", 404, "gone", None, None)
        return HEADER + _line(now, "Getafe", "Sevilla")

    assert _pull(tmp_path, files, now) == "ok"
    assert asked == ["2627", "2728"]
    assert [r["season"] for r in football.read(tmp_path, "SP1", now)] == ["2728"]


def test_the_afl_history_is_not_pulled_for_its_age(tmp_path):
    _quote(tmp_path, "next", T0 + DAY, division="AFL")
    assert history.pull(Store(tmp_path), "AFL", T0, None, None) == "not due"


def _note(root, *events, divisions=("SP1",)):
    return history.note(Store(root), divisions, events, T0)


def test_the_note_counts_late_results_and_unknown_teams_over_the_divisions(tmp_path):
    _keep(tmp_path, _line(T0 - 9 * DAY), _line(T0 - 9 * DAY, "Getafe", "Sevilla"))
    _quote(tmp_path, "last", T0 - 2 * DAY)
    _quote(tmp_path, "late", T0 + DAY, GETAFE, BETIS)
    _quote(tmp_path, "fine", T0 + DAY, GETAFE, "Sevilla")
    _quote(tmp_path, "new", T0 + DAY, GETAFE, "A New Club")
    _quote(tmp_path, "p1", T0 + DAY, "Benfica", "Braga", division="P1")
    assert _note(tmp_path) == ""
    assert _note(tmp_path, "fine") == ""
    assert _note(tmp_path, "fine", "late") == (
        "; 1 of 2 quoted matches have a team with no result of an earlier match"
    )
    assert _note(tmp_path, "new", "fine") == (
        "; 1 of 2 quoted matches have a team with no result in the history"
    )
    assert _note(tmp_path, "new", "late", "p1", divisions=("SP1", "P1")) == (
        "; 1 of 3 quoted matches have a team with no result of an earlier match"
        "; 2 of 3 quoted matches have a team with no result in the history"
    )


def test_the_note_leaves_out_a_division_that_decides_at_the_start(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "behind", lambda *_: pytest.fail("read"))
    assert _note(tmp_path, "m", divisions=("ATP",)) == ""


def test_a_live_rule_finds_the_earlier_match_of_a_team_in_the_refreshed_history(tmp_path):
    s = Strategy("fb", "Test", "A test rule.", "daily", "live", ("SP1",), (), {},
                 benchmark="cash")  # fmt: skip
    ds = Dataset("football-data", "football-data", "Matches", "football-data.co.uk",
                 "https://www.football-data.co.uk/data.php", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    ticker = Ticker("SP1", "SP1", "sports betting", "f", True, "EUR",
                    (Source("football-data", "SP1"),))  # fmt: skip
    registry = Registry({"football-data": ds}, {"SP1": ticker}, {"fb": s}, {})
    prices = [{"name": n, "price": 3.0} for n in (ATLETICO, "Draw", BETIS)]
    event = {"id": "next", "commence_time": (T0 + HOUR).isoformat(), "home_team": ATLETICO,
             "away_team": BETIS, "bookmakers": [
                 {"key": "pinnacle", "markets": [{"key": "h2h", "outcomes": prices}]}]}  # fmt: skip
    seen = []

    def step(past, upcoming, _params, state):
        [match] = upcoming
        seen.extend(m.played for m in past if match.home in (m.home, m.away))
        return [betting.Forecast(match.key, (0.4, 0.3, 0.3))], state

    store, files = Store(tmp_path), Files(_line(T0 - 2 * DAY, "Ath Madrid", "Betis"))
    pulls = paper.pull(registry, store, T0, lambda _u, _q: [event], files=files)
    assert pulls[KEY] == "ok" and files.asked == [("SP1", "2627")]
    assert paper.act(registry, store, s, T0, lambda _s: step) == "acted"
    assert seen == [(T0 - 2 * DAY).date()]


def test_a_pull_leaves_out_a_price_that_is_not_plausible(tmp_path):  # #4372
    _quote(tmp_path, "a", T0 - 2 * DAY)
    files = Files()
    files.text = (f"{HEADER.strip()},B365H,B365D,B365A\n"
                  f"SP1,{T0 - 2 * DAY:%d/%m/%Y},Ath Madrid,Betis,1,0,inf,3.5,5000\n")  # fmt: skip
    assert _pull(tmp_path, files) == "ok"
    [row] = football.read(tmp_path, "SP1", T0)
    assert row["odds"] == {"B365.pre.D": 3.5}
