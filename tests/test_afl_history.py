"""The AFL match history that the tick keeps up to date for a live rule (#3977)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import afl, football
from open_familyoffice.paper_trading import betting as paper
from open_familyoffice.paper_trading import history
from open_familyoffice.store.store import Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2027, 3, 24, 9, 7, tzinfo=UTC)
HOUR, DAY = timedelta(hours=1), timedelta(days=1)
SID = "afl-test"
KEY = "afl-tables/AFL"
SWANS, CATS, GIANTS = "Sydney Swans", "Geelong Cats", "GWS GIANTS"
FAILED = "error: OSError: late"


def _quote(root, event, kickoff, home=SWANS, away=CATS, pulled=T0 - 20 * DAY):
    row = {"id": event, "kickoff": kickoff.isoformat(), "home": home, "away": away,
           "books": {"pinnacle": [1.5, None, 2.6]}}  # fmt: skip
    odds_api.save(root, odds_api.ODDS, "AFL", [row], pulled)


def _row(day, home="Sydney", away="Geelong"):
    return {"division": "AFL", "season": day[:4], "date": day, "kickoff": None, "home": home,
            "away": away, "home_goals": 90, "away_goals": 80, "odds": {}}  # fmt: skip


def _keep(root, *rows):
    football.save(root, "AFL", list(rows), T0 - 30 * DAY)


class Pages:
    """A fake of ``afl.pull``, which keeps the seasons asked for and saves its rows."""

    def __init__(self, monkeypatch, *rows, error=None):
        self.rows, self.error, self.asked = rows, error, []
        monkeypatch.setattr(afl, "pull", self)

    def __call__(self, root, years, *, get, clock):
        assert get == "get-page"
        self.asked.append(years)
        if self.error:
            raise self.error
        football.save(root, "AFL", list(self.rows), clock())


def _pull(root, now=T0):
    return history.pull(Store(root), "AFL", now, "get-page", None)


def test_a_finished_match_with_no_row_pulls_its_season_once(tmp_path, monkeypatch):
    pages = Pages(monkeypatch, _row("2027-03-20"))
    _quote(tmp_path, "a", datetime(2027, 3, 20, 8, tzinfo=UTC))
    assert _pull(tmp_path) == "ok"
    assert pages.asked == [[2027]]
    [logged] = Store(tmp_path).pulls()
    assert (logged["dataset"], logged["symbol"], logged["status"]) == ("afl-tables", "AFL", "ok")
    assert _pull(tmp_path, T0 + DAY) == "not due"  # the history has the match now
    assert pages.asked == [[2027]]


def test_a_season_that_has_not_started_is_not_asked_for(tmp_path, monkeypatch):
    pages = Pages(monkeypatch)
    assert _pull(tmp_path) == "not due"  # no quote at all
    _quote(tmp_path, "a", T0 + DAY)
    assert _pull(tmp_path) == "not due"
    assert pages.asked == [] and Store(tmp_path).pulls() == []


@pytest.mark.parametrize(("ago", "status"), [
    (4 * HOUR - timedelta(seconds=1), "not due"),
    (4 * HOUR, "ok"),
    (28 * DAY, "ok"),
    (28 * DAY + timedelta(seconds=1), "not due"),
])  # fmt: skip
def test_a_match_counts_from_its_end_for_four_weeks(tmp_path, monkeypatch, ago, status):
    Pages(monkeypatch)
    _quote(tmp_path, "a", T0 - ago)
    assert _pull(tmp_path) == status


@pytest.mark.parametrize("error", [None, OSError("late")])
def test_a_match_that_is_still_missing_is_tried_again_after_six_hours(tmp_path, monkeypatch, error):
    pages = Pages(monkeypatch, error=error)  # a page without the match, or a failure
    first = FAILED if error else "ok"
    _quote(tmp_path, "a", T0 - DAY)
    assert _pull(tmp_path) == first
    assert Store(tmp_path).pulls()[-1]["status"] == first
    assert _pull(tmp_path, T0 + 6 * HOUR - timedelta(seconds=1)) == "not due"
    assert len(pages.asked) == 1
    assert _pull(tmp_path, T0 + 6 * HOUR) == first
    assert len(pages.asked) == 2


def test_missing_matches_of_two_years_ask_for_both_seasons_in_order(tmp_path, monkeypatch):
    pages = Pages(monkeypatch)
    now = datetime(2027, 1, 5, tzinfo=UTC)
    _quote(tmp_path, "b", datetime(2027, 1, 2, tzinfo=UTC))
    _quote(tmp_path, "a", datetime(2026, 12, 28, tzinfo=UTC))
    _quote(tmp_path, "c", datetime(2026, 12, 27, tzinfo=UTC))
    assert _pull(tmp_path, now) == "ok"
    assert pages.asked == [[2026, 2027]]


@pytest.mark.parametrize(("row", "status"), [
    (_row("2027-03-19"), "not due"),
    (_row("2027-03-21"), "not due"),
    (_row("2027-03-20", "Geelong", "Sydney"), "not due"),  # a final with the sides the other way
    (_row("2027-03-18"), "ok"),
    (_row("2027-03-22"), "ok"),
    (_row("2027-03-20", "Sydney", "Carlton"), "ok"),
])  # fmt: skip
def test_a_row_is_the_quoted_match_with_its_teams_and_about_its_date(
    tmp_path, monkeypatch, row, status
):
    Pages(monkeypatch)
    _keep(tmp_path, row)
    _quote(tmp_path, "a", datetime(2027, 3, 20, 8, tzinfo=UTC))
    assert _pull(tmp_path) == status


def test_a_second_match_of_two_teams_needs_its_own_row(tmp_path, monkeypatch):
    Pages(monkeypatch)
    _keep(tmp_path, _row("2027-03-20"), _row("2026-06-01"))  # the nearer row is not the last one
    _quote(tmp_path, "a", datetime(2027, 3, 20, 8, tzinfo=UTC))
    assert _pull(tmp_path) == "not due"


def test_a_moved_match_counts_at_its_newest_kick_off(tmp_path, monkeypatch):
    Pages(monkeypatch)
    _quote(tmp_path, "a", T0 - DAY)
    _quote(tmp_path, "a", T0 + 5 * DAY, pulled=T0 - 2 * DAY)
    assert _pull(tmp_path) == "not due"


def _behind(root, *events):
    return history.behind(Store(root), "AFL", events, T0)


def test_a_decided_match_counts_when_a_team_has_an_earlier_match_with_no_row(tmp_path):
    _quote(tmp_path, "gone", T0 - 5 * DAY, GIANTS, CATS)
    _quote(tmp_path, "cats", T0 + DAY, "Carlton Blues", CATS)
    _quote(tmp_path, "giants", T0 + DAY, GIANTS, "Richmond Tigers")
    _quote(tmp_path, "other", T0 + DAY, SWANS, "Melbourne Demons")
    _quote(tmp_path, "later", T0 + 7 * DAY, SWANS, "Essendon Bombers")
    clubs = ("Carlton", "Geelong", "Greater Western Sydney", "Richmond", "Sydney", "Melbourne")
    _keep(tmp_path, *(_row("2026-06-01", club, "Essendon") for club in clubs))
    assert _behind(tmp_path, "cats", "giants", "other") == (2, 0)
    assert _behind(tmp_path, "later") == (1, 0)  # "other" comes before it, and has no result yet
    assert _behind(tmp_path, "unknown") == (0, 0)
    _keep(tmp_path, _row((T0 - 5 * DAY).date().isoformat(), "Greater Western Sydney", "Geelong"))
    assert _behind(tmp_path, "cats", "giants", "other") == (0, 0)


def _registry(status="live", division="AFL"):
    s = Strategy(SID, "Test", "A test rule.", "daily", status, (division,), (), {},
                 benchmark="cash")  # fmt: skip
    ds = Dataset("afl-tables", "AFL Tables", "Matches", "AFL Tables",
                 "https://afltables.com/afl/afl_index.html", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    ticker = Ticker(division, division, "sports betting", "f", True, "AUD",
                    (Source("afl-tables", division),))  # fmt: skip
    return Registry({"afl-tables": ds}, {division: ticker}, {SID: s}, {})


def _event(event, kickoff, home=SWANS, away=CATS):
    outcomes = [{"name": home, "price": 1.5}, {"name": away, "price": 2.6}]
    book = {"key": "pinnacle", "markets": [{"key": "h2h", "outcomes": outcomes}]}
    return {"id": event, "commence_time": kickoff.isoformat(), "home_team": home,
            "away_team": away, "bookmakers": [book]}  # fmt: skip


def _step(past, upcoming, params, state):
    return [betting.Forecast(m.key, (0.5, 0.0, 0.5)) for m in upcoming], state


def _tick(registry, store, events):
    pulls = paper.pull(registry, store, T0, lambda _url, _query: events, pages="get-page",
                       files=lambda *_: "Date,HomeTeam,AwayTeam")  # fmt: skip
    [s] = registry.strategies.values()
    return pulls, paper.act(registry, store, s, T0, lambda _s: _step)


def test_a_live_strategy_decides_on_the_refreshed_history(tmp_path, monkeypatch):
    _keep(tmp_path, _row("2026-09-26"))
    _quote(tmp_path, "last", T0 - 5 * DAY)
    pages = Pages(monkeypatch, _row((T0 - 5 * DAY).date().isoformat()))
    pulls, action = _tick(_registry(), Store(tmp_path), [_event("next", T0 + DAY)])
    assert pages.asked == [[2027]]
    assert pulls[KEY] == "ok" and pulls["the-odds-api/AFL/odds"] == "ok"
    assert action == "acted"


def test_a_live_strategy_s_history_comes_from_a_downloaded_page(tmp_path, monkeypatch):  # #4372
    def side(name, points, details):
        return (f"<tr><td>{name}</td><td><tt>1.0 2.0 3.0 4.0</tt></td><td>{points}</td>"
                f"<td>{details}</td></tr>")  # fmt: skip

    when = f"{T0 - 5 * DAY:%a %d-%b-%Y} 7:30 PM <b>Venue:</b> S.C.G."
    asked = []
    page = f"<table border=1>{side('Sydney', 30, when)}{side('Geelong', 24, 'x')}</table>"
    monkeypatch.setattr(afl, "fetch", lambda season: asked.append(season) or page)
    _quote(tmp_path, "last", T0 - 5 * DAY)
    pulls = paper.pull(_registry(), Store(tmp_path), T0, lambda _url, _query: [])
    assert pulls[KEY] == "ok" and asked == [2027]
    [row] = football.read(tmp_path, "AFL", T0)
    assert (row["home"], row["away"], row["home_goals"]) == ("Sydney", "Geelong", 30)


def test_the_status_says_that_a_decided_match_has_a_gap_before_it(tmp_path, monkeypatch):
    _keep(tmp_path, _row("2026-09-26"), _row("2026-08-01", "Greater Western Sydney", "Richmond"))
    _quote(tmp_path, "last", T0 - 5 * DAY)
    Pages(monkeypatch, error=OSError("late"))
    events = [_event("next", T0 + DAY), _event("fine", T0 + DAY, GIANTS, "Richmond Tigers")]
    pulls, action = _tick(_registry(), Store(tmp_path), events)
    assert pulls[KEY] == FAILED
    assert action == ("acted; 1 of 2 quoted matches have a team with no result of an "
                      "earlier match")  # fmt: skip


def test_the_history_is_left_alone_with_no_live_strategy_on_the_afl(tmp_path, monkeypatch):
    pages = Pages(monkeypatch)
    _quote(tmp_path, "last", T0 - 5 * DAY)
    for registry in (_registry("prelive"), _registry(division="E0")):
        pulls = paper.pull(registry, Store(tmp_path), T0, lambda _u, _q: [], pages="get-page")
        assert KEY not in pulls
    assert pages.asked == []


def test_a_strategy_on_another_division_reads_no_afl_quote(tmp_path, monkeypatch):
    football.save(tmp_path, "E0", [{**_row("2026-09-26"), "division": "E0"}], T0 - DAY)
    real = history.behind
    monkeypatch.setattr(history, "behind", lambda store, division, *rest: (
        pytest.fail("read") if division == "AFL" else real(store, division, *rest)))  # fmt: skip
    event = _event("next", T0 + DAY, "Sydney", "Geelong")
    event["bookmakers"][0]["markets"][0]["outcomes"].append({"name": "Draw", "price": 4.0})
    _, action = _tick(_registry(division="E0"), Store(tmp_path), [event])
    assert action == "acted"


def test_the_source_of_the_results_is_the_afl_ticker_s():
    assert Source("afl-tables", "AFL") == history.source("AFL")
