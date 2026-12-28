"""Tests for the paper trade of a betting strategy in the hourly tick (#3252)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.betting import betting, contract_paper
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import afl, football
from open_familyoffice.paper_trading import betting as betting_paper
from open_familyoffice.paper_trading import closing, fixtures, history, odds_schedule
from open_familyoffice.sports import matches, season_files
from open_familyoffice.store.store import Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2026, 12, 17, 9, 7, tzinfo=UTC)  # a Thursday tick
SID = "flb-test"


@pytest.fixture(autouse=True)
def _no_history_pull(monkeypatch):
    """These tests are about the odds. test_football_history.py tests the history's pull."""
    monkeypatch.setattr(history, "pull", lambda *_: "not due")
    monkeypatch.setattr(history, "note", lambda *_: "")


def _strategy(status: str = "live", tickers: tuple[str, ...] = ("P1",)) -> Strategy:
    return Strategy(SID, "Test", "A test betting rule.", "quarterly", status, tickers, (),
                    {"unit_stake": 0.02}, benchmark="cash")  # fmt: skip


def _registry(s: Strategy) -> Registry:
    ds = Dataset("football-data", "football-data", "Matches", "football-data.co.uk",
                 "https://www.football-data.co.uk/data.php", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    tickers = {t: Ticker(t, t, "sports betting", "f", True, "EUR", (Source("football-data", t),))
               for t in s.tickers}  # fmt: skip
    return Registry({"football-data": ds}, tickers, {s.id: s}, {})


def _history(root, division="P1"):
    row = {"division": division, "season": "2526", "date": "2026-05-16", "home": "A",
           "away": "B", "home_goals": 1, "away_goals": 0, "kickoff": None,
           "odds": {"PS.pre.H": 2.0, "PS.pre.D": 3.0, "PS.pre.A": 4.0}}  # fmt: skip
    football.save(root, division, [row], datetime(2026, 12, 1, tzinfo=UTC))


def _event(eid, kickoff, home_price, home="Braga", away="Arouca"):
    books = [{"key": key, "markets": [{"key": "h2h", "outcomes": [
        {"name": home, "price": price}, {"name": "Draw", "price": 4.0},
        {"name": away, "price": 6.0}]}]} for key, price in
        (("pinnacle", home_price), ("smarkets", home_price + 0.05))]  # fmt: skip
    return {
        "id": eid,
        "commence_time": kickoff,
        "home_team": home,
        "away_team": away,
        "bookmakers": books,
    }


def step(history, upcoming, params, state):
    """Bet one unit on the home team at Pinnacle's price when it is below 2."""
    assert history and all(m.outcome is not None for m in history)
    assert isinstance(params, dict)  # the strategy's parameters
    found = []
    for m in upcoming:
        assert m.home_goals is None and m.away_goals is None
        price = m.odds["PS.pre.H"]
        bets = (betting.Bet(0, 1.0, "PS", price),) if price < 2.0 else ()
        found.append(betting.Forecast(m.key, (0.5, 0.3, 0.2), bets))
    return found, state


class Api:
    """A fake Odds API that counts its requests: those that cost credits, and the free ones."""

    def __init__(self):
        self.events = []
        self.scores = []
        self.asked = []
        self.free = 0

    def __call__(self, url, query):
        if url.endswith("/events"):
            self.free += 1
        else:
            self.asked.append(url.rsplit("/", 1)[1])
        return self.scores if url.endswith("/scores") else self.events


# Each tick reads a held league's matches for free, and looks at its history.
EVENTS_OK = {"the-odds-api/P1/events": "ok", "football-data/P1": "not due"}
PULLED = {**EVENTS_OK, "the-odds-api/P1/odds": "ok"}
NOT_DUE = {**EVENTS_OK, "the-odds-api/P1/odds": "not due"}


def _run(registry, store, now, api, monkeypatch):
    monkeypatch.setattr(betting, "step_for", lambda s: step)
    # The daily pull of each division has its own tests (test_season_files.py).
    monkeypatch.setattr(season_files, "divisions", lambda registry: [])
    return tick.run(registry, store, now, {}, odds=api)


def test_the_tick_bets_before_kick_off_settles_from_the_score_and_records_periods(
    tmp_path, monkeypatch
):
    s = _strategy()
    registry, store, api = _registry(s), Store(tmp_path), Api()
    _history(tmp_path)
    api.events = [
        _event("far", "2026-12-19T18:00:00Z", 2.5),  # 57 hours away: later
        _event("soon", "2026-12-18T08:00:00Z", 1.5),  # 23 hours away: now
        _event("gone", "2026-12-17T08:00:00Z", 1.5),
    ]  # kicked off: never
    report = _run(registry, store, T0, api, monkeypatch)
    assert report.actions == {f"strategies/{SID}": "acted"}
    # No score while no bet has started.
    assert report.pulls == PULLED
    assert store.last_action("strategies", SID) == T0
    assert store.pulls()[-1]["status"] == "ok" and store.pulls()[-1]["new"] == 3
    [line] = store.ledger("strategies", SID)
    assert line["decided"] == ["soon"] and line["settled"] == [] and line["returns"] == []
    assert line["bets"] == [{"event": "soon", "division": "P1",
                             "kickoff": "2026-12-18T08:00:00Z", "home": "Braga",
                             "away": "Arouca", "outcome": "H", "bookmaker": "PS",
                             "book": "pinnacle", "odds": 1.5, "stake": 1.0, "share": 0.02,
                             "quoted": T0.isoformat()}]  # fmt: skip
    # An hour on: the odds aren't due, so no match is quoted afresh, and no day has ended.
    report = _run(registry, store, T0 + timedelta(hours=1), api, monkeypatch)
    assert report.pulls == NOT_DUE
    assert report.actions == {f"strategies/{SID}": "nothing new"}
    assert api.asked == ["odds"]
    # After the match: the scores are pulled, the bet settles, and "far" is decided.
    api.scores = [{"id": "soon", "commence_time": "2026-12-18T08:00:00Z", "completed": True,
                   "home_team": "Braga", "away_team": "Arouca",
                   "scores": [{"name": "Braga", "score": "2"},
                              {"name": "Arouca", "score": "0"}]}]  # fmt: skip
    after = datetime(2026, 12, 18, 21, 7, tzinfo=UTC)
    report = _run(registry, store, after, api, monkeypatch)
    assert report.pulls == {**EVENTS_OK, "the-odds-api/P1/odds": "ok",
                            "the-odds-api/P1/scores": "ok"}  # fmt: skip
    line = store.ledger("strategies", SID)[-1]
    assert line["decided"] == ["far"] and line["bets"] == []
    assert line["settled"] == [{"event": "soon", "result": "H"}]
    assert line["returns"][0][:3] == ["2026-12-18T00:00:00+00:00", 0.0, 0.0]
    # The next morning: the day of the win ends. The scores aren't pulled with no bet open, and
    # the odds aren't either, because "far" was quoted the evening before.
    report = _run(registry, store, datetime(2026, 12, 19, 9, 7, tzinfo=UTC), api, monkeypatch)
    assert "the-odds-api/P1/scores" not in report.pulls
    line = store.ledger("strategies", SID)[-1]
    assert line["decided"] == []
    assert line["returns"] == [["2026-12-19T00:00:00+00:00", pytest.approx(0.02 * 0.5), 0.0,
                                pytest.approx(0.02)]]  # fmt: skip
    assert api.asked == ["odds", "odds", "scores"] and api.free == 4


def test_a_prelive_betting_strategy_pulls_nothing_and_a_price_strategy_is_not_sent_here(
    tmp_path, monkeypatch
):
    api = Api()
    registry = _registry(_strategy("prelive"))
    assert betting_paper.pull(registry, Store(tmp_path), T0, api) == {}
    assert betting_paper.active(registry, Store(tmp_path)) == []
    assert api.asked == []


def test_a_strategy_that_is_no_longer_live_settles_its_open_bets_and_places_no_new_one(
    tmp_path, monkeypatch
):
    """A demoted strategy's paper record ends with its last bet's return (#3942)."""
    registry, store, api = _registry(_strategy("prelive")), Store(tmp_path), Api()
    _history(tmp_path)
    bet = _open_bet(Store(tmp_path / "other"), kickoff="2026-12-18T08:00:00Z", odds=1.5)
    store.act_bets("strategies", SID, T0, [bet | {"share": 0.02}], ["m"], [], [])
    row = {"id": "new", "kickoff": "2026-12-19T18:00:00Z", "home": "Braga", "away": "Arouca",
           "books": {"pinnacle": [1.5, 4.0, 6.0]}}  # fmt: skip
    api.scores = [{"id": "m", "commence_time": "2026-12-18T08:00:00Z", "completed": True,
                   "home_team": "Braga", "away_team": "Arouca",
                   "scores": [{"name": "Braga", "score": "2"},
                              {"name": "Arouca", "score": "0"}]}]  # fmt: skip
    evening = datetime(2026, 12, 18, 21, 7, tzinfo=UTC)
    odds_api.save(tmp_path, odds_api.ODDS, "P1", [row], evening)  # a quote it would bet on
    report = _run(registry, store, evening, api, monkeypatch)
    assert report.actions == {f"strategies/{SID}": "acted"}
    line = store.ledger("strategies", SID)[-1]
    assert line["settled"] == [{"event": "m", "result": "H"}]
    assert line["bets"] == [] and line["decided"] == []
    assert api.asked == ["scores"] and api.free == 0  # it spends nothing on a new quote
    # The day of the result ends, so its return is recorded. Then nothing is left to do.
    morning = datetime(2026, 12, 19, 0, 7, tzinfo=UTC)
    assert _run(registry, store, morning, api, monkeypatch).actions != {}
    [last] = store.ledger("strategies", SID)[-1]["returns"]
    assert last[0] == "2026-12-19T00:00:00+00:00" and last[1] > 0
    assert _run(registry, store, morning + timedelta(hours=1), api, monkeypatch).actions == {}


def test_a_result_is_unrecorded_until_a_later_period_ends():
    end = ["2026-12-19T00:00:00+00:00", 0.0, 0.0, 0.0]
    settled = {"at": "2026-12-18T21:07:00+00:00", "settled": [{"event": "m"}], "returns": []}
    assert not closing.unrecorded([]) and closing.unrecorded([settled])
    assert not closing.unrecorded([settled, {"at": end[0], "settled": [], "returns": [end]}])
    late = settled | {"at": "2026-12-19T00:00:01+00:00"}
    assert closing.unrecorded([late, {"at": late["at"], "returns": [end]}])


def test_a_pull_with_no_key_is_skipped_and_tried_again_next_tick(tmp_path, monkeypatch):
    monkeypatch.delenv(odds_api.KEY, raising=False)
    store = Store(tmp_path)
    registry = _registry(_strategy())
    statuses = betting_paper.pull(registry, store, T0)
    skipped = "no key: set ODDS_API_KEY"
    assert statuses == {**NOT_DUE, "the-odds-api/P1/events": skipped}
    assert _last(store) is None
    assert store.pulls()[-1]["status"] == skipped
    assert tick.stale(store.pulls(), T0, statuses) == ["the-odds-api/P1/events"]  # #3596


def test_a_standing_pull_with_no_key_is_skipped_and_tried_again_next_tick(tmp_path, monkeypatch):
    monkeypatch.delenv(odds_api.KEY, raising=False)
    monkeypatch.setattr(betting_paper, "STANDING", {"AFL": timedelta(hours=6)})
    store, registry = Store(tmp_path), _registry(_strategy("prelive"))
    statuses = betting_paper.pull(registry, store, T0)
    assert statuses == {"the-odds-api/AFL/odds": "no key: set ODDS_API_KEY"}
    assert store.last_pull(betting_paper.source("AFL", odds_api.ODDS)) is None
    assert store.pulls()[-1]["status"] == "no key: set ODDS_API_KEY"


def test_a_failed_pull_is_logged_redacted_and_waits_for_its_interval(tmp_path, monkeypatch):
    monkeypatch.setenv(odds_api.KEY, "secret")
    store = Store(tmp_path)
    registry = _registry(_strategy())

    tried = []

    def broken(url, query):
        if url.endswith("/events"):
            return [_event("soon", "2026-12-18T08:00:00Z", 1.5)]
        tried.append(url)
        raise OSError("refused at ?apiKey=secret")

    failed = {**EVENTS_OK, "the-odds-api/P1/odds": "error: OSError: refused at ?apiKey=***"}
    assert betting_paper.pull(registry, store, T0, broken) == failed
    assert _last(store) == T0
    again = T0 + odds_schedule.RETRY_AFTER
    waits = betting_paper.pull(registry, store, again - timedelta(minutes=1), broken)
    assert waits == NOT_DUE
    assert tick.stale(store.pulls(), again, waits) == ["the-odds-api/P1/odds"]
    assert betting_paper.pull(registry, store, again, broken) == failed
    assert len(tried) == 2


def test_a_failed_read_of_the_events_is_logged_redacted_and_spends_no_credit(tmp_path, monkeypatch):
    monkeypatch.setenv(odds_api.KEY, "secret")
    store, registry, asked = Store(tmp_path), _registry(_strategy()), []

    def broken(url, query):
        asked.append(url)
        raise OSError("refused at ?apiKey=secret " + "x" * 400)

    statuses = betting_paper.pull(registry, store, T0, broken)
    status = statuses["the-odds-api/P1/events"]
    assert status.startswith("error: OSError: refused at ?apiKey=*** xxx") and len(status) == 300
    assert statuses["the-odds-api/P1/odds"] == "not due"
    assert [p["status"] for p in store.pulls()] == [status] and len(asked) == 1


def test_one_pull_quotes_a_round_and_a_league_with_no_near_match_costs_nothing(tmp_path):
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    friday = datetime(2026, 12, 18, 19, 0, tzinfo=UTC)
    saturday, sunday = friday + timedelta(hours=23), friday + timedelta(hours=47)
    api.events = [_event(str(k.day), k.isoformat(), 1.5) for k in (friday, saturday, sunday)]
    pulled = []
    for hour in range(72):  # hourly ticks from Thursday 09:07 to past the Sunday match
        now = T0 + timedelta(hours=hour)
        if betting_paper.pull(registry, store, now, api)["the-odds-api/P1/odds"] == "ok":
            pulled.append(now)
    # The first tick within 24 hours of Friday's match also quotes Saturday's, 47 hours ahead.
    # Sunday's is then over 48 hours away, so it gets its own pull.
    assert pulled == [datetime(2026, 12, day, 19 if day == 17 else 18, 7, tzinfo=UTC)
                      for day in (17, 19)]  # fmt: skip
    assert api.asked == ["odds", "odds"] and api.free == 72


def test_a_match_needs_a_quote_in_its_last_day_once():
    event = {"id": "m", "kickoff": (T0 + odds_schedule.PULL_WITHIN).isoformat()}
    assert odds_schedule.due([event], set(), None, T0)
    assert not odds_schedule.due([event], set(), None, T0 - timedelta(minutes=1))
    assert not odds_schedule.due([event], set(), None, T0 + odds_schedule.PULL_WITHIN)  # started
    assert not odds_schedule.due([event], {"m"}, None, T0)
    assert odds_schedule.due([event, {**event, "id": "n"}], {"m"}, None, T0)
    assert not odds_schedule.due([], set(), None, T0)
    assert odds_schedule.due([event], set(), T0 - odds_schedule.RETRY_AFTER, T0)
    just = T0 - odds_schedule.RETRY_AFTER + timedelta(minutes=1)
    assert not odds_schedule.due([event], set(), just, T0)
    assert odds_schedule.PULL_WITHIN < odds_schedule.DECIDE_WITHIN
    two = {"id": "m", "kickoff": (T0 + timedelta(hours=30)).isoformat()}
    assert not odds_schedule.due([two], set(), None, T0)
    assert odds_schedule.due([two], set(), None, T0, timedelta(hours=30))


def test_a_quote_counts_only_from_the_decision_window_on():
    edge = (T0 + odds_schedule.DECIDE_WITHIN).isoformat()
    late = (T0 + odds_schedule.DECIDE_WITHIN + timedelta(minutes=1)).isoformat()
    rows = [{"id": "in", "kickoff": edge, "pulled": T0.isoformat()},
            {"id": "early", "kickoff": late, "pulled": T0.isoformat()}]  # fmt: skip
    assert odds_schedule.quoted(rows) == {"in"}


def test_act_reports_no_code_and_an_error_without_a_match_file(tmp_path):
    s = _strategy()
    registry, store = _registry(s), Store(tmp_path)
    assert betting_paper.act(registry, store, s, T0, lambda _: None) == "no code"
    odds_api.save(tmp_path, odds_api.ODDS, "P1",
                  odds_api.quotes("P1", lambda u, q: [_event("e", "2026-12-18T19:00:00Z", 1.5)]),
                  T0)  # fmt: skip
    status = betting_paper.act(registry, store, s, T0, lambda _: step)
    assert status.startswith("error: FileNotFoundError: no match file")
    assert store.ledger("strategies", SID) == []

    def long_error(*_):
        raise ValueError("x" * 400)

    _history(tmp_path)
    status = betting_paper.act(registry, store, s, T0, lambda _: long_error)
    assert len(status) == 300  # a long error is cut to 300 characters


def test_a_fixture_keeps_the_shared_bookmakers_codes_and_the_others_keys():
    row = {"id": "e", "kickoff": "2026-08-01T19:30:00Z", "home": "H", "away": "A",
           "books": {"pinnacle": [1.5, 4.0, 6.0], "smarkets": [1.6, 4.1, 6.2]}}  # fmt: skip
    m = fixtures.fixture(row, "P1")
    assert m == betting.Match("P1", "2627", date(2026, 8, 1), "H", "A", None, None,
                              {"PS.pre.H": 1.5, "PS.pre.D": 4.0, "PS.pre.A": 6.0,
                               "smarkets.pre.H": 1.6, "smarkets.pre.D": 4.1,
                               "smarkets.pre.A": 6.2})  # fmt: skip
    assert m.blind() == m


def test_a_fixture_has_the_market_average_of_enough_bookmakers_without_exchanges():
    books = {"pinnacle": [1.5, 4.0, 6.0], "williamhill": [1.6, 3.8, 5.0],
             "betfred_uk": [1.7, 3.6, 5.5], "smarkets": [9.0, 9.0, 9.0]}  # fmt: skip
    row = {"id": "e", "kickoff": "2026-08-01T19:30:00Z", "home": "H", "away": "A",
           "books": books}  # fmt: skip
    m = fixtures.fixture(row, "P1")
    assert m.three_way("Avg", football.PRE) == pytest.approx((1.6, 3.8, 5.5))
    del books["betfred_uk"]  # two bookmakers and an exchange: too few for an average
    assert fixtures.fixture(row, "P1").three_way("Avg", football.PRE) is None


def _picky(history, upcoming, params, state):
    """Forecast only a match whose quote has a market average, as a rule that reads Avg does.

    It bets on the home team with Betfred, which football-data doesn't have.
    """
    del history, params
    return [betting.Forecast(m.key, (0.5, 0.3, 0.2), (betting.Bet(0, 1.0, "betfred_uk", 1.5),))
            for m in upcoming if m.three_way("Avg", football.PRE)], state  # fmt: skip


def test_act_reports_the_quoted_matches_that_the_strategy_gave_no_forecast_for(tmp_path):
    s = _strategy()
    registry, store = _registry(s), Store(tmp_path)
    _history(tmp_path)
    full = {"id": "full", "commence_time": "2026-12-18T19:00:00Z", "home_team": "Braga",
            "away_team": "Arouca", "bookmakers": [
                {"key": key, "markets": [{"key": "h2h", "outcomes": [
                    {"name": "Braga", "price": 1.5}, {"name": "Draw", "price": 4.0},
                    {"name": "Arouca", "price": 6.0}]}]}
                for key in ("pinnacle", "williamhill", "betfred_uk")]}  # fmt: skip
    events = [full, _event("thin", "2026-12-18T20:00:00Z", 1.5),
              _event("bare", "2026-12-18T21:00:00Z", 1.5)]  # fmt: skip
    odds_api.save(tmp_path, odds_api.ODDS, "P1", odds_api.quotes("P1", lambda u, q: events), T0)
    status = betting_paper.act(registry, store, s, T0, lambda found: _picky if found is s else None)
    assert status == "acted; no forecast for 2 of 3 quoted matches"
    [line] = store.ledger("strategies", SID)
    assert line["decided"] == ["full", "thin", "bare"]
    # A bookmaker with no football-data code keeps its Odds API key.
    assert [(b["bookmaker"], b["book"]) for b in line["bets"]] == [("betfred_uk", "betfred_uk")]


@pytest.mark.parametrize(("kickoff", "code"), [
    (datetime(2026, 7, 1, tzinfo=UTC), "2627"),
    (datetime(2026, 6, 30, tzinfo=UTC), "2526"),
    (datetime(2099, 12, 1, tzinfo=UTC), "9900"),
])  # fmt: skip
def test_season_starts_on_the_first_of_july(kickoff, code):
    assert matches.season(kickoff, "E0") == code


@pytest.mark.parametrize("month", [3, 9])
@pytest.mark.parametrize("division", ["AFL", "ATP"])
def test_an_afl_or_atp_season_is_the_year_as_in_its_match_rows(month, division):
    assert matches.season(datetime(2027, month, 1, tzinfo=UTC), division) == "2027"


def _bet(event, placed, odds=2.0, share=0.1, outcome="H"):
    return {"at": placed, "bets": [{"event": event, "odds": odds, "share": share,
                                    "outcome": outcome}]}  # fmt: skip


def test_periods_stake_each_bet_at_its_day_s_bankroll_and_pay_bills_on_idle_cash():
    day = datetime(2026, 1, 5, tzinfo=UTC)
    ledger = [
        _bet("a", (day + timedelta(hours=10)).isoformat()),
        {"at": (day + timedelta(days=1, hours=3)).isoformat(), "settled": [
            {"event": "a", "result": "H"}]},
        _bet("b", (day + timedelta(days=1, hours=5)).isoformat(), outcome="A"),
        {"at": (day + timedelta(days=2, hours=3)).isoformat(), "settled": [
            {"event": "b", "result": "D"}]},
    ]  # fmt: skip
    bills = [
        {
            "time": (day - timedelta(days=3)).isoformat(),
            "seen_at": (day - timedelta(days=3)).isoformat(),
            "values": {"value": 3.6},
        }
    ]
    rows = betting_paper.periods(ledger, day + timedelta(days=3, hours=1), bills)
    bill = 3.6 / 100 / 360
    assert [r[0] for r in rows] == [(day + timedelta(days=k)).isoformat() for k in (1, 2, 3)]
    assert [r[2] for r in rows] == pytest.approx([bill] * 3)
    # Day 1: 0.1 staked, 0.9 idle. Day 2: "a" wins 0.1, "b" stakes 0.1 of the new bankroll.
    r1 = 0.9 * bill
    e1 = 1 + r1
    r2 = (0.1 * 1.0 + (e1 - 0.1 - 0.1 * e1) * bill) / e1
    e2 = e1 * (1 + r2)
    r3 = (-0.1 * e1 + (e2 - 0.1 * e1) * bill) / e2
    assert [r[1] for r in rows] == pytest.approx([r1, r2, r3])
    assert [r[3] for r in rows] == pytest.approx([0.1, (0.1 + 0.1 * e1) / e1, 0.1 * e1 / e2])


def test_periods_need_a_ledger_and_a_full_day():
    assert betting_paper.periods([], T0) == []
    assert betting_paper.periods([_bet("a", T0.isoformat())], T0 + timedelta(hours=1)) == []
    midnight = datetime(2026, 12, 18, tzinfo=UTC)  # a tick at 00:00 UTC ends the day
    assert [r[0] for r in betting_paper.periods([_bet("a", T0.isoformat())], midnight)] == [
        midnight.isoformat()
    ]


def test_a_settled_event_is_settled_once_and_an_unscored_bet_stays_open(tmp_path):
    store = Store(tmp_path)
    ledger = [{"at": T0.isoformat(), "bets": [
        {"event": "x", "division": "P1"}, {"event": "x", "division": "P1"},
        {"event": "y", "division": "P1"}]}]  # fmt: skip
    odds_api.save(tmp_path, odds_api.SCORES, "P1", [
        {"id": "x", "home_goals": 1, "away_goals": 1},
        {"id": "z", "home_goals": 0, "away_goals": 2}], T0)  # fmt: skip
    assert betting_paper.settle(store, ledger, T0) == [{"event": "x", "result": "D"}]
    odds_api.save(tmp_path, odds_api.SCORES, "P1", [
        {"id": "y", "home_goals": 0, "away_goals": 2}], T0)  # fmt: skip
    assert betting_paper.settle(store, ledger, T0) == [{"event": "x", "result": "D"},
                                                   {"event": "y", "result": "A"}]  # fmt: skip
    done = [*ledger, {"at": T0.isoformat(), "settled": [{"event": "x", "result": "D"}]}]
    assert [b["event"] for b in betting_paper.open_bets(done)] == ["y"]


def test_a_betting_strategy_s_paper_part_comes_from_its_periods(tmp_path, monkeypatch):
    s = _strategy()
    registry, store = _registry(s), Store(tmp_path)
    store.act_bets("strategies", SID, T0, [], ["e"], [], [["2026-12-17T00:00:00+00:00", 0.1, 0]])
    seen = []
    part = contract_paper.part_of([{"returns": [[f"2026-12-{d}T00:00:00+00:00", r, 0.0]
                                                for d, r in ((14, 0.01), (15, -0.02),
                                                             (16, 0.03))]}])  # fmt: skip
    monkeypatch.setattr(contract_paper, "part_of", lambda ledger: seen.append(ledger) or part)
    counted = []
    monkeypatch.setattr(closing, "numbers", lambda ledger: counted.append(ledger) or [("CLV", "x")])
    found = contract_paper.paper(registry, "strategies", s, store, None)
    assert seen[0][0]["decided"] == ["e"]
    assert counted == [store.ledger("strategies", SID)]
    assert found.numbers == (*part.numbers, ("CLV", "x"))  # the close follows the return
    monkeypatch.setattr(contract_paper, "part_of", lambda ledger: None)
    assert contract_paper.paper(registry, "strategies", s, store, None) is None


def test_the_registry_check_spends_no_credit(tmp_path, monkeypatch):
    from tests.test_check_registry import check_registry

    assert check_registry.no_odds("https://x", {}) == []
    report = _run(_registry(_strategy()), Store(tmp_path), T0, check_registry.no_odds, monkeypatch)
    assert report.pulls == NOT_DUE
    assert report.actions == {f"strategies/{SID}": "nothing new"}


def test_the_edge_of_the_window_is_decided_and_the_default_stake_is_one_percent(tmp_path):
    s = Strategy(SID, "Test", "A test betting rule.", "quarterly", "live", ("P1",), (), {},
                 benchmark="cash")  # fmt: skip
    registry, store = _registry(s), Store(tmp_path)
    _history(tmp_path)
    edge = (T0 + odds_schedule.DECIDE_WITHIN).isoformat()
    now = _event("now", T0.isoformat(), 1.5)  # it starts at the tick's time, so it is too late
    rows = odds_api.quotes("P1", lambda u, q: [now, _event("edge", edge, 1.5)])
    odds_api.save(tmp_path, odds_api.ODDS, "P1", rows, T0)
    events, bets, missed = betting_paper.decide(registry, store, s, T0, step, set())
    assert events == ["edge"] and missed == 0
    assert bets[0]["share"] == betting.UNIT_STAKE


def test_scores_are_pulled_when_any_strategy_on_the_league_has_a_started_bet(tmp_path):
    first, second = _strategy(), Strategy("other", "Other", "Another rule.", "quarterly",
                                          "live", ("P1",), (), {}, benchmark="cash")  # fmt: skip
    registry = _registry(first)
    registry.strategies["other"] = second
    store = Store(tmp_path)
    store.act_bets("strategies", SID, T0, [{"event": "x", "division": "P1",
                                            "kickoff": T0.isoformat()}], ["x"], [], [])  # fmt: skip
    api = Api()
    statuses = betting_paper.pull(registry, store, T0, api)  # kick-off is now: started
    assert statuses == {**EVENTS_OK, "the-odds-api/P1/odds": "not due",
                        "the-odds-api/P1/scores": "ok"}  # fmt: skip


def test_the_scores_of_an_open_bet_are_pulled_once_in_their_interval(tmp_path):
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    _open_bet(store, kickoff=T0.isoformat())
    key, again = "the-odds-api/P1/scores", T0 + betting_paper.SCORES_EVERY
    assert betting_paper.pull(registry, store, T0, api)[key] == "ok"
    early = again - timedelta(minutes=1)
    assert betting_paper.pull(registry, store, early, api)[key] == "not due"
    assert betting_paper.pull(registry, store, again, api)[key] == "ok"
    assert api.asked == ["scores", "scores"]


CLOSE_KICKOFF = "2026-12-17T20:00:00Z"  # an open bet's kick-off in the tests of the close


def _last(store):
    return store.last_pull(betting_paper.source("P1", odds_api.ODDS))


def _open_bet(store, event="m", kickoff=CLOSE_KICKOFF, outcome="H", odds=1.8):
    bet = {"event": event, "division": "P1", "kickoff": kickoff, "home": "Braga",
           "away": "Arouca", "outcome": outcome, "bookmaker": "PS", "odds": odds}  # fmt: skip
    store.act_bets("strategies", SID, T0, [bet], [event], [], [])
    return bet


def _quote(root, pulled, kickoff=CLOSE_KICKOFF, books=None, event="m"):
    books = books or {"pinnacle": [1.7, 4.0, 5.5], "williamhill": [1.75, 3.8, 5.0],
                      "betfair_ex_uk": [1.9, 4.2, 6.0]}  # fmt: skip
    row = {"id": event, "kickoff": kickoff, "home": "Braga", "away": "Arouca", "books": books}
    odds_api.save(root, odds_api.ODDS, "P1", [row], pulled)


def test_the_closing_pull_comes_once_in_the_hour_before_an_open_bet_s_kick_off(tmp_path):
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    _open_bet(store)
    kickoff = datetime.fromisoformat(CLOSE_KICKOFF)
    last = kickoff - timedelta(hours=2, minutes=53)  # a pull at 17:07
    store.pulled(betting_paper.source("P1", odds_api.ODDS), last)
    # 18:07: the kick-off is 1 hour 53 minutes away, so no closing pull yet.
    early = kickoff - timedelta(hours=1, minutes=53)
    assert betting_paper.pull(registry, store, early, api) == NOT_DUE
    # 19:07: the kick-off is in the next hour, and the last pull was before that hour.
    near = kickoff - timedelta(minutes=53)
    assert betting_paper.pull(registry, store, near, api) == PULLED
    assert api.asked == ["odds"]
    # A tick later in the same hour finds the closing pull made.
    later = kickoff - timedelta(minutes=10)
    assert betting_paper.pull(registry, store, later, api) == NOT_DUE


def test_a_pull_already_in_the_hour_before_kick_off_is_the_closing_pull(tmp_path):
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    _open_bet(store)
    kickoff = datetime.fromisoformat(CLOSE_KICKOFF)
    store.pulled(betting_paper.source("P1", odds_api.ODDS), kickoff - closing.CLOSE_WITHIN)
    now = kickoff - timedelta(minutes=30)
    assert betting_paper.pull(registry, store, now, api) == NOT_DUE
    assert not closing.due(store, _last(store), "P1", [], now)  # no open bet: no pull
    # A bet whose kick-off is now has started: its close is past, even with no pull logged.
    started = [{"event": "x", "kickoff": now.isoformat()}]
    assert not closing.due(Store(tmp_path / "new"), None, "P1", started, now)


def test_the_closing_pull_follows_a_moved_kick_off(tmp_path):
    store = Store(tmp_path)
    bet = _open_bet(store)
    moved = "2026-12-18T20:00:00Z"  # a day later than the bet's own kick-off
    first = datetime(2026, 12, 17, 12, 7, tzinfo=UTC)
    _quote(tmp_path, first, kickoff=moved)
    store.pulled(betting_paper.source("P1", odds_api.ODDS), first)
    old_close = datetime(2026, 12, 17, 19, 7, tzinfo=UTC)
    assert not closing.due(store, _last(store), "P1", [bet], old_close)
    new_close = datetime(2026, 12, 18, 19, 7, tzinfo=UTC)
    assert closing.due(store, _last(store), "P1", [bet], new_close)
    # With no pull logged at all, a bet in its last hour is due too.
    assert closing.due(
        Store(tmp_path / "new"), _last(Store(tmp_path / "new")), "P1", [bet], old_close
    )


def test_a_bet_closes_at_its_last_quote_before_kick_off_over_the_rule_s_bookmakers(tmp_path):
    store = Store(tmp_path)
    _open_bet(store)
    _open_bet(store, outcome="A")  # the other side of the same event closes too
    kickoff = datetime.fromisoformat(CLOSE_KICKOFF)
    _quote(tmp_path, kickoff - timedelta(hours=4), books={"pinnacle": [1.6, 4.0, 6.0]})
    _quote(tmp_path, kickoff - timedelta(minutes=53))
    _quote(tmp_path, kickoff, books={"pinnacle": [1.2, 8.0, 15.0]})  # at kick-off: in play
    _quote(tmp_path, kickoff + timedelta(minutes=7), books={"pinnacle": [1.1, 9.0, 20.0]})
    ledger = store.ledger("strategies", SID)
    assert closing.close(store, ledger, kickoff - timedelta(minutes=1)) == []
    home, away = closing.close(store, ledger, kickoff + timedelta(minutes=7))
    from open_familyoffice.betting import odds

    fair, _ = odds.probabilities((1.7, 4.0, 5.5))
    # The exchange's 1.9 isn't a bookmaker that a rule bets with, and the in-play quote is late.
    assert home == {"event": "m", "outcome": "H", "bookmaker": "WH", "odds": 1.75,
                    "quoted": (kickoff - timedelta(minutes=53)).isoformat(),
                    "shin": pytest.approx(fair[0])}  # fmt: skip
    assert (away["outcome"], away["bookmaker"], away["odds"]) == ("A", "PS", 5.5)
    assert away["shin"] == pytest.approx(fair[2])
    # Once recorded, a bet doesn't close again, and the bets after it still close.
    store.act_bets("strategies", SID, kickoff, [], [], [], [], [home])
    later = kickoff + timedelta(hours=2)
    assert closing.close(store, store.ledger("strategies", SID), later) == [away]
    store.act_bets("strategies", SID, later, [], [], [], [], [away])
    assert closing.close(store, store.ledger("strategies", SID), later) == []


def test_two_bets_on_one_side_of_one_event_share_one_closing_record(tmp_path):
    store = Store(tmp_path)
    _open_bet(store)
    _open_bet(store)
    after = datetime.fromisoformat(CLOSE_KICKOFF) + timedelta(hours=1)
    assert len(closing.close(store, store.ledger("strategies", SID), after)) == 1


def test_a_bet_with_no_quote_before_kick_off_or_no_pinnacle_closes_with_gaps(tmp_path):
    store = Store(tmp_path)
    bet = _open_bet(store)
    after = datetime.fromisoformat(CLOSE_KICKOFF) + timedelta(hours=1)
    [record] = closing.close(store, store.ledger("strategies", SID), after)
    assert record == {"event": "m", "outcome": "H", "bookmaker": None, "odds": None,
                      "quoted": None, "shin": None}  # fmt: skip
    row = {"id": "m", "kickoff": CLOSE_KICKOFF, "pulled": T0.isoformat(),
           "books": {"williamhill": [1.75, 3.8, 5.0], "ladbrokes_uk": [1.0, 3.0, 5.0],
                     "smarkets": [1.9, 4.0, 6.0]}}  # fmt: skip
    record = closing.record(bet, row)
    assert (record["bookmaker"], record["odds"], record["shin"]) == ("WH", 1.75, None)
    assert record["quoted"] == T0.isoformat()
    row["books"] = {"smarkets": [1.9, 4.0, 6.0]}  # only an exchange: no bookmaker's price
    assert closing.record(bet, row)["odds"] is None


def test_the_tick_records_the_close_at_the_first_tick_after_kick_off(tmp_path, monkeypatch):
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    _history(tmp_path)
    api.events = [_event("soon", "2026-12-18T19:00:00Z", 1.5)]
    first = datetime(2026, 12, 17, 19, 7, tzinfo=UTC)  # the first tick within 24 hours
    assert _run(registry, store, first, api, monkeypatch).pulls == PULLED
    quiet = datetime(2026, 12, 18, 16, 7, tzinfo=UTC)  # quoted already, and not its last hour
    assert _run(registry, store, quiet, api, monkeypatch).pulls == NOT_DUE
    api.events = [_event("soon", "2026-12-18T19:00:00Z", 1.45)]
    close_tick = datetime(2026, 12, 18, 18, 7, tzinfo=UTC)
    report = _run(registry, store, close_tick, api, monkeypatch)
    assert report.pulls == PULLED  # the closing pull
    after = datetime(2026, 12, 18, 19, 7, tzinfo=UTC)
    report = _run(registry, store, after, api, monkeypatch)
    assert report.actions == {f"strategies/{SID}": "acted"}
    [closed] = store.ledger("strategies", SID)[-1]["closed"]
    assert (closed["odds"], closed["quoted"]) == (1.45, close_tick.isoformat())


def _ledger_with_closes():
    bets = [{"event": e, "outcome": "H", "odds": o} for e, o in
            (("w", 2.0), ("l", 1.5), ("open", 1.8), ("noclose", 3.0))]  # fmt: skip
    closed = [{"event": "w", "outcome": "H", "odds": 1.9, "shin": 0.55},
              {"event": "l", "outcome": "H", "odds": 1.4, "shin": None},
              {"event": "noclose", "outcome": "H", "odds": None, "shin": None},
              {"event": "open", "outcome": "H", "odds": 1.7, "shin": 0.6}]  # fmt: skip
    settled = [{"event": "w", "result": "H"}, {"event": "l", "result": "A"},
               {"event": "noclose", "result": "H"}]  # fmt: skip
    return [
        {"at": T0.isoformat(), "bets": bets},
        {"at": (T0 + DAY).isoformat(), "closed": closed, "settled": settled},
    ]


DAY = timedelta(days=1)


def betting_paper_clv(ledger):
    return dict(closing.numbers(ledger))["Closing line value"]


def test_closing_numbers_set_the_close_and_clv_beside_the_return():
    rows = closing.numbers(_ledger_with_closes())
    ledger = _ledger_with_closes()
    ledger[1]["closed"][1]["shin"] = 0.6666666666666666  # 1.5 × 2/3 − 1 = 0: no beat
    clv = (2.0 * 0.55 - 1 + 1.5 * 0.6666666666666666 - 1) / 2
    assert (
        betting_paper_clv(ledger) == f"mean CLV {clv:+.2%} across 2 bets (50.0% beat closing line)"
    )
    assert rows == [
        ("Return a unit staked, at the price taken", "+66.67% over 3 settled bets"),
        (
            "Return a unit staked, at the best closing price",
            "-5.00% over 2 bets (+0.00% at the price taken)",
        ),
        ("Closing line value", "mean CLV +10.00% across 1 bets (100.0% beat closing line)"),
    ]


def test_closing_numbers_need_a_settled_bet_and_skip_rows_with_no_close():
    ledger = _ledger_with_closes()
    assert closing.numbers(ledger[:1]) == []
    for c in ledger[1]["closed"]:
        c["odds"] = c["shin"] = None
    assert closing.numbers(ledger) == [
        ("Return a unit staked, at the price taken", "+66.67% over 3 settled bets")
    ]


def test_lines_written_before_the_close_existed_still_close_and_count(tmp_path):
    bet = {"event": "m", "division": "P1", "kickoff": CLOSE_KICKOFF, "home": "Braga",
           "away": "Arouca", "outcome": "H", "bookmaker": "PS", "odds": 1.8}  # fmt: skip
    old = [{"at": T0.isoformat(), "bets": [bet], "decided": ["m"], "settled": []}]  # no "closed"
    after = datetime.fromisoformat(CLOSE_KICKOFF) + timedelta(hours=1)
    [record] = closing.close(Store(tmp_path), old, after)
    assert record["event"] == "m" and record["odds"] is None
    old.append({"at": after.isoformat(), "settled": [{"event": "m", "result": "H"}]})
    assert closing.numbers(old) == [
        ("Return a unit staked, at the price taken", "+80.00% over 1 settled bets")
    ]


def test_a_standing_division_is_pulled_at_its_own_interval(tmp_path, monkeypatch):
    monkeypatch.setattr(betting_paper, "STANDING", {"AFL": timedelta(hours=6)})
    api, store = Api(), Store(tmp_path)
    registry = _registry(_strategy("prelive"))
    key = "the-odds-api/AFL/odds"
    assert betting_paper.pull(registry, store, T0, api) == {key: "ok"}
    assert betting_paper.pull(registry, store, T0 + timedelta(hours=5), api) == {key: "not due"}
    assert betting_paper.pull(registry, store, T0 + timedelta(hours=6), api) == {key: "ok"}
    assert api.asked == ["odds", "odds"]


def test_a_held_standing_division_is_pulled_at_its_interval_and_for_a_quote(tmp_path, monkeypatch):
    monkeypatch.setattr(betting_paper, "STANDING", {"P1": timedelta(hours=6)})
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    assert betting_paper.pull(registry, store, T0, api) == PULLED  # its interval, with no match
    api.events = [_event("soon", (T0 + timedelta(hours=20)).isoformat(), 1.5)]
    assert betting_paper.pull(registry, store, T0 + timedelta(hours=2), api) == NOT_DUE
    quote = T0 + odds_schedule.RETRY_AFTER  # 3 hours on: the match needs its quote
    assert betting_paper.pull(registry, store, quote, api) == PULLED
    assert betting_paper.pull(registry, store, quote + timedelta(hours=5), api) == NOT_DUE
    assert betting_paper.pull(registry, store, quote + timedelta(hours=6), api) == PULLED


def _settled_at(at, *results):
    return {"at": at.isoformat(), "settled": [{"event": e, "result": r} for e, r in results]}


def test_every_bet_that_settles_in_one_day_counts():
    day = datetime(2026, 1, 5, tzinfo=UTC)
    noon = (day + timedelta(hours=12)).isoformat()
    ledger = [_bet("lost", noon, share=0.05), _bet("won", noon), _bet("too", noon, odds=3.0),
              _settled_at(day + timedelta(hours=20), ("lost", "A"), ("won", "H"),
                          ("too", "H"))]  # fmt: skip
    [row] = betting_paper.periods(ledger, day + DAY)
    assert row[1] == pytest.approx(-0.05 + 0.1 * 1.0 + 0.1 * 2.0)
    assert row[3] == pytest.approx(0.25)


def test_a_bet_placed_or_settled_at_midnight_counts_once_on_the_day_that_starts():
    day = datetime(2026, 1, 5, tzinfo=UTC)
    ledger = [{"at": day.isoformat()}, _bet("a", (day + DAY).isoformat()),
              _settled_at(day + 2 * DAY, ("a", "H"))]  # fmt: skip
    rows = betting_paper.periods(ledger, day + 4 * DAY)
    assert [r[1] for r in rows] == pytest.approx([0.0, 0.0, 0.1, 0.0])
    assert [r[3] for r in rows] == pytest.approx([0.0, 0.1, 0.1, 0.0])


def test_an_account_that_lost_everything_earns_and_stakes_nothing():
    day = datetime(2026, 1, 5, tzinfo=UTC)
    ledger = [_bet("a", day.isoformat(), share=1.0), _settled_at(day, ("a", "A")),
              _bet("b", (day + DAY).isoformat())]  # fmt: skip
    old = (day - DAY).isoformat()
    bills = [{"time": old, "seen_at": old, "values": {"value": 3.6}}]
    rows = betting_paper.periods(ledger, day + 3 * DAY, bills)
    assert [(r[1], r[3]) for r in rows] == [(-1.0, 1.0), (0.0, 0.0), (0.0, 0.0)]


def test_a_failing_division_is_logged_and_the_other_divisions_still_pull(tmp_path, monkeypatch):
    monkeypatch.setenv("ODDS_API_KEY", "secret-odds-key")
    monkeypatch.setattr(betting_paper, "STANDING", {"AFL": timedelta(hours=6)})
    registry, store, api = _registry(_strategy()), Store(tmp_path), Api()
    # A corrupt odds file for P1 raises JSONDecodeError inside _pull_division.
    corrupt = tmp_path / "odds" / "P1.jsonl"
    corrupt.parent.mkdir(parents=True)
    corrupt.write_text("{truncated", encoding="utf-8")
    statuses = betting_paper.pull(registry, store, T0, api)
    assert statuses["the-odds-api/P1/odds"].startswith("error: JSONDecodeError:")
    assert statuses["the-odds-api/AFL/odds"] == "ok"
    logged = [p for p in store.pulls() if p["symbol"] == "P1/odds"]
    assert logged[-1]["status"] == statuses["the-odds-api/P1/odds"]

    # Secrets in an unexpected division error are redacted and capped at 300 chars.
    def boom(*_args):
        raise RuntimeError("secret-odds-key " + "x" * 400)

    monkeypatch.setattr(odds_api, "read", boom)
    failed = betting_paper.pull(registry, store, T0, api)
    msg = failed["the-odds-api/P1/odds"]
    assert "secret-odds-key" not in msg and len(msg) == 300
    assert msg.startswith("error: RuntimeError:")


def test_at_start_division_pulls_and_continues_to_next_division(tmp_path, monkeypatch):
    # Ensure AT_START (ATP) delegates to at_start.pull and continues to later divisions.
    monkeypatch.setattr(
        betting_paper, "STANDING", {"ATP": timedelta(hours=24), "AFL": timedelta(hours=6)}
    )
    atp_ticker = Ticker("ATP", "ATP", betting.MARKET, "ESPN", True, "USD",
                        (Source("espn-tennis", "ATP"),))  # fmt: skip
    s = Strategy("atp-live", "ATP", "ATP rule.", "quarterly", "live", ("ATP",), (), {},
                 benchmark="cash")  # fmt: skip
    registry = Registry({}, {"ATP": atp_ticker}, {"atp-live": s}, {})
    store = Store(tmp_path)
    calls: list[tuple[str, dict[str, str]]] = []

    def get(url, query):
        calls.append((url, dict(query)))
        if url == odds_api.LIST:
            return [{"key": "tennis_atp_open", "active": True}]
        if url.endswith("/events"):
            return [{"id": "m1", "commence_time": (T0 + timedelta(minutes=30)).isoformat()}]
        if "tennis_atp_open" in url:
            return []
        return []

    seasons_called: list[int] = []
    statuses = betting_paper.pull(
        registry, store, T0, get, seasons=lambda y: seasons_called.append(y) or {"events": []}
    )
    assert statuses["the-odds-api/ATP/events"] == "ok"
    assert statuses["the-odds-api/ATP/odds"] == "ok"
    assert statuses["espn-tennis/ATP"] == "ok"
    assert statuses["the-odds-api/AFL/odds"] == "ok"
    assert seasons_called == [T0.year]


def test_the_history_of_a_held_division_is_read_with_each_source_s_reader(
    tmp_path, monkeypatch
):  # #4372
    seen = []
    monkeypatch.setattr(history, "pull", lambda _s, *args: seen.append(args) or "ok")
    registry = _registry(_strategy())
    statuses = betting_paper.pull(registry, Store(tmp_path), T0, lambda _url, _query: [])
    assert seen == [("P1", T0, afl.season_rows, football.fetch)]
    assert statuses["football-data/P1"] == "ok"
