"""Tests of a betting rule that decides at the start of a match, at the closing price (#3982)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.betting import betting, contract_paper
from open_familyoffice.betting.betting_checks import score_reports
from open_familyoffice.data import atp, odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import at_start, closing
from open_familyoffice.paper_trading import betting as paper
from open_familyoffice.sports import matches
from open_familyoffice.store.store import Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2026, 3, 10, 9, 7, tzinfo=UTC)  # a tick
HOUR = timedelta(hours=1)
SID = "atp-test"
DUBAI, DOHA = "tennis_atp_dubai", "tennis_atp_qatar_open"


def _row(day, home="Ann Alpha", away="Bob Beta", won=1, ended=atp.COMPLETED, full_sets=2,
         kickoff=None, odds=None, division="ATP"):  # fmt: skip
    return {"division": division, "season": day[:4], "date": day, "kickoff": kickoff,
            "home": home, "away": away, "home_goals": won, "away_goals": 1 - won, "ended": ended,
            "full_sets": full_sets,
            "odds": odds or {"PS.closing.H": 1.5, "PS.closing.A": 2.7}}  # fmt: skip


def _favourite(history, upcoming, params, state):
    """Back the home player at Pinnacle's price now."""
    assert all(m.quote("PS", football.PRE) for m in history if m.division == "ATP")
    return [betting.Forecast(m.key, (0.7, 0.0, 0.3), (betting.Bet(0, 1.0, "PS", q[0]),))
            for m in upcoming if (q := m.quote("PS", football.PRE))], state  # fmt: skip


def test_a_match_decided_at_its_start_has_its_closing_price_as_the_price_now():
    match = matches.from_row(_row("2026-03-01", odds={"PS.pre.H": 9.0, "PS.closing.H": 1.5,
                                                      "B365.closing.A": 2.5}))  # fmt: skip
    assert match.at_start
    assert match.odds == {"PS.pre.H": 1.5, "PS.closing.H": 1.5, "B365.pre.A": 2.5,
                          "B365.closing.A": 2.5}  # fmt: skip
    assert match.blind().odds == {"PS.pre.H": 1.5, "B365.pre.A": 2.5}
    other = matches.from_row(_row("2026-03-01", division="AFL"))
    assert not other.at_start and set(other.odds) == {"PS.closing.H", "PS.closing.A"}
    assert other.blind().odds == {}


@pytest.mark.parametrize("sets", [3, 5, None])
def test_a_rule_sees_the_most_sets_of_a_match_before_it_starts(sets):
    match = matches.from_row({**_row("2026-03-01"), "best_of": sets})
    assert match.best_of == match.blind().best_of == sets
    assert betting._oracle_probe([], [match.blind()], date(2026, 3, 1))


def test_a_row_that_does_not_give_the_most_sets_has_none():
    assert matches.from_row(_row("2026-03-01")).best_of is None


def test_a_replay_at_the_start_bets_at_the_closing_price_with_no_closing_line_value():
    played = [matches.from_row(_row(f"2026-03-0{d}", won=d % 2)) for d in range(1, 7)]
    rep = betting.replay(played, _favourite, {"bookmaker": "PS"})
    assert rep.bets == 6 and rep.oracle_caught and rep.clvs == ()
    assert rep.unit_pnls == pytest.approx((0.5, -1.0) * 3)
    assert len(rep.closing_log) == 6  # the forecasts are still scored against the closing price
    metrics, checks = score_reports(rep)
    assert "clv" not in metrics and "closing line value" not in {c.name for c in checks}


def test_the_look_ahead_probe_fails_when_a_rule_sees_the_result_or_how_the_match_ended():
    match = matches.from_row(_row("2026-03-01", ended=atp.RETIRED, full_sets=1))
    blind = match.blind()
    day = date(2026, 3, 1)
    assert betting._oracle_probe([], [blind], day)
    leaks = ({"home_goals": 1}, {"away_goals": 0}, {"ended": atp.RETIRED}, {"full_sets": 1},
             {"odds": match.odds})  # fmt: skip
    for leak in leaks:
        seen = betting.Match(**{**vars(blind), **leak})
        assert not betting._oracle_probe([], [seen], day)
    played = [matches.from_row(_row(f"2026-03-0{d}")) for d in (1, 2)]
    assert not betting.replay(played, _favourite, {}, feed_blind=lambda m: m).oracle_caught


def _registry(status="live"):
    s = Strategy(SID, "Test", "A test rule.", "daily", status, ("ATP",), (),
                 {"unit_stake": 0.02}, benchmark="cash")  # fmt: skip
    ds = Dataset("espn-tennis", "ESPN", "Matches", "ESPN", "https://www.espn.com/", "free",
                 ("daily",), "free", "derived")  # fmt: skip
    ticker = Ticker("ATP", "ATP", "sports betting", "f", True, "USD", (at_start.RESULTS,))
    return Registry({"espn-tennis": ds}, {"ATP": ticker}, {SID: s}, {})


class Api:
    """A fake Odds API with two active tournaments. It keeps the paid requests."""

    def __init__(self, **events):
        self.events = {DUBAI: [], DOHA: []} | events
        self.paid = []

    def __call__(self, url, query):
        if url == odds_api.LIST:
            return [{"key": key, "active": True} for key in self.events]
        sport, endpoint = url.rsplit("/", 2)[1:]
        if endpoint != "events":
            self.paid.append((sport, endpoint))
        return self.events[sport]


def _event(eid, start, home="Bob Beta", away="Ann Alpha"):
    outcomes = [{"name": home, "price": 2.7}, {"name": away, "price": 1.5}]
    return {"id": eid, "commence_time": start.isoformat(), "home_team": home, "away_team": away,
            "bookmakers": [{"key": "pinnacle", "markets": [{"key": "h2h",
                                                            "outcomes": outcomes}]}]}  # fmt: skip


class Espn:
    """A fake of ``atp.pull``, which keeps the seasons asked for and saves its rows."""

    def __init__(self, monkeypatch, *rows):
        self.rows, self.asked = list(rows), []
        monkeypatch.setattr(atp, "pull", self)

    def __call__(self, root, years, *, get, clock):
        assert get == "get-season"
        self.asked.append(list(years))
        football.save(root, "ATP", self.rows, clock())


def _tick(registry, store, now, api):
    return paper.pull(registry, store, now, api, "get-season")


OK = {"the-odds-api/ATP/events": "ok", "the-odds-api/ATP/odds": "ok", "espn-tennis/ATP": "ok"}
IDLE = {**OK, "the-odds-api/ATP/odds": "not due", "espn-tennis/ATP": "not due"}


def test_a_match_is_decided_in_its_last_hour_from_a_pull_of_its_tournament_only(
    tmp_path, monkeypatch
):
    registry, store = _registry(), Store(tmp_path)
    espn = Espn(monkeypatch, _row("2026-03-01"))
    start = T0 + timedelta(minutes=90)
    api = Api(**{DUBAI: [_event("d", start)], DOHA: [_event("q", T0 + 5 * HOUR)]})
    assert _tick(registry, store, T0, api) == IDLE
    assert api.paid == [] and espn.asked == []
    now = T0 + HOUR
    assert _tick(registry, store, now, api) == OK
    assert api.paid == [(DUBAI, "odds")] and espn.asked == [[2026]]
    s = registry.strategies[SID]
    assert paper.act(registry, store, s, now, lambda _: _favourite) == "acted"
    [line] = store.ledger("strategies", SID)
    [bet] = line["bets"]
    # The sides are those of the ATP rows, so the side "H" is the player that the rule backed.
    assert (bet["home"], bet["away"], bet["outcome"], bet["odds"]) == (
        "Ann Alpha", "Bob Beta", "H", 1.5)  # fmt: skip
    assert line["decided"] == ["d"]
    # A second tick in the same hour finds the quote, so it spends nothing.
    later = now + timedelta(minutes=10)
    assert _tick(registry, store, later, api) == IDLE and len(api.paid) == 1
    # After the start there is no closing pull, no closing record and no scores pull.
    after = now + HOUR
    assert _tick(registry, store, after, api) == IDLE and len(api.paid) == 1
    assert closing.close(store, store.ledger("strategies", SID), after) == []


def test_a_quote_from_before_the_last_hour_decides_nothing(tmp_path, monkeypatch):
    registry, store = _registry(), Store(tmp_path)
    Espn(monkeypatch, _row("2026-03-01"))
    monkeypatch.setattr(paper, "STANDING", {"ATP": 24 * HOUR})
    api = Api(**{DUBAI: [_event("d", T0 + HOUR + timedelta(minutes=1))]})
    assert _tick(registry, store, T0, api)["the-odds-api/ATP/odds"] == "ok"
    assert api.paid == [(DUBAI, "odds"), (DOHA, "odds")]  # the standing pull reads them all
    s = registry.strategies[SID]
    paper.act(registry, store, s, T0, lambda _: _favourite)
    assert all(line["decided"] == [] for line in store.ledger("strategies", SID))
    # The match is now in its last hour, and the early quote doesn't count.
    now = T0 + timedelta(minutes=30)
    assert _tick(registry, store, now, api)["the-odds-api/ATP/odds"] == "ok"
    assert api.paid[2:] == [(DUBAI, "odds")]


def test_the_edges_of_the_last_hour():
    def soon(start, done=()):
        event = {"id": "e", "sport": DUBAI, "kickoff": start.isoformat()}
        return at_start.starting([event], done, T0)

    assert soon(T0 + HOUR) == {DUBAI}
    assert soon(T0 + HOUR + timedelta(seconds=1)) == soon(T0) == set()
    assert soon(T0 + HOUR, {"e"}) == set()


def _bet(event="e", start=T0, book="PS", outcome="H", **more):
    return {"event": event, "division": "ATP", "kickoff": start.isoformat(), "home": "Ann Alpha",
            "away": "Bob Beta", "outcome": outcome, "bookmaker": book, "odds": 1.5,
            "share": 0.1} | more  # fmt: skip


def test_the_results_are_pulled_for_a_start_or_a_started_bet_and_not_more_often(
    tmp_path, monkeypatch
):
    store, espn = Store(tmp_path), Espn(monkeypatch)

    def pull(bets, soon, now):
        return at_start.pull_results(store, bets, soon, now, "get-season")

    assert pull([], False, T0) == pull([_bet(start=T0 + HOUR)], False, T0) == "not due"
    assert pull([_bet()], False, T0) == "ok"  # it starts now
    every = at_start.RESULTS_EVERY
    assert pull([_bet()], True, T0 + every - timedelta(minutes=1)) == "not due"
    assert pull([], True, T0 + every) == "ok"
    december = _bet(start=datetime(2025, 12, 31, 23, tzinfo=UTC))
    assert pull([december], False, T0 + 2 * every) == "ok"
    assert espn.asked == [[2026], [2026], [2025, 2026]]
    assert [p["status"] for p in store.pulls()] == ["ok"] * 3


def test_a_failed_pull_of_the_results_is_logged_and_waits(tmp_path, monkeypatch):
    def broken(*_, **__):
        raise OSError("down " + "x" * 400)

    monkeypatch.setattr(atp, "pull", broken)
    store = Store(tmp_path)
    status = at_start.pull_results(store, [_bet()], False, T0, "get-season")
    assert status.startswith("error: OSError: down x") and len(status) == 300
    assert store.pulls()[-1]["status"] == status
    assert at_start.pull_results(store, [_bet()], False, T0 + HOUR, "get-season") == "not due"


def _settle(tmp_path, bets, *rows, now=T0 + 72 * HOUR):
    football.save(tmp_path, "ATP", list(rows), now)
    return at_start.settle(Store(tmp_path), bets, now)


@pytest.mark.parametrize(("ended", "full_sets", "won", "result", "void", "unit"), [
    (atp.COMPLETED, 2, 1, "H", [], 0.5),
    (atp.COMPLETED, 2, 0, "A", [], -1.0),
    (atp.RETIRED, 1, 0, "A", [], -1.0),
    (atp.RETIRED, 0, 0, "A", ["PS"], 0.0),
    (atp.WALKOVER, 0, 1, "H", ["PS"], 0.0),
])  # fmt: skip
def test_a_bet_settles_from_espn_s_row_by_its_bookmaker_s_rule(
    tmp_path, ended, full_sets, won, result, void, unit
):
    found = _settle(tmp_path, [_bet()], _row("2026-03-10", won=won, ended=ended,
                                             full_sets=full_sets))  # fmt: skip
    assert found == {"e": {"event": "e", "result": result, "void": void}}
    day = datetime(2026, 3, 10, tzinfo=UTC)
    ledger = [{"at": day.isoformat(), "bets": [_bet()]},
              {"at": (day + 3 * HOUR).isoformat(), "settled": list(found.values())}]  # fmt: skip
    [row] = paper.periods(ledger, day + 24 * HOUR)
    assert row[1] == pytest.approx(0.1 * unit)
    text = f"{unit:+.2%} over 1 settled bets"
    assert closing.numbers(ledger) == [("Return a unit staked, at the price taken", text)]


def test_two_bookmakers_void_one_match_by_their_own_rules(tmp_path):
    bets = [_bet(book="B365"), _bet(book="PS"), _bet(book="B365", outcome="A")]
    found = _settle(tmp_path, bets, _row("2026-03-10", ended=atp.RETIRED, full_sets=1))
    assert found == {"e": {"event": "e", "result": "H", "void": ["B365"]}}
    void = closing.voided([{"at": "x"}, {"settled": [found["e"], {"event": "f", "result": "H"}]}])
    assert void == {("e", "B365")}
    assert [closing.unit_return(b, "H", void) for b in bets] == [0.0, 0.5, 0.0]


def test_a_bet_finds_its_match_by_the_names_in_any_order_and_the_nearest_start(tmp_path):
    bets = [_bet(home="Zhang Zhizhen", away="Félix Auger-Aliassime")]

    def at(hours, won, **more):
        start = T0 + timedelta(hours=hours)
        return _row(start.date().isoformat(), "Felix Auger Aliassime", "Zhizhen Zhang", won,
                    kickoff=start.isoformat(), **more)  # fmt: skip

    # ESPN's home player is the bet's away player, so ESPN's home win is the bet's "A".
    assert _settle(tmp_path / "a", bets, at(1, 1), at(47, 0))["e"]["result"] == "A"
    assert _settle(tmp_path / "b", bets, at(1, 0), at(47, 1))["e"]["result"] == "H"
    assert _settle(tmp_path / "c", bets, at(-13, 1), at(49, 1)) == {}  # too early, and too late
    assert _settle(tmp_path / "d", bets, at(-12, 1))["e"]["result"] == "A"
    assert _settle(tmp_path / "e", bets, at(48, 1))["e"]["result"] == "A"
    other = _row("2026-03-10", "Felix Auger-Aliassime", "Bob Beta")
    second = _row("2026-03-10", "Ann Alpha", "Zhizhen Zhang")
    assert _settle(tmp_path / "f", bets, other, second) == {}  # one shared player isn't enough
    # With no start time, the date must be the bet's or at most two days later.
    for day, known in ((9, False), (10, True), (12, True), (13, False)):
        row = _row(f"2026-03-{day:02d}")
        assert bool(_settle(tmp_path / f"g{day}", [_bet()], row)) == known
    assert at_start.settle(Store(tmp_path / "none"), [], T0) == {}


def test_a_tick_settles_an_open_bet_of_a_strategy_that_is_not_live(tmp_path, monkeypatch):
    registry, store = _registry("prelive"), Store(tmp_path)
    espn = Espn(monkeypatch, _row("2026-03-10"))
    store.act_bets("strategies", SID, T0 - HOUR, [_bet()], ["e"], [], [])
    api = Api()
    assert _tick(registry, store, T0, api) == {"the-odds-api/ATP/odds": "not due",
                                               "espn-tennis/ATP": "ok"}  # fmt: skip
    assert api.paid == [] and espn.asked == [[2026]]
    ledger = store.ledger("strategies", SID)
    settled = paper.settle(store, ledger, T0)
    assert settled == [{"event": "e", "result": "H", "void": []}]
    store.act_bets("strategies", SID, T0, [], [], settled, [])
    assert paper.open_bets(store.ledger("strategies", SID)) == []
    assert contract_paper.part_of(store.ledger("strategies", SID)) is None  # too few periods


def test_a_standing_pull_with_no_strategy_reads_no_results(tmp_path, monkeypatch):
    espn = Espn(monkeypatch)
    monkeypatch.setattr(paper, "STANDING", {"ATP": 24 * HOUR})
    store, api = Store(tmp_path), Api()
    assert _tick(_registry("prelive"), store, T0, api) == {"the-odds-api/ATP/odds": "ok"}
    assert api.paid == [(DUBAI, "odds"), (DOHA, "odds")] and espn.asked == []


def test_the_source_of_the_results_is_the_atp_ticker_s():
    assert Source("espn-tennis", "ATP") == at_start.RESULTS
    assert {"ATP"} == matches.AT_START


def test_a_bet_with_no_row_yet_does_not_hold_up_the_next_one(tmp_path):
    bets = [_bet("waits", home="Carl Gamma"), _bet("done")]
    assert set(_settle(tmp_path, bets, _row("2026-03-10"))) == {"done"}


def test_of_two_rows_as_near_as_each_other_the_first_kept_settles_the_bet(tmp_path):
    rows = [_row((T0 + gap).date().isoformat(), won=won, kickoff=(T0 + gap).isoformat())
            for gap, won in ((-12 * HOUR, 0), (12 * HOUR, 1))]  # fmt: skip
    assert _settle(tmp_path, [_bet()], *rows)["e"]["result"] == "A"


def test_the_tick_goes_on_to_the_divisions_after_one_that_decides_at_the_start(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(paper, "STANDING", {"ATP": 24 * HOUR, "AFL": 6 * HOUR})
    api = Api(aussierules_afl=[])
    assert _tick(_registry("prelive"), Store(tmp_path), T0, api) == {
        "the-odds-api/ATP/odds": "ok", "the-odds-api/AFL/odds": "ok"}  # fmt: skip
