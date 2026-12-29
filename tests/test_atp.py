"""ESPN's ATP matches as match rows, their sides, and the settlement of a match that ends early.

The replies here are made up, in the shape of ESPN's scoreboard (#3930).
"""

# Reads data: units

from __future__ import annotations

import io
import json
import random
from dataclasses import replace
from datetime import UTC, date, datetime

import pytest
from click.testing import CliRunner

from open_familyoffice import draw as d
from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.cli import main
from open_familyoffice.data import atp
from open_familyoffice.data.markets import football
from open_familyoffice.sports import matches
from open_familyoffice.units import Source

PULLED = datetime(2026, 12, 24, 9, tzinfo=UTC)


def _player(name, games, won, order):
    return {"order": order, "homeAway": "home" if order == 1 else "away", "winner": won,
            "athlete": {"displayName": name},
            "linescores": [{"value": float(g)} for g in games]}  # fmt: skip


def _found(winner="Alexei Popyrin", loser="Christopher O'Connell", games=((6, 4), (6, 7), (7, 6)),
           status="STATUS_FINAL", at="2024-01-02T03:10Z", known=True, turn=False,
           name="Round 1"):  # fmt: skip
    """One of ESPN's competitions, with the winner first, or second with ``turn``."""
    sides = [_player(winner, [g[0] for g in games], True, 1),
             _player(loser, [g[1] for g in games], False, 2)]  # fmt: skip
    out = {"date": at, "timeValid": known, "status": {"type": {"name": status}},
           "competitors": sides[::-1] if turn else sides}  # fmt: skip
    return out | ({"round": {"displayName": name}} if name else {})


def _event(*found, name="Brisbane International", key="1-2024", slug="mens-singles"):
    return {"id": key, "name": name, "season": {"year": 2024}, "date": "2023-12-31T05:00Z",
            "endDate": "2024-01-08T04:59Z",
            "groupings": [{"grouping": {"slug": "womens-singles"},
                           "competitions": [_found("Iga Swiatek", "Coco Gauff")]},
                          {"grouping": {"slug": slug}, "competitions": list(found)}]}  # fmt: skip


def _rows(*found, **event):
    return atp.rows({"events": [_event(*found, **event)]})


def test_a_finished_match_gives_one_row_with_its_result_sets_and_time():
    assert _rows(_found()) == [{
        "division": "ATP", "season": "2024", "date": "2024-01-02",
        "kickoff": "2024-01-02T03:10:00+00:00", "home": "Alexei Popyrin",
        "away": "Christopher O'Connell", "home_goals": 1, "away_goals": 0,
        "home_games": [6, 6, 7], "away_games": [4, 7, 6], "ended": "completed", "full_sets": 3,
        "tournament": "Brisbane International", "round": "Round 1", "odds": {},
    }]  # fmt: skip


@pytest.mark.parametrize("turn", [False, True])
@pytest.mark.parametrize("status", list(atp.ENDED))
def test_the_sides_are_the_same_whatever_the_result(status, turn):
    one, two = "Alexei Popyrin", "Christopher O'Connell"
    [won] = _rows(_found(one, two, status=status, turn=turn))
    [lost] = _rows(_found(two, one, status=status, turn=turn))
    assert (won["home"], won["away"]) == (lost["home"], lost["away"]) == (one, two)
    assert football.key(won) == football.key(lost)
    assert (won["home_goals"], won["away_goals"]) == (1, 0)
    assert (lost["home_goals"], lost["away_goals"]) == (0, 1)
    assert won["home_games"] == lost["away_games"] == [6, 6, 7]


def test_the_sides_ignore_accents_and_case_and_break_a_tie_by_the_name_itself():
    assert atp.words("João O'Sousa-Vera Jr.") == ("joao", "o", "sousa", "vera", "jr")
    assert atp.sides("Émile Z", "adam b") == ("adam b", "Émile Z")
    assert atp.sides("Fabio B", "Émile Z") == ("Émile Z", "Fabio B")
    assert atp.sides("Joao S", "João S") == atp.sides("João S", "Joao S") == ("Joao S", "João S")


@pytest.mark.parametrize(("at", "known", "kickoff"), [
    ("2024-01-02T05:00Z", True, None),  # midnight in New York in winter: ESPN's placeholder
    ("2024-01-02T04:00Z", True, "2024-01-02T04:00:00+00:00"),  # 23:00 in New York
    ("2024-01-02T05:30Z", True, "2024-01-02T05:30:00+00:00"),
    ("2024-01-02T17:00Z", True, "2024-01-02T17:00:00+00:00"),  # noon in New York
    ("2024-01-02T03:10Z", False, None),  # ESPN says that the time isn't valid
])  # fmt: skip
def test_a_placeholder_time_keeps_the_date_only(at, known, kickoff):
    [row] = _rows(_found(at=at, known=known))
    assert (row["date"], row["kickoff"]) == ("2024-01-02", kickoff)


def test_a_match_with_no_valid_flag_has_no_time():
    found = _found()
    del found["timeValid"]
    assert _rows(found)[0]["kickoff"] is None


def test_a_match_is_left_out_without_a_result_two_players_or_a_winner():
    no_winner = _found()
    no_winner["competitors"][0]["winner"] = False
    alone = _found()
    alone["competitors"].pop()
    unnamed = _found()
    del unnamed["competitors"][1]["athlete"]
    nameless = _found()
    nameless["competitors"][1]["athlete"] = {}
    bad = (_found(status="STATUS_SCHEDULED"), no_winner, alone, unnamed, nameless)
    assert _rows(*bad) == []
    assert len(_rows(*bad, _found())) == 1  # the match after them is still read


@pytest.mark.parametrize(("day", "kept"), [
    ("2023-12-24", True), ("2023-12-23", False), ("2024-01-15", True), ("2024-01-16", False),
    ("1900-01-03", False), ("2050-01-03", False),
])  # fmt: skip
def test_a_match_dated_over_a_week_outside_its_tournament_is_left_out(day, kept):
    assert len(_rows(_found(at=f"{day}T12:00Z"))) == kept


def test_only_the_mens_singles_are_read_and_a_reply_can_be_empty():
    assert _rows(_found(), slug="mens-doubles") == []
    assert atp.rows({}) == []
    assert atp.rows({"events": [{"id": "1", "name": "x"}]}) == []


def test_a_match_listed_twice_is_kept_once():
    first = _found()
    later = _found(at="2024-01-03T03:10Z", games=((6, 0), (6, 0)))
    assert [r["date"] for r in _rows(first, later)] == ["2024-01-02"]  # the same round
    final = _found(at="2024-01-07T03:10Z", name="Final")
    assert len(_rows(first, final)) == 2  # they met again, such as after a group stage
    events = [_event(first), _event(_found(games=((6, 0), (6, 0))), name="Other", key="2-2024")]
    [row] = atp.rows({"events": events})  # the same day in two tournaments: the first is kept
    assert row["tournament"] == "Brisbane International"
    assert len(atp.rows({"events": [_event(first), _event(later, key="2-2024")]})) == 2


def test_a_match_with_no_round_or_sets_still_gives_a_row():
    found = _found(status="STATUS_WALKOVER", name=None)
    for side in found["competitors"]:
        del side["linescores"]
    [row] = _rows(found)
    assert row["round"] is None and row["ended"] == "walkover"
    assert row["home_games"] == row["away_games"] == [] and row["full_sets"] == 0


@pytest.mark.parametrize(("games", "full"), [
    ([(6, 4)], 1), ([(4, 6)], 1), ([(7, 5)], 1), ([(7, 6)], 1), ([(6, 7)], 1), ([(9, 7)], 1),
    ([(6, 5)], 0), ([(5, 3)], 0), ([(5, 2)], 0), ([(6, 6)], 0), ([(8, 7)], 0),
    ([(6, 3), (2, 1)], 1),
])  # fmt: skip
def test_full_sets_counts_the_sets_played_to_their_end(games, full):
    assert _rows(_found(games=games, status="STATUS_RETIRED"))[0]["full_sets"] == full


def test_a_renamed_player_takes_his_own_name():
    [row] = _rows(_found("Lizette Cabrera", "Alexei Popyrin"))
    assert (row["home"], row["away"], row["away_goals"]) == ("Alexei Popyrin", "Victor Hanescu", 1)


def test_a_quote_takes_the_sides_of_the_match_rows():
    row = {"id": "x", "home": "Christopher O'Connell", "away": "Alexei Popyrin",
           "books": {"pinnacle": [2.3, None, 1.7]}}  # fmt: skip
    turned = atp.quote(row)
    assert turned == {"id": "x", "home": "Alexei Popyrin", "away": "Christopher O'Connell",
                      "books": {"pinnacle": [1.7, None, 2.3]}}  # fmt: skip
    assert atp.quote(turned) == turned
    assert row["books"] == {"pinnacle": [2.3, None, 1.7]}  # the stored row is not changed
    renamed = atp.quote({**row, "home": "Rogerio Dutra da Silva"})
    assert (renamed["home"], renamed["away"]) == ("Alexei Popyrin", "Rogerio Dutra Silva")


def _match(ended, full_sets=0, won=1):
    return matches.from_row({"division": "ATP", "season": "2024", "date": "2024-01-02",
                             "home": "A", "away": "B", "home_goals": won, "away_goals": 1 - won,
                             "ended": ended, "full_sets": full_sets,
                             "odds": {"PS.closing.H": 1.5, "PS.closing.A": 2.7}})  # fmt: skip


@pytest.mark.parametrize(("ended", "full_sets", "pinnacle", "bet365"), [
    (atp.COMPLETED, 0, False, False), (atp.COMPLETED, 2, False, False),
    (atp.RETIRED, 0, True, True), (atp.RETIRED, 1, False, True),
    (atp.DEFAULTED, 0, True, True), (atp.DEFAULTED, 1, False, True),
    (atp.WALKOVER, 0, True, True), (atp.WALKOVER, 2, True, True),
])  # fmt: skip
def test_a_match_that_ends_early_is_void_by_the_bookmaker_s_rule(
    ended, full_sets, pinnacle, bet365
):
    match = _match(ended, full_sets)
    assert (match.void("PS"), match.void("Avg"), match.void("B365")) == (pinnacle, pinnacle, bet365)
    assert betting.payoff(match, 0, 1.5, "PS") == (0.0 if pinnacle else 0.5)
    assert betting.payoff(match, 2, 1.5, "PS") == (0.0 if pinnacle else -1.0)
    assert betting.payoff(match, 0, 1.5, "B365") == (0.0 if bet365 else 0.5)


def test_an_atp_match_is_two_way_and_a_rule_never_sees_how_it_ended():
    match = _match(atp.RETIRED, 1)
    assert match.two_way and match.outcome == 0
    assert (match.ended, match.full_sets) == ("retired", 1)
    blind = match.blind()
    assert (blind.ended, blind.full_sets, blind.outcome) == (atp.COMPLETED, 0, None)
    football_row = {"division": "E0", "season": "2425", "date": "2024-08-16", "home": "A",
                    "away": "B"}  # fmt: skip
    plain = matches.from_row(football_row)
    assert (plain.ended, plain.full_sets) == (atp.COMPLETED, 0)


def _back_home(history, upcoming, params, state):
    return [betting.Forecast(m.key, (0.7, 0.0, 0.3), (betting.Bet(0, 1.0, "PS", 1.5),))
            for m in upcoming], state  # fmt: skip


def _replay(ended, full_sets=0):
    played = [_match(atp.COMPLETED, 2),
              replace(_match(ended, full_sets, won=0), played=date(2024, 1, 3))]  # fmt: skip
    return betting.replay(played, _back_home, {}, capital=1000.0, unit_stake=0.1)


def test_a_void_bet_returns_the_stake_in_a_replay_and_pays_no_margin():
    void, stands = _replay(atp.RETIRED, 0), _replay(atp.RETIRED, 1)
    assert void.unit_pnls == pytest.approx((0.5, 0.0))
    assert stands.unit_pnls == pytest.approx((0.5, -1.0))
    assert void.returns[1] == 0.0 and stands.returns[1] == pytest.approx(-0.1)
    assert 0 < void.costs < stands.costs
    # The benchmarks settle by the same rule, at the bookmaker whose prices they take.
    assert void.random_rois[1] == void.favourite_rois[1] == 0.0
    assert stands.random_rois[1] == pytest.approx((-1.0 + 1.7) / 2)
    assert stands.favourite_rois[1] == -1.0
    assert [p for _, p in void.pool_outcomes[2:]] == [0.0, 0.0]
    assert [p for _, p in stands.pool_outcomes[2:]] == pytest.approx([-1.0, 1.7])


@pytest.mark.parametrize(("book", "void"), [("PS", False), ("B365", True)])
def test_a_replay_settles_by_the_rule_of_the_bet_s_own_bookmaker(book, void):
    odds = {f"{b}.pre.{side}": p for b in ("PS", "B365") for side, p in (("H", 1.5), ("A", 2.7))}
    won = replace(_match(atp.COMPLETED, 2), odds=odds)
    lost = replace(_match(atp.RETIRED, 1, won=0), odds=odds, played=date(2024, 1, 3))

    def step(history, upcoming, params, state):
        bets = (betting.Bet(0, 1.0, book, 1.5),)
        return [betting.Forecast(m.key, (0.7, 0.0, 0.3), bets) for m in upcoming], state

    rep = betting.replay([won, lost], step, {"bookmaker": book}, capital=1000.0, unit_stake=0.1)
    assert rep.unit_pnls == pytest.approx((0.5, 0.0 if void else -1.0))
    assert rep.random_rois[1] == pytest.approx(0.0 if void else 0.35)
    assert rep.favourite_rois[1] == (0.0 if void else -1.0)
    assert [p for _, p in rep.pool_outcomes[2:]] == pytest.approx([0.0, 0.0] if void else [-1, 1.7])
    margin = 1 - 1 / (1 / 1.5 + 1 / 2.7)  # about the vig on one bet
    assert (rep.costs < 100 * margin * 1.5) == void  # a void bet pays no margin


def test_prices_with_no_margin_are_still_a_quote():
    fair = replace(_match(atp.COMPLETED, 2), odds={"PS.pre.H": 2.0, "PS.pre.A": 2.0})
    assert betting._pre_prices(fair, "PS") == ("PS", (2.0, 2.0))


def test_a_set_that_only_one_player_has_is_not_counted():
    found = _found(games=((6, 4), (3, 1)), status="STATUS_RETIRED")
    found["competitors"][1]["linescores"].pop()
    [row] = _rows(found)
    assert (row["home_games"], row["away_games"], row["full_sets"]) == ([6, 3], [4], 1)


def test_a_walkover_scores_no_forecast_and_a_retirement_does():
    assert len(_replay(atp.WALKOVER).model_log) == 1
    assert len(_replay(atp.RETIRED).model_log) == 2


def test_fetch_asks_for_one_season_with_a_generic_agent_and_caps_the_reply(monkeypatch):
    opened, caps = [], []

    def urlopen(request, timeout):
        opened.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(json.dumps({"events": []}).encode())

    real = atp.web.read
    monkeypatch.setattr(atp.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(
        atp.web, "read", lambda r, what, cap: caps.append((what, cap)) or real(r, what, cap)
    )
    assert atp.fetch(2007) == {"events": []}
    url = ("https://site.api.espn.com/apis/site/v2/sports/tennis/atp/scoreboard"
           "?dates=20070101-20071231&limit=500")  # fmt: skip
    assert opened == [(url, atp.AGENT, 120)] and caps == [(url, atp.MAX_BYTES)]
    with pytest.raises(ValueError, match="^season 2006: ESPN's ATP matches start in 2007$"):
        atp.fetch(2006)


def test_pull_keeps_each_season_waits_between_them_and_keeps_added_fields(tmp_path, monkeypatch):
    waits, bars = [], []

    class Bar:
        def __init__(self, what, total):
            bars.append((what, total))

        def step(self):
            bars.append("step")

    monkeypatch.setattr(atp, "Progress", Bar)
    replies = {2024: {"events": [_event(_found())]}, 2025: {}}

    def pull():
        return atp.pull(tmp_path, [2024, 2025], get=replies.__getitem__, pause=2.5,
                        sleep=waits.append, clock=lambda: PULLED)  # fmt: skip

    assert pull() == [
        "ATP 2024: 1 matches, 1 new or changed",
        "ATP 2025: 0 matches, 0 new or changed",
    ]
    assert waits == [2.5] and bars == [("ESPN ATP seasons", 2), "step", "step"]
    assert atp.PAUSE >= 1  # fetch slowly, as the issue asks
    [row] = football.read(tmp_path, "ATP", PULLED)
    row.pop("pulled")
    joined = {**row, "surface": "Hard", "odds": {"PS.closing.H": 1.5}}
    football.save(tmp_path, "ATP", [joined], PULLED)
    assert pull()[0] == "ATP 2024: 1 matches, 0 new or changed"  # the new row keeps the prices
    [match] = betting.load_matches(tmp_path, ["ATP"], PULLED)
    # The closing price is also the price now, because a rule decides at the start (#3982).
    assert match.outcome == 0 and match.odds == {"PS.closing.H": 1.5, "PS.pre.H": 1.5}


def test_the_command_pulls_into_the_store(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(atp, "pull", lambda root, years: seen.append((root, list(years))) or ["x"])
    result = CliRunner().invoke(main, ["espn-tennis", "2023-2024", "--store", str(tmp_path)])
    assert result.exit_code == 0 and result.output == "x\n"
    assert seen == [(tmp_path, [2023, 2024])]


def test_the_registry_has_the_atp_ticker_and_a_sports_draw_suggests_it(monkeypatch):
    monkeypatch.setattr(d, "SUGGESTIONS", 100)  # more tickers than the market has
    registry = units.load()
    ticker = registry.tickers["ATP"]
    assert ticker.market == betting.MARKET and ticker.currency == "USD"
    assert ticker.sources == (Source(atp.DATASET, atp.DIVISION),)
    assert atp.DATASET in betting.MATCH_DATASETS
    stub = d.Draw("x", PULLED.isoformat(), 0, "strategies", "explore", betting.MARKET, "daily")
    assert "ATP" in d._ingredients(random.Random(0), registry, stub, {}, {})["tickers"]


def test_a_malformed_match_is_skipped_and_counted_without_rejecting_the_season(caplog):
    import logging

    caplog.set_level(logging.WARNING, logger=atp.log.name)
    bad_date = _found(at="not-a-date")
    bad_score = _found()
    bad_score["competitors"][0]["linescores"] = [{"value": "x"}]
    missing_status = {"competitors": []}
    rows = _rows(bad_date, bad_score, missing_status, None, _found())
    assert len(rows) == 1 and rows[0]["home"] == "Alexei Popyrin"
    assert [r.getMessage() for r in caplog.records] == ["ATP: skipped 4 malformed match(es)"]

    caplog.clear()
    assert len(_rows(_found())) == 1
    assert caplog.text == ""
