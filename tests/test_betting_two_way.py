"""Tests for two-way betting markets, such as AFL's head-to-head market (#3508)."""

# Reads data: units

from __future__ import annotations

import math
import random
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import autoeval, tick, units
from open_familyoffice import draw as d
from open_familyoffice.betting import betting
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import betting as betting_paper
from open_familyoffice.paper_trading import closing, fixtures
from open_familyoffice.sports import matches
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

NOW = datetime(2026, 1, 10, tzinfo=UTC)
START = date(2024, 3, 1)


def _afl(day: date, hg: int, ag: int, home: str = "Sydney", away: str = "Geelong",
         pre: tuple[float, float] = (1.60, 2.40),
         closing_prices: tuple[float, float] | None = (1.50, 2.60)) -> betting.Match:  # fmt: skip
    odds = {"PS.pre.H": pre[0], "PS.pre.A": pre[1]}
    if closing_prices is not None:
        odds |= {"PS.closing.H": closing_prices[0], "PS.closing.A": closing_prices[1]}
    return betting.Match("AFL", "2024", day, home, away, hg, ag, odds)


def _back(side: int):
    """A rule that backs ``side`` at Pinnacle's price, with a 0.7 forecast on it."""

    def step(history, upcoming, params, state):
        out = []
        for m in upcoming:
            price = m.odds[f"PS.pre.{betting.OUTCOMES[side]}"]
            probs = (0.6, 0.1, 0.3) if side == 0 else (0.3, 0.1, 0.6)
            out.append(betting.Forecast(m.key, probs, (betting.Bet(side, 1.0, "PS", price),)))
        return out, state

    return step


def test_a_two_way_match_prices_home_and_away_and_a_football_match_all_three():
    m = _afl(START, 80, 70)
    assert m.two_way and m.priced == (0, 2)
    assert m.quote("PS", football.PRE) == (1.60, 2.40)
    assert m.three_way("PS", football.PRE) is None
    assert m.quote("B365", football.PRE) is None
    e0 = betting.Match("E0", "2425", START, "A", "B", 1, 0,
                       {"Avg.pre.H": 2.0, "Avg.pre.D": 3.0, "Avg.pre.A": 4.0})  # fmt: skip
    assert not e0.two_way and e0.priced == (0, 1, 2)
    assert e0.quote("Avg", football.PRE) == e0.three_way("Avg", football.PRE) == (2.0, 3.0, 4.0)
    # A price at or below 1, or not finite, is no price.
    assert _afl(START, 1, 0, pre=(1.0, 2.0)).quote("PS", football.PRE) is None
    assert _afl(START, 1, 0, pre=(float("nan"), 2.0)).quote("PS", football.PRE) is None


def test_an_afl_row_gives_its_scoring_shots_and_a_blind_match_hides_them():
    row = {"division": "AFL", "season": "2024", "date": "2024-03-01", "home": "Sydney",
           "away": "Geelong", "home_goals": 86, "away_goals": 75,
           "odds": {"PS.pre.H": 1.6, "PS.closing.H": 1.5},
           "home_quarters": [[3, 2], [5, 6], [12, 14]],
           "away_quarters": [[1, 4], [8, 7], [11, 9]]}  # fmt: skip
    m = matches.from_row(row)
    # The shots are the last quarter's goals plus behinds.
    assert m == betting.Match("AFL", "2024", START, "Sydney", "Geelong", 86, 75,
                              {"PS.pre.H": 1.6, "PS.closing.H": 1.5}, 26, 20)  # fmt: skip
    assert m.blind() == betting.Match("AFL", "2024", START, "Sydney", "Geelong", None, None,
                                      {"PS.pre.H": 1.6})  # fmt: skip
    # A football row has no quarters, and an unplayed match may have an empty list.
    bare = {k: v for k, v in row.items() if k not in ("home_quarters", "odds")}
    m = matches.from_row(bare | {"away_quarters": []})
    assert (m.home_shots, m.away_shots, m.odds) == (None, None, {})


@pytest.mark.parametrize(
    ("two_way", "result", "outcome", "expected"),
    [
        (True, 0, 0, 1.2),  # a win pays the price less the stake
        (True, 2, 0, -1.0),  # a loss loses the stake
        (True, 1, 0, 0.1),  # a dead heat pays half the stake at the price: 2.2 / 2 − 1
        (True, 1, 2, 0.1),
        (False, 1, 0, -1.0),  # a football draw loses a bet on the home team
        (False, 1, 1, 1.2),
        (True, None, 0, -1.0),  # no result is no win
    ],
)
def test_settle_pays_a_dead_heat_at_half_only_in_a_two_way_market(two_way, result, outcome,
                                                                  expected):  # fmt: skip
    assert betting.settle(outcome, result, 2.2, two_way) == pytest.approx(expected)


def test_payoff_reads_the_match_s_result_and_market():
    assert betting.payoff(_afl(START, 70, 70), 0, 1.8, "PS") == pytest.approx(-0.1)
    assert betting.payoff(_afl(START, 70, 71), 2, 1.8, "PS") == pytest.approx(0.8)
    assert betting.payoff(_afl(START, 70, 71), 0, 1.8, "PS") == -1.0


def test_two_way_scores_scale_home_and_away_to_one():
    assert betting.two_way_scores((0.3, 0.4, 0.3)) == pytest.approx((0.5, 0.0, 0.5))
    assert betting.two_way_scores((0.6, 0.2, 0.2)) == pytest.approx((0.75, 0.0, 0.25))
    assert betting.two_way_scores((0.0, 1.0, 0.0)) == (0.5, 0.0, 0.5)


def test_the_closing_line_of_a_two_way_match_has_no_draw():
    probs = betting._closing_probs(_afl(START, 1, 0))
    assert probs is not None and probs[1] == 0.0
    assert probs[0] + probs[2] == pytest.approx(1.0)
    assert probs[0] > 0.6  # the home price 1.5 is the favourite's
    assert betting._closing_probs(_afl(START, 1, 0, closing_prices=None)) is None
    assert betting._pre_prices(_afl(START, 1, 0), "Avg") == ("PS", (1.60, 2.40))  # falls back to PS


def test_a_bet_on_the_draw_of_a_two_way_match_is_refused():
    m = _afl(START, 70, 70)
    with pytest.raises(ValueError, match="do not match"):
        betting._settle_bet(betting.Bet(1, 1.0, "PS", 20.0), m, 100.0, None)


def test_the_replay_settles_a_dead_heat_at_half_and_scores_only_two_outcomes():
    days = [START + timedelta(days=7 * k) for k in range(4)]
    matches = [
        _afl(days[0], 90, 60),  # home wins
        _afl(days[1], 60, 90),  # away wins
        _afl(days[2], 75, 75),  # a dead heat
        _afl(days[3], 80, 70, closing_prices=None),  # no closing line
    ]
    rep = betting.replay(matches, _back(0), {"bookmaker": "PS"}, unit_stake=0.01)
    assert rep.bets == 4
    assert rep.unit_pnls == pytest.approx((0.6, -1.0, 1.6 / 2 - 1.0, 0.6))
    # The dead heat and the match with no closing line have no score.
    assert len(rep.model_log) == len(rep.closing_log) == 2
    assert rep.model_brier[0] == pytest.approx(2 * (1 - 2 / 3) ** 2)  # (0.6, 0.3) scaled
    assert rep.model_log[0] == pytest.approx(-math.log(2 / 3))
    margin = 1.0 - 1.0 / (1 / 1.6 + 1 / 2.4)
    assert rep.margins == pytest.approx((margin,) * 4)
    # The random benchmark backs each of the two sides with half the stake.
    dead_heat = ((0.8 - 1) + (1.2 - 1)) / 2
    expected = ((0.6 - 1) / 2, (-1 + 1.4) / 2, dead_heat, (0.6 - 1) / 2)
    assert rep.random_rois == pytest.approx(expected)
    assert rep.favourite_rois == pytest.approx((0.6, -1.0, -0.2, 0.6))
    assert len(rep.pool_outcomes) == 8
    assert [x for pair in rep.pool_outcomes[4:6] for x in pair] == pytest.approx(
        [1.6, -0.2, 2.4, 0.2]
    )
    assert len(rep.clvs) == 3 and rep.clvs[0] == pytest.approx(
        1.6 * betting._closing_probs(matches[0])[0] - 1.0
    )
    # Shin's vig on an away bet reads the away price's place in the two-way quote.
    _, vig, _, _ = betting._settle_bet(betting.Bet(2, 1.0, "PS", 2.4), matches[1], 100.0, None)
    fair = betting.odds.probabilities((1.6, 2.4))[0]
    assert vig == pytest.approx(100.0 * max(0.0, 1.0 - 2.4 * fair[1]))


def _registry(strategy: Strategy) -> Registry:
    ds = Dataset("afl-tables", "AFL Tables", "AFL matches", "AFL Tables",
                 "https://afltables.com/afl/afl_index.html", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    ticker = Ticker("AFL", "AFL", "sports betting", "Australian bookmakers", True, "AUD",
                    (Source("afl-tables", "AFL"),))  # fmt: skip
    return Registry({"afl-tables": ds}, {"AFL": ticker}, {strategy.id: strategy}, {})


def test_an_afl_strategy_runs_end_to_end_from_the_store(tmp_path: Path, monkeypatch):
    strat = Strategy("afl-home-test", "AFL home", "Back the home team.", "daily", "prelive",
                     ("AFL",), (), {"bookmaker": "PS"}, benchmark="cash")  # fmt: skip
    reg = _registry(strat)
    monkeypatch.setattr(betting, "step_for", lambda s: _back(0))
    assert betting.is_betting(reg, strat)
    # The tick doesn't pull the AFL Tables match table as bars.
    assert all(src.dataset not in betting.MATCH_DATASETS for src, _ in tick._active_needs(reg))
    store = Store(tmp_path)
    assert autoeval.missing(reg, store, strat) == ["afl-tables/AFL"]
    rows = []
    for k in range(20):
        hg, ag = (80, 70) if k % 3 else (70, 70) if k == 9 else (60, 90)
        rows.append({"division": "AFL", "season": "2024", "kickoff": None,
                     "date": (START + timedelta(days=4 * k)).isoformat(), "home": "Sydney",
                     "away": "Geelong", "home_goals": hg, "away_goals": ag,
                     "odds": {"PS.pre.H": 1.7, "PS.pre.A": 2.2, "PS.closing.H": 1.65,
                              "PS.closing.A": 2.3}})  # fmt: skip
    football.save(tmp_path, "AFL", rows, NOW)
    store.record(RISK_FREE, [Bar(datetime(2024, 1, 1, tzinfo=UTC).isoformat(), {"value": 4.0})],
                 datetime(2024, 1, 2, tzinfo=UTC))  # fmt: skip
    assert autoeval.missing(reg, store, strat) == []
    ev = autoeval.evaluate_one(reg, store, strat, NOW)
    assert ev.unit == strat.id and len(ev.series) == 20
    assert {c.name for c in ev.checks} >= {"brier score vs closing", "risk-free rate"}


def test_the_registry_has_the_afl_ticker_and_a_sports_draw_suggests_it(monkeypatch):
    monkeypatch.setattr(d, "SUGGESTIONS", 100)  # more tickers than the market has
    registry = units.load()
    afl_ticker = registry.tickers["AFL"]
    assert afl_ticker.market == betting.MARKET and afl_ticker.currency == "AUD"
    assert afl_ticker.sources == (Source("afl-tables", "AFL"),)
    stub = d.Draw("x", NOW.isoformat(), 0, "strategies", "explore", betting.MARKET, "daily")
    assert "AFL" in d._ingredients(random.Random(0), registry, stub, {}, {})["tickers"]


def test_an_average_of_a_two_way_market_has_no_draw():
    books = {"pinnacle": [1.5, None, 2.6], "sportsbet": [1.55, None, 2.5],
             "tab": [1.45, None, 2.7], "betfair_ex_au": [1.6, None, 2.8],
             "neds": [1.5, 11.0, 2.6]}  # fmt: skip
    assert odds_api.average(books) is None  # three prices from too few books
    home, draw, away = odds_api.average(books, two_way=True)
    assert draw is None
    assert home == pytest.approx((1.5 + 1.55 + 1.45 + 1.5) / 4)  # the exchange is left out
    assert away == pytest.approx((2.6 + 2.5 + 2.7 + 2.6) / 4)
    assert odds_api.average(books, minimum=5, two_way=True) is None


def _afl_quote(home="Sydney Swans", away="Geelong Cats", event="afl1"):
    books = {"pinnacle": [1.5, None, 2.6], "sportsbet": [1.55, None, 2.5],
             "tab": [1.45, None, 2.7]}  # fmt: skip
    return {"id": event, "kickoff": "2026-03-12T08:30:00+00:00", "home": home, "away": away,
            "books": books}  # fmt: skip


def test_an_afl_quote_joins_the_afl_tables_rows_by_team_and_keeps_two_prices():
    m = fixtures.fixture(_afl_quote(), "AFL")
    assert (m.home, m.away, m.division) == ("Sydney", "Geelong", "AFL")
    assert m.quote("PS", football.PRE) == (1.5, 2.6)
    assert m.quote("Avg", football.PRE) == pytest.approx((1.5, 2.6))
    assert not any(k.endswith(".D") for k in m.odds)
    assert m.odds["sportsbet.pre.H"] == 1.55
    assert m.season == "2026"  # AFL Tables' season, not football-data's "2526" (#3509)
    # A club that afl.ODDS_API_TEAMS doesn't name keeps The Odds API's name.
    assert fixtures.fixture(_afl_quote(home="Tasmania Devils"), "AFL").home == ("Tasmania Devils")
    # A football quote keeps its own names.
    football_row = {**_afl_quote(home="Sydney Swans"), "books": {"pinnacle": [2.0, 3.0, 4.0]}}
    assert fixtures.fixture(football_row, "E0").home == "Sydney Swans"


def test_an_atp_quote_takes_the_sides_and_the_season_of_the_atp_rows():
    row = {"id": "t", "kickoff": "2026-03-12T08:30:00+00:00", "home": "Novak Djokovic",
           "away": "Carlos Alcaraz",
           "books": {"pinnacle": [2.6, None, 1.5], "betfred_uk": [2.5, None, 1.55],
                     "casumo": [2.7, None, 1.45]}}  # fmt: skip
    m = fixtures.fixture(row, "ATP")
    assert (m.home, m.away, m.season) == ("Carlos Alcaraz", "Novak Djokovic", "2026")
    assert m.quote("PS", football.PRE) == (1.5, 2.6)
    assert m.quote("Avg", football.PRE) == pytest.approx((1.5, 2.6))


def test_an_afl_bet_closes_on_a_two_way_quote(tmp_path):
    bet = {"event": "afl1", "division": "AFL", "home": "Sydney Swans", "away": "Geelong Cats",
           "outcome": "A", "odds": 2.7}  # fmt: skip
    found = closing.record(bet, {**_afl_quote(), "pulled": "2026-03-12T08:00:00+00:00"})
    assert (found["bookmaker"], found["odds"]) == ("PS", 2.6)
    fair = betting.odds.probabilities((1.5, 2.6))[0]
    assert found["shin"] == pytest.approx(fair[1])
    # A bet on the draw finds no price in a two-way quote, and no closing line.
    draw = closing.record({**bet, "outcome": "D"}, {**_afl_quote(), "pulled": "x"})
    assert (draw["bookmaker"], draw["odds"], draw["shin"], draw["quoted"]) == (
        None,
        None,
        None,
        "x",
    )


@pytest.mark.parametrize(("division", "expected"), [("AFL", 0.05), ("P1", -1.0)])
def test_a_level_match_settles_as_a_dead_heat_only_in_a_two_way_paper_trade(division, expected):
    bet = {"event": "e", "division": division, "outcome": "H", "odds": 2.1}
    assert closing.unit_return(bet, "D") == pytest.approx(expected)
    assert closing.unit_return(bet, None) == -1.0
    t0 = datetime(2026, 3, 12, 9, tzinfo=UTC)
    ledger = [{"at": t0.isoformat(), "bets": [{**bet, "share": 0.1}]},
              {"at": (t0 + timedelta(days=1)).isoformat(), "closed": [
                  {"event": "e", "outcome": "H", "odds": 2.0, "shin": 0.5}],
               "settled": [{"event": "e", "result": "D"}]}]  # fmt: skip
    rows = dict(closing.numbers(ledger))
    assert rows["Return a unit staked, at the price taken"] == (
        f"{expected:+.2%} over 1 settled bets"
    )
    at_close = betting.settle(0, 1, 2.0, division == "AFL")
    assert rows["Return a unit staked, at the best closing price"].startswith(f"{at_close:+.2%}")
    periods = betting_paper.periods(ledger, t0 + timedelta(days=3))
    assert periods[1][1] == pytest.approx(0.1 * expected / 1.0)


def test_the_match_types_stay_importable_from_betting():
    for name in ("OUTCOMES", "Bet", "Forecast", "Match", "from_row", "payoff", "settle"):
        assert getattr(betting, name) is getattr(matches, name)


def test_a_quote_with_a_book_sum_below_one_is_skipped_for_the_next_book():
    odds = {"Avg.pre.H": 3.0, "Avg.pre.A": 3.0, "PS.pre.H": 1.6, "PS.pre.A": 2.4}
    m = betting.Match("AFL", "2024", START, "A", "B", 1, 0, odds)
    assert betting._pre_prices(m, "Avg") == ("PS", (1.6, 2.4))


def test_a_bet_with_no_wager_is_skipped_and_the_next_bet_still_counts():
    days = [START + timedelta(days=7 * k) for k in range(2)]
    matches = [_afl(days[0], 90, 60), _afl(days[1], 90, 60)]

    def step(history, upcoming, params, state):
        bets = (betting.Bet(0, -1.0, "PS", 1.6), betting.Bet(0, 1.0, "PS", 1.6))
        return [betting.Forecast(m.key, (0.6, 0.1, 0.3), bets) for m in upcoming], state

    rep = betting.replay(matches, step, {"bookmaker": "PS"})
    assert rep.bets == 2 and rep.unit_pnls == pytest.approx((0.6, 0.6))


def test_the_returns_do_not_depend_on_the_bankroll_s_size():
    days = [START + timedelta(days=7 * k) for k in range(3)]
    matches = [_afl(days[0], 90, 60), _afl(days[1], 60, 90), _afl(days[2], 75, 75)]
    small = betting.replay(matches, _back(0), {"bookmaker": "PS"}, capital=0.5)
    large = betting.replay(matches, _back(0), {"bookmaker": "PS"}, capital=1000.0)
    assert small.returns == pytest.approx(large.returns)
    assert all(r != 0.0 for r in small.returns)


@pytest.mark.parametrize("zone", ["America/New_York", "Australia/Sydney"])
def test_a_fixture_s_date_is_the_utc_date_on_a_machine_in_any_zone(zone, monkeypatch):
    monkeypatch.setenv("TZ", zone)
    time.tzset()
    try:
        for clock in ("02:30", "20:00"):
            quote = {**_afl_quote(), "kickoff": f"2026-03-12T{clock}:00+00:00"}
            assert betting_paper.fixture(quote, "AFL").played == date(2026, 3, 12)
    finally:
        monkeypatch.undo()
        time.tzset()
