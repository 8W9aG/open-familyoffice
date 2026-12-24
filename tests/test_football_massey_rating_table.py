"""Tests for the opponent-adjusted rating against the table football strategy (Massey, 1997)."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_massey_rating_table as mrt
from open_familyoffice.strategies.football.situational.football_goal_difference_table import Record

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
DAY = date(2023, 12, 20)
START = date(2023, 8, 1)
# S beats W by 3, P draws S, and Q beats W by 1. Each pair plays home and away, so the home
# advantage is 0. Raw goal difference favours Q (+1 a match) over P (0). But P drew the strong
# team and Q beat the weak one, so P's rating (1.25) is above Q's (-0.75). P has 1 point a match
# and Q has 3.
SCHEDULE = [("S", "W", 3, 0), ("P", "S", 0, 0), ("Q", "W", 1, 0)]


def _match(
    home: str,
    away: str,
    goals: tuple[int | None, int | None] = (None, None),
    played: date = DAY,
    books: dict[str, Prices] | None = None,
    season: str = "2324",
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("SP2", season, played, home, away, goals[0], goals[1], odds)


def _history() -> list[betting.Match]:
    out: list[betting.Match] = []
    for i, (home, away, scored, conceded) in enumerate(SCHEDULE):
        out.append(_match(home, away, (scored, conceded), START + timedelta(days=i)))
        out.append(_match(away, home, (conceded, scored), START + timedelta(days=7 + i)))
    return out


def _ratings(history: list[betting.Match]) -> mrt.Ratings:
    ratings = mrt.Ratings()
    ratings.read(history)
    return ratings


def test_the_fit_rates_each_team_by_its_opponents() -> None:
    games = [(h, a, s - c) for h, a, s, c in SCHEDULE] + [(a, h, c - s) for h, a, s, c in SCHEDULE]
    rated, home = mrt.fit(games)
    assert rated == pytest.approx({"S": 1.25, "P": 1.25, "Q": -0.75, "W": -1.75})
    assert sum(rated.values()) == pytest.approx(0.0)
    assert home == pytest.approx(0.0)


def test_the_fit_takes_out_the_home_advantage() -> None:
    # A wins by 3 at home and by 1 away: a gap of 2 and a home advantage of 1.
    rated, home = mrt.fit([("A", "B", 3), ("B", "A", -1)])
    assert rated == pytest.approx({"A": 1.0, "B": -1.0})
    assert home == pytest.approx(1.0)


def test_the_fit_of_no_games_is_empty() -> None:
    assert mrt.fit([]) == ({}, 0.0)


def test_ratings_hold_each_season_skip_unplayed_matches_and_refit_on_new_games() -> None:
    history = [
        _match("A", "B", (3, 1)),
        _match("A", "B", (None, None)),
        _match("A", "B", (1, None)),
        _match("A", "C", (0, 0), season="2223"),
    ]
    ratings = _ratings(history)
    fixture = _match("A", "B")
    assert ratings.games[("SP2", "2324")] == [("A", "B", 2)]
    assert ratings.games[("SP2", "2223")] == [("A", "C", 0)]  # read past the unplayed matches
    assert ratings.record(fixture, "A") == Record(1, 2, 3)
    assert ratings.rating(fixture, "Nobody") == 0.0
    first = ratings.rating(fixture, "A") - ratings.rating(fixture, "B")
    ratings.read([*history, _match("B", "A", (4, 0))])
    assert ratings.tables.seen == 5
    assert ratings.rating(fixture, "A") - ratings.rating(fixture, "B") != pytest.approx(first)
    assert ratings.fitted[("SP2", "2324")][0] == 2
    assert ratings.rating(_match("X", "Y", season="1920"), "X") == 0.0


@pytest.mark.parametrize(
    ("home", "away", "gap", "side"),
    [
        (Record(10, 0, 14), Record(10, 0, 16), 0.3, mrt.HOME),  # the rating backs home
        (Record(10, 0, 16), Record(10, 0, 14), -0.3, mrt.AWAY),  # the rating backs away
        (Record(10, 0, 16), Record(10, 0, 14), 0.3, None),  # the table agrees
        (Record(10, 0, 16), Record(10, 0, 16), 0.3, None),  # equal points: no disagreement
        (Record(10, 0, 16), Record(10, 0, 16), -0.3, None),  # equal points, the other way
        (Record(10, 0, 14), Record(10, 0, 16), 0.1, None),  # a gap of 0.1 is under 0.2
        (Record(10, 0, 14), Record(10, 0, 16), 0.2, mrt.HOME),  # a gap of exactly 0.2 counts
        (Record(10, 0, 16), Record(10, 0, 14), -0.2, mrt.AWAY),  # and away
        (Record(9, 0, 14), Record(10, 0, 16), 0.3, None),  # home has too few matches
        (Record(10, 0, 14), Record(9, 0, 16), 0.3, None),  # away has too few matches
    ],
)
def test_favoured_backs_the_rating_against_the_table(
    home: Record, away: Record, gap: float, side: int | None
) -> None:
    assert mrt.favoured(home, away, gap, 10, 0.2) == side


def test_favoured_compares_points_per_match_not_totals() -> None:
    # Home: 12 matches, 18 points (1.5 a match). Away: 10 matches, 16 points (1.6 a match).
    assert mrt.favoured(Record(12, 0, 18), Record(10, 0, 16), 0.3, 10, 0.2) == mrt.HOME


def test_the_team_the_rating_favours_is_backed_where_raw_goal_difference_is_not() -> None:
    ratings = _ratings(_history())
    fc = mrt.forecast(_match("P", "Q"), ratings, 2, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(mrt.HOME, 1.0, "WH", 2.1),)
    away = mrt.forecast(_match("Q", "P"), ratings, 2, 0.2)
    assert away is not None
    assert away.bets == (betting.Bet(mrt.AWAY, 1.0, "WH", 3.8),)


def test_no_bet_and_no_fit_before_the_minimum_matches() -> None:
    ratings = _ratings(_history())
    fc = mrt.forecast(_match("P", "Q"), ratings, 3, 0.2)
    assert fc is not None and fc.bets == ()
    assert ratings.fitted == {}


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = mrt.forecast(_match("A", "B", books=books), mrt.Ratings(), 10, 0.2)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()
    assert fc.match_key == ("2023-12-20", "A", "B")


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    ratings = _ratings(_history())
    only = {"Avg": (2.0, 3.4, 4.0), "Max": (2.6, 3.6, 4.5), "BFE": (2.7, 3.7, 4.8)}
    assert mrt.forecast(_match("P", "Q", books=only), ratings, 2, 0.2) is None
    fc = mrt.forecast(_match("P", "Q", books={**only, "B365": (2.0, 3.4, 3.6)}), ratings, 2, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(mrt.HOME, 1.0, "B365", 2.0),)


def test_the_best_price_is_on_the_side_backed_not_the_whole_quote() -> None:
    books = {"B365": (2.1, 3.3, 3.8), "WH": (2.2, 3.2, 3.6)}
    fc = mrt.forecast(_match("Q", "P", books=books), _ratings(_history()), 2, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(mrt.AWAY, 1.0, "B365", 3.8),)


def test_step_reads_only_new_history_and_its_parameters() -> None:
    history = _history()
    fixture, bare = _match("P", "Q"), _match("P", "Q", books={})
    forecasts, state = mrt.step([], [fixture, bare], {"min_matches": 2})
    assert state.tables.seen == 0
    assert [fc.bets for fc in forecasts] == [()]
    first = state
    forecasts, state = mrt.step(history, [fixture], {"min_matches": 2}, state)
    assert state is first  # the state carries on, so each call reads only the new matches
    assert state.tables.seen == len(history)
    assert len(state.games[("SP2", "2324")]) == len(history)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(mrt.HOME, 1.0, "WH", 2.1),)]
    default, _ = mrt.step(history, [fixture], {}, state)
    assert [fc.bets for fc in default] == [()]  # the default minimum is 10 matches
    wide, _ = mrt.step(history, [fixture], {"min_matches": 2, "min_rating_gap": 9.0}, state)
    assert [fc.bets for fc in wide] == [()]
    near, _ = mrt.step(history, [fixture], {"min_matches": 2, "min_rating_gap": 1.9}, state)
    assert [fc.bets for fc in near] == [(betting.Bet(mrt.HOME, 1.0, "WH", 2.1),)]


def test_a_season_is_fitted_again_only_when_it_has_new_games(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[int] = []
    real = mrt.fit

    def counted(games: list[mrt.Game]) -> tuple[dict[str, float], float]:
        calls.append(len(games))
        return real(games)

    monkeypatch.setattr(mrt, "fit", counted)
    history = _history()
    ratings = _ratings(history)
    fixture = _match("P", "Q")
    assert ratings.rating(fixture, "P") == pytest.approx(1.25)
    assert ratings.rating(fixture, "Q") == pytest.approx(-0.75)
    assert calls == [6]
    ratings.read([*history, _match("P", "Q", (0, 1))])
    ratings.rating(fixture, "P")
    ratings.rating(fixture, "Q")
    assert calls == [6, 7]
