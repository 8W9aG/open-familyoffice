"""Tests for The Odds API's quotes and scores, and their tables (#3252)."""

from __future__ import annotations

import io
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from functools import partial

import pytest

from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.storage.files import hold_file, write_atomic

PULLED = datetime(2026, 12, 17, 9, 7, tzinfo=UTC)


def _book(key, home, draw, away, names=("Braga", "Draw", "Arouca"), market="h2h"):
    outcomes = [{"name": n, "price": p} for n, p in zip(names, (home, draw, away), strict=True)]
    return {"key": key, "markets": [{"key": "other", "outcomes": []},
                                    {"key": market, "outcomes": outcomes}]}  # fmt: skip


EVENT = {"id": "ev1", "commence_time": "2026-12-19T18:00:00Z", "home_team": "Braga",
         "away_team": "Arouca",
         "bookmakers": [_book("pinnacle", 1.5, 4.2, 6.5), _book("betfair_ex_uk", 1.52, 4.4, 7.0),
                        _book("williamhill", 1.5, 4.0, 6.0, names=("Braga", "Draw", "X")),
                        _book("betvictor", 1.4, 4.0, 6.0, market="spreads")]}  # fmt: skip


def test_quotes_keep_each_bookmaker_with_the_three_prices_and_cost_one_credit():
    asked = []

    def get(url, query):
        asked.append((url, dict(query)))
        return [EVENT]

    rows = odds_api.quotes("P1", get)
    assert rows == [{"id": "ev1", "kickoff": "2026-12-19T18:00:00Z", "home": "Braga",
                     "away": "Arouca", "books": {"pinnacle": [1.5, 4.2, 6.5],
                                                 "betfair_ex_uk": [1.52, 4.4, 7.0]}}]  # fmt: skip
    url, query = asked[0]
    assert url == "https://api.the-odds-api.com/v4/sports/soccer_portugal_primeira_liga/odds"
    assert query["markets"] == "h2h" and query["oddsFormat"] == "decimal"
    assert query["dateFormat"] == "iso"
    named = query["bookmakers"].split(",")
    assert len(named) <= 10  # one credit for each group of 10
    assert set(named) == {*odds_api.BOOKS, *odds_api.EXCHANGES, *odds_api.AVERAGED}


@pytest.mark.parametrize("bad", [None, 5, "soon", "2026-12-19T18:00:00",
                                 "1999-12-31T23:59:59Z", "2100-01-01T00:00:00Z"])  # fmt: skip
def test_an_event_whose_kickoff_has_no_zoned_time_is_left_out(bad):
    wrong = {**EVENT, "id": "ev0", "commence_time": bad}
    assert [r["id"] for r in odds_api.quotes("P1", lambda *_: [wrong, EVENT])] == ["ev1"]
    with pytest.raises(
        ValueError,
        match="^the-odds-api: no event of P1 has a text id, two text teams and a kick-off "
        "with a time zone$",
    ):
        odds_api.quotes("P1", lambda *_: [wrong])


def test_events_give_each_match_s_kick_off_from_the_free_endpoint():
    asked = []

    def get(url, query):
        asked.append((url, dict(query)))
        return [EVENT, {**EVENT, "id": "bad", "commence_time": "soon"}, {"id": "none"}]

    assert odds_api.events("P1", get) == [
        {"id": "ev1", "kickoff": "2026-12-19T18:00:00Z", "sport": "soccer_portugal_primeira_liga"}
    ]
    url = "https://api.the-odds-api.com/v4/sports/soccer_portugal_primeira_liga/events"
    assert asked == [(url, {"dateFormat": "iso"})]


@pytest.mark.parametrize("bad", [None, 5, [], ["ev1"], {"id": "ev1"}])
def test_an_upcoming_match_whose_id_is_not_text_is_left_out(bad):
    found = odds_api.events("P1", lambda *_: [{**EVENT, "id": bad}, EVENT])
    assert [r["id"] for r in found] == ["ev1"]


def test_a_reply_with_no_event_gives_no_row():
    assert odds_api.quotes("P1", lambda *_: []) == []


def test_the_average_is_the_mean_of_each_price_over_bookmakers_but_not_exchanges():
    books = {"pinnacle": [2.0, 3.0, 4.0], "williamhill": [2.2, 3.4, 3.6],
             "betfair_ex_eu": [9.0, 9.0, 9.0], "betfair_ex_au": [9.0, 9.0, 9.0],
             "matchbook": [9.0, 9.0, 9.0], "tab": [1.8, None, 2.0]}  # fmt: skip
    assert odds_api.average(books, 2) == pytest.approx((2.1, 3.2, 3.8))
    assert odds_api.average(books, 3) is None  # a book with no draw price doesn't count
    assert odds_api.average({"pinnacle": [2.0, 3.0, 4.0]}, 1) == (2.0, 3.0, 4.0)
    assert odds_api.average({k: books[k] for k in ("pinnacle", "williamhill")}) is None
    assert odds_api.MIN_AVERAGE == 3


def test_ligue_two_has_its_sport_key():
    assert odds_api.sport("F2") == "soccer_france_ligue_two"


def test_an_event_with_no_bookmakers_has_none():
    rows = odds_api.quotes("P1", lambda u, q: [{**EVENT, "bookmakers": []}])
    assert rows[0]["books"] == {}
    rows = odds_api.quotes("P1", lambda u, q: [{k: v for k, v in EVENT.items()
                                                 if k != "bookmakers"}])  # fmt: skip
    assert rows[0]["books"] == {}


def test_a_division_with_no_sport_is_refused():
    with pytest.raises(ValueError, match="no Odds API sport for division XX"):
        odds_api.quotes("XX", lambda u, q: [])


def test_results_keep_only_completed_matches_with_both_scores():
    def get(url, query):
        assert url.endswith("/soccer_portugal_primeira_liga/scores")
        assert query == {"daysFrom": "3", "dateFormat": "iso"}
        done = {"id": "a", "commence_time": "t", "home_team": "H", "away_team": "A",
                "completed": True, "scores": [{"name": "H", "score": "2"},
                                              {"name": "A", "score": "1"}]}  # fmt: skip
        return [done,
                {**done, "id": "b", "completed": False},
                {**done, "id": "c", "scores": None},
                {**done, "id": "d", "scores": [{"name": "H", "score": "1"}]}]  # fmt: skip

    assert odds_api.results("P1", get) == [{"id": "a", "kickoff": "t", "home": "H", "away": "A",
                                            "home_goals": 2, "away_goals": 1}]  # fmt: skip


@pytest.mark.parametrize("score", ["W/O", "", None, "nan", "2.5", [1], float("inf"), -1, "-1", 1.7])
def test_a_score_that_is_not_a_number_loses_only_its_match(score):  # #4805
    def match(name, *scores):
        return {"id": name, "commence_time": "t", "home_team": "H", "away_team": "A",
                "completed": True, "scores": list(scores)}  # fmt: skip

    home, away = {"name": "H", "score": "2"}, {"name": "A", "score": "1"}
    found = [match("bad", home, {"name": "A", "score": score}), match("bare", home, {"name": "A"}),
             match("unnamed", home, {"score": "1"}), match("text", "2-1"),
             match("good", home, away)]  # fmt: skip
    assert [r["id"] for r in odds_api.results("P1", lambda *_: found)] == ["good"]


def test_save_keeps_every_odds_pull_but_each_score_once(tmp_path):
    later = PULLED.replace(hour=12)
    row = {"id": "ev1", "books": {}}
    assert odds_api.save(tmp_path, odds_api.ODDS, "P1", [row], PULLED) == 1
    assert odds_api.save(tmp_path, odds_api.ODDS, "P1", [row], later) == 1
    assert [r["pulled"] for r in odds_api.read(tmp_path, odds_api.ODDS, "P1")] == [
        PULLED.isoformat(),
        later.isoformat(),
    ]
    assert odds_api.save(tmp_path, odds_api.SCORES, "P1", [row], PULLED) == 1
    assert odds_api.save(tmp_path, odds_api.SCORES, "P1", [row], later) == 0
    assert len(odds_api.read(tmp_path, odds_api.SCORES, "P1")) == 1
    assert odds_api.save(tmp_path, odds_api.SCORES, "P1", [], later) == 0
    assert odds_api.read(tmp_path, odds_api.ODDS, "E0") == []
    assert (tmp_path / "odds" / "P1.jsonl").is_file()


def test_save_needs_a_time_zone(tmp_path):
    with pytest.raises(ValueError, match="^pulled needs a time zone$"):
        odds_api.save(tmp_path, odds_api.ODDS, "P1", [], PULLED.replace(tzinfo=None))


def test_a_request_with_no_key_is_skipped(monkeypatch):
    monkeypatch.delenv(odds_api.KEY, raising=False)
    with pytest.raises(FetchSkipped, match="^no key: set ODDS_API_KEY$"):
        odds_api.request(odds_api.URL, {})


def test_a_request_sends_the_key_and_caps_the_reply(monkeypatch):
    monkeypatch.setenv(odds_api.KEY, "secret")
    opened = []

    def urlopen(url, timeout):
        opened.append((url, timeout))
        return io.BytesIO(json.dumps([1]).encode())

    caps = []
    real = web.read
    monkeypatch.setattr(odds_api.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(
        odds_api.web, "read", lambda r, what, cap: caps.append((what, cap)) or real(r, what, cap)
    )
    assert odds_api.request("https://x/odds", {"a": "b"}) == [1]
    assert opened == [("https://x/odds?a=b&apiKey=secret", 60)]
    assert caps == [("https://x/odds", odds_api.MAX_BYTES)]
    assert "ODDS_API_KEY" in web.KEYS  # a logged error never shows it


def test_a_bookmaker_with_no_markets_is_left_out():
    event = {**EVENT, "bookmakers": [{"key": "pinnacle"}]}
    assert odds_api.quotes("P1", lambda u, q: [event])[0]["books"] == {}


def test_save_makes_the_store_s_folders_and_sorts_each_row_s_keys(tmp_path):
    root = tmp_path / "new" / "store"
    odds_api.save(root, odds_api.ODDS, "P1", [{"id": "e", "books": {}}], PULLED)
    text = (root / "odds" / "P1.jsonl").read_text(encoding="utf-8")
    assert text.startswith('{"books": {}, "id": "e", "pulled": ')


def test_a_market_with_no_outcomes_has_no_prices():
    event = {**EVENT, "bookmakers": [{"key": "pinnacle", "markets": [{"key": "h2h"}]}]}
    assert odds_api.quotes("P1", lambda u, q: [event])[0]["books"] == {}


AFL_EVENT = {"id": "afl1", "commence_time": "2027-03-05T08:40:00Z", "home_team": "Sydney Swans",
             "away_team": "Carlton Blues",
             "bookmakers": [
                 {"key": "sportsbet", "markets": [{"key": "h2h", "outcomes": [
                     {"name": "Sydney Swans", "price": 1.6},
                     {"name": "Carlton Blues", "price": 2.4}]}]},
                 _book("tab", 1.62, 51.0, 2.3, names=("Sydney Swans", "Draw", "Carlton Blues")),
                 {"key": "neds", "markets": [{"key": "h2h", "outcomes": [
                     {"name": "Sydney Swans", "price": 1.6}]}]}]}  # fmt: skip


def test_an_afl_quote_keeps_a_two_way_price_with_no_draw_and_names_australian_books():
    asked = []

    def get(url, query):
        asked.append((url, dict(query)))
        return [AFL_EVENT]

    rows = odds_api.quotes("AFL", get)
    assert rows[0]["books"] == {"sportsbet": [1.6, None, 2.4], "tab": [1.62, 51.0, 2.3]}
    assert rows[0]["home"] == "Sydney Swans"  # The Odds API's name, as it came
    url, query = asked[0]
    assert url == "https://api.the-odds-api.com/v4/sports/aussierules_afl/odds"
    named = query["bookmakers"].split(",")
    assert named == list(odds_api.TWO_WAY["AFL"]) and len(named) <= 10


def test_a_football_book_with_no_draw_price_is_still_left_out():
    two = AFL_EVENT["bookmakers"][0]
    event = {**EVENT, "home_team": "Sydney Swans", "away_team": "Carlton Blues",
             "bookmakers": [two]}  # fmt: skip
    assert odds_api.quotes("P1", lambda u, q: [event])[0]["books"] == {}


class Tennis:
    """The Odds API's list of active sports, and each tournament's events."""

    def __init__(self, *active):
        self.asked, self.active = [], active

    def __call__(self, url, query):
        self.asked.append((url, dict(query)))
        if url == odds_api.LIST:
            found = [{"key": k, "active": True} for k in ("soccer_epl", "tennis_wta_dubai")]
            found += [{"key": k, "active": True} for k in self.active]
            return [*found, {"key": "tennis_atp_munich", "active": False}, {"key": "tennis_atp_x"}]
        key = url.split("/")[-2]
        teams = {"home_team": f"{key} one", "away_team": "Two"}
        prices = [{"name": teams["home_team"], "price": 1.5}, {"name": "Two", "price": 2.6}]
        return [{"id": key, "commence_time": "2027-01-18T01:00:00Z", **teams, "completed": True,
                 "scores": [{"name": teams["home_team"], "score": "2"},
                            {"name": "Two", "score": "0"}],
                 "bookmakers": [{"key": "pinnacle",
                                 "markets": [{"key": "h2h", "outcomes": prices}]}]}]  # fmt: skip


def test_an_atp_pull_reads_each_active_tournament():
    api = Tennis("tennis_atp_dubai", "tennis_atp_qatar_open")
    rows = odds_api.quotes("ATP", api)
    assert [(r["id"], r["books"]) for r in rows] == [
        ("tennis_atp_dubai", {"pinnacle": [1.5, None, 2.6]}),
        ("tennis_atp_qatar_open", {"pinnacle": [1.5, None, 2.6]}),
    ]
    assert [url for url, _ in api.asked] == [
        odds_api.LIST,
        odds_api.URL.format(sport="tennis_atp_dubai", endpoint="odds"),
        odds_api.URL.format(sport="tennis_atp_qatar_open", endpoint="odds"),
    ]
    assert api.asked[0][1] == {}
    assert api.asked[1][1]["bookmakers"] == ",".join(odds_api.REQUESTED)
    assert len(odds_api.TWO_WAY["ATP"]) <= 10  # at most 1 credit a tournament
    assert [e["id"] for e in odds_api.events("ATP", api)] == ["tennis_atp_dubai",
                                                              "tennis_atp_qatar_open"]  # fmt: skip
    assert [r["home_goals"] for r in odds_api.results("ATP", api)] == [2, 2]


def test_an_atp_pull_with_no_active_tournament_costs_nothing():
    api = Tennis()
    assert odds_api.quotes("ATP", api) == []
    assert [url for url, _ in api.asked] == [odds_api.LIST]


@pytest.mark.parametrize(
    "bad",
    [float("nan"), float("inf"), float("-inf"), 1.0, 0.5, -2.0, 1000.01, "bad", None],
)
def test_prices_refuse_non_finite_or_out_of_range_values(bad):
    event = {**EVENT, "bookmakers": [_book("pinnacle", bad, 4.2, 6.5)]}
    assert odds_api.quotes("P1", lambda *_: [event])[0]["books"] == {}


def test_a_malformed_price_leaves_the_market_s_other_outcomes():
    book = _book("pinnacle", 1.5, 4.2, 6.5)
    other = {"name": "Another outcome", "price": "bad"}  # not one of the match's three
    book["markets"][1]["outcomes"].insert(0, other)  # the match's own market
    [row] = odds_api.quotes("P1", lambda *_: [{**EVENT, "bookmakers": [book]}])
    assert row["books"] == {"pinnacle": [1.5, 4.2, 6.5]}


def test_prices_accept_boundary_values_and_save_writes_atomically(tmp_path, monkeypatch):
    event = {**EVENT, "bookmakers": [_book("pinnacle", 1.01, 2.0, odds_api.MAX_PRICE)]}
    assert odds_api.quotes("P1", lambda *_: [event])[0]["books"] == {
        "pinnacle": [1.01, 2.0, odds_api.MAX_PRICE]
    }
    assert odds_api.MAX_PRICE == 1000.0
    calls = []
    real = odds_api.write_atomic
    monkeypatch.setattr(
        odds_api, "write_atomic", lambda path, data: calls.append(path) or real(path, data)
    )
    odds_api.save(tmp_path, odds_api.ODDS, "P1", [{"id": "a", "books": {}}], PULLED)
    odds_api.save(tmp_path, odds_api.ODDS, "P1", [{"id": "b", "books": {}}], PULLED)
    assert len(calls) == 2
    assert [r["id"] for r in odds_api.read(tmp_path, odds_api.ODDS, "P1")] == ["a", "b"]
    assert not list((tmp_path / "odds").glob("*.part"))


@pytest.mark.parametrize("bad", [None, 5, ["ev0"]])
def test_an_event_whose_id_is_not_text_is_left_out(bad):
    assert [r["id"] for r in odds_api.quotes("P1", lambda *_: [{**EVENT, "id": bad}, EVENT])] == [
        "ev1"]  # fmt: skip
    without = {k: v for k, v in EVENT.items() if k != "id"}
    with pytest.raises(ValueError, match="has a text id"):
        odds_api.quotes("P1", lambda *_: [without])


@pytest.mark.parametrize("side", ["home_team", "away_team"])
@pytest.mark.parametrize("bad", [None, 5, ["Braga"]])
def test_an_event_whose_team_is_not_text_is_left_out(side, bad):
    wrong = {**EVENT, "id": "ev0", side: bad}
    assert [r["id"] for r in odds_api.quotes("P1", lambda *_: [wrong, EVENT])] == ["ev1"]


@pytest.mark.parametrize("time", ["2000-01-01T00:00:00Z", "2099-12-31T23:59:59Z"])
def test_a_kick_off_in_a_plausible_year_is_kept(time):
    kept = odds_api.quotes("P1", lambda *_: [{**EVENT, "commence_time": time}])
    assert [r["kickoff"] for r in kept] == [time]


def test_a_save_waits_for_another_writer_of_the_same_table(tmp_path):
    path = tmp_path / "odds" / "P1.jsonl"
    row = {"id": "a", "books": {}}
    save = partial(odds_api.save, tmp_path, odds_api.ODDS, "P1", [row], PULLED)
    with ThreadPoolExecutor(1) as pool:
        with hold_file(path):
            waiting = pool.submit(save)
            with pytest.raises(TimeoutError):
                waiting.result(timeout=0.3)
            write_atomic(path, '{"id": "b"}\n')  # the other writer's row
        assert waiting.result(timeout=10) == 1
    assert [r["id"] for r in odds_api.read(tmp_path, odds_api.ODDS, "P1")] == ["b", "a"]
