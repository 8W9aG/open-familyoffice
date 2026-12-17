"""Tests for the paper trade of a betting strategy in the hourly tick (#3252)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import betting, contract_paper, tick
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import betting as betting_paper
from open_familyoffice.store import Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2026, 12, 17, 9, 7, tzinfo=UTC)  # a Thursday tick
SID = "flb-test"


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
    """A fake Odds API that counts its requests."""

    def __init__(self):
        self.events = []
        self.scores = []
        self.asked = []

    def __call__(self, url, query):
        self.asked.append(url.rsplit("/", 1)[1])
        return self.events if url.endswith("/odds") else self.scores


def _run(registry, store, now, api, monkeypatch):
    monkeypatch.setattr(betting, "step_for", lambda s: step)
    return tick.run(registry, store, now, {}, odds=api)


def test_the_tick_bets_before_kick_off_settles_from_the_score_and_records_periods(
    tmp_path, monkeypatch
):
    s = _strategy()
    registry, store, api = _registry(s), Store(tmp_path), Api()
    _history(tmp_path)
    api.events = [
        _event("far", "2026-12-19T18:00:00Z", 2.5),  # 57 hours away: later
        _event("soon", "2026-12-18T19:00:00Z", 1.5),  # 34 hours away: now
        _event("gone", "2026-12-17T08:00:00Z", 1.5),
    ]  # kicked off: never
    report = _run(registry, store, T0, api, monkeypatch)
    assert report.actions == {f"strategies/{SID}": "acted"}
    assert report.pulls == {"the-odds-api/P1/odds": "ok"}  # no score while no bet has started
    assert store.last_action("strategies", SID) == T0
    assert store.pulls()[-1]["status"] == "ok" and store.pulls()[-1]["new"] == 3
    [line] = store.ledger("strategies", SID)
    assert line["decided"] == ["soon"] and line["settled"] == [] and line["returns"] == []
    assert line["bets"] == [{"event": "soon", "division": "P1",
                             "kickoff": "2026-12-18T19:00:00Z", "home": "Braga",
                             "away": "Arouca", "outcome": "H", "bookmaker": "PS",
                             "book": "pinnacle", "odds": 1.5, "stake": 1.0, "share": 0.02,
                             "quoted": T0.isoformat()}]  # fmt: skip
    # An hour on: the odds aren't due, so no match is quoted afresh, and no day has ended.
    report = _run(registry, store, T0 + timedelta(hours=1), api, monkeypatch)
    assert report.pulls == {"the-odds-api/P1/odds": "not due"}
    assert report.actions == {f"strategies/{SID}": "nothing new"}
    assert api.asked == ["odds"]
    # After the match: the scores are pulled, the bet settles, and "far" is decided.
    api.scores = [{"id": "soon", "commence_time": "2026-12-18T19:00:00Z", "completed": True,
                   "home_team": "Braga", "away_team": "Arouca",
                   "scores": [{"name": "Braga", "score": "2"},
                              {"name": "Arouca", "score": "0"}]}]  # fmt: skip
    after = datetime(2026, 12, 18, 21, 7, tzinfo=UTC)
    report = _run(registry, store, after, api, monkeypatch)
    assert report.pulls == {"the-odds-api/P1/odds": "ok", "the-odds-api/P1/scores": "ok"}
    line = store.ledger("strategies", SID)[-1]
    assert line["decided"] == ["far"] and line["bets"] == []
    assert line["settled"] == [{"event": "soon", "result": "H"}]
    assert line["returns"] == [["2026-12-18T00:00:00+00:00", 0.0, 0.0]]
    # The next morning: the day of the win ends. The scores aren't pulled with no bet open.
    report = _run(registry, store, datetime(2026, 12, 19, 9, 7, tzinfo=UTC), api, monkeypatch)
    assert "the-odds-api/P1/scores" not in report.pulls
    line = store.ledger("strategies", SID)[-1]
    assert line["decided"] == []  # "far" is quoted afresh, and was decided once already
    assert line["returns"] == [["2026-12-19T00:00:00+00:00", pytest.approx(0.02 * 0.5), 0.0]]
    assert api.asked == ["odds", "odds", "scores", "odds"]


def test_a_prelive_betting_strategy_pulls_nothing_and_a_price_strategy_is_not_sent_here(
    tmp_path, monkeypatch
):
    api = Api()
    registry = _registry(_strategy("prelive"))
    assert betting_paper.pull(registry, Store(tmp_path), T0, api) == {}
    assert betting_paper.live(registry) == []
    assert api.asked == []


def test_a_pull_with_no_key_is_skipped_and_tried_again_next_tick(tmp_path, monkeypatch):
    monkeypatch.delenv(odds_api.KEY, raising=False)
    store = Store(tmp_path)
    registry = _registry(_strategy())
    statuses = betting_paper.pull(registry, store, T0)
    assert statuses == {"the-odds-api/P1/odds": "skipped: no ODDS_API_KEY"}
    assert store.last_pull(betting_paper.source("P1", odds_api.ODDS)) is None
    assert store.pulls()[-1]["status"] == "skipped: no ODDS_API_KEY"


def test_a_failed_pull_is_logged_redacted_and_waits_for_its_interval(tmp_path, monkeypatch):
    monkeypatch.setenv(odds_api.KEY, "secret")
    store = Store(tmp_path)
    registry = _registry(_strategy())

    def broken(url, query):
        raise OSError("refused at ?apiKey=secret")

    statuses = betting_paper.pull(registry, store, T0, broken)
    assert statuses == {"the-odds-api/P1/odds": "error: OSError: refused at ?apiKey=***"}
    assert store.last_pull(betting_paper.source("P1", odds_api.ODDS)) == T0
    later = T0 + betting_paper.ODDS_EVERY - timedelta(minutes=1)
    assert betting_paper.pull(registry, store, later, broken) == {"the-odds-api/P1/odds": "not due"}
    stale = tick.stale(store.pulls(), later, statuses)
    assert stale == ["the-odds-api/P1/odds"]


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


def test_a_fixture_keeps_the_shared_bookmakers_codes_and_the_others_keys():
    row = {"id": "e", "kickoff": "2026-08-01T19:30:00Z", "home": "H", "away": "A",
           "books": {"pinnacle": [1.5, 4.0, 6.0], "smarkets": [1.6, 4.1, 6.2]}}  # fmt: skip
    m = betting_paper.fixture(row, "P1")
    assert m == betting.Match("P1", "2627", date(2026, 8, 1), "H", "A", None, None,
                              {"PS.pre.H": 1.5, "PS.pre.D": 4.0, "PS.pre.A": 6.0,
                               "smarkets.pre.H": 1.6, "smarkets.pre.D": 4.1,
                               "smarkets.pre.A": 6.2})  # fmt: skip
    assert m.blind() == m


@pytest.mark.parametrize(("kickoff", "code"), [
    (datetime(2026, 7, 1, tzinfo=UTC), "2627"),
    (datetime(2026, 6, 30, tzinfo=UTC), "2526"),
    (datetime(2099, 12, 1, tzinfo=UTC), "9900"),
])  # fmt: skip
def test_season_starts_on_the_first_of_july(kickoff, code):
    assert betting_paper.season(kickoff) == code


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
    assert betting_paper.settle(store, ledger) == [{"event": "x", "result": "D"}]
    odds_api.save(tmp_path, odds_api.SCORES, "P1", [
        {"id": "y", "home_goals": 0, "away_goals": 2}], T0)  # fmt: skip
    assert betting_paper.settle(store, ledger) == [{"event": "x", "result": "D"},
                                                   {"event": "y", "result": "A"}]  # fmt: skip
    done = [*ledger, {"at": T0.isoformat(), "settled": [{"event": "x", "result": "D"}]}]
    assert [b["event"] for b in betting_paper.open_bets(done)] == ["y"]


def test_a_betting_strategy_s_paper_part_comes_from_its_periods(tmp_path, monkeypatch):
    s = _strategy()
    registry, store = _registry(s), Store(tmp_path)
    store.act_bets("strategies", SID, T0, [], ["e"], [], [["2026-12-17T00:00:00+00:00", 0.1, 0]])
    seen = []
    monkeypatch.setattr(contract_paper, "part_of", lambda ledger: seen.append(ledger) or "part")
    assert contract_paper.paper(registry, "strategies", s, store, None) == "part"
    assert seen[0][0]["decided"] == ["e"]


def test_the_registry_check_spends_no_credit(tmp_path, monkeypatch):
    from tests.test_check_registry import check_registry

    assert check_registry.no_odds("https://x", {}) == []
    report = _run(_registry(_strategy()), Store(tmp_path), T0, check_registry.no_odds, monkeypatch)
    assert report.pulls == {"the-odds-api/P1/odds": "ok"}
    assert report.actions == {f"strategies/{SID}": "nothing new"}


def test_the_edge_of_the_window_is_decided_and_the_default_stake_is_one_percent(tmp_path):
    s = Strategy(SID, "Test", "A test betting rule.", "quarterly", "live", ("P1",), (), {},
                 benchmark="cash")  # fmt: skip
    registry, store = _registry(s), Store(tmp_path)
    _history(tmp_path)
    edge = (T0 + betting_paper.DECIDE_WITHIN).isoformat()
    rows = odds_api.quotes("P1", lambda u, q: [_event("edge", edge, 1.5)])
    odds_api.save(tmp_path, odds_api.ODDS, "P1", rows, T0)
    events, bets = betting_paper.decide(registry, store, s, T0, step, set())
    assert events == ["edge"]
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
    assert statuses == {"the-odds-api/P1/odds": "ok", "the-odds-api/P1/scores": "ok"}
