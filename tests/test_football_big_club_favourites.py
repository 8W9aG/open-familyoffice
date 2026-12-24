"""Tests for the big-club strong-favourite football strategy."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_big_club_favourites as fbc


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _played(season: str, day: date, home: str, away: str, hg: int, ag: int) -> betting.Match:
    return betting.Match("E0", season, day, home, away, hg, ag, {})


def _fixture(
    home: str, away: str, books: dict[str, tuple[float, float, float]], day: date = date(2024, 9, 9)
) -> betting.Match:
    return betting.Match("E0", "2425", day, home, away, None, None, _odds(books))


# Last season's points: Big 6, Mid 3 (goal difference -1), Small 3 (-3), Low 1 (0), Gone 1 (-1).
LAST = [
    _played("2324", date(2024, 1, 1), "Big", "Mid", 2, 0),
    _played("2324", date(2024, 1, 2), "Big", "Small", 3, 0),
    _played("2324", date(2024, 1, 3), "Mid", "Small", 1, 0),
    _played("2324", date(2024, 1, 4), "Small", "Gone", 1, 0),
    _played("2324", date(2024, 1, 5), "Gone", "Low", 0, 0),
]
# This season's first round, then Big's second match: Gone has left, New has come up.
ROUND_ONE = [
    _played("2425", date(2024, 8, 1), "Big", "New", 1, 0),
    _played("2425", date(2024, 8, 1), "Mid", "Small", 1, 1),
    _played("2425", date(2024, 8, 2), "Low", "Big", 0, 2),
]
HISTORY = LAST + ROUND_ONE
STRONG = (1.30, 5.5, 11.0)  # home fair probability about 0.74


def _tables(matches: list[betting.Match]) -> fbc.Tables:
    tables = fbc.Tables()
    tables.read(matches)
    return tables


def test_big_clubs_ranks_last_seasons_table_among_this_seasons_clubs() -> None:
    tables = _tables(HISTORY)
    assert fbc.big_clubs(tables, "E0", "2425", 2) == {"Big", "Mid"}
    assert fbc.big_clubs(tables, "E0", "2425", 4) == {"Big", "Mid", "Small", "Low"}


def test_big_clubs_leaves_out_a_club_that_is_not_in_this_season() -> None:
    # Without Big this season, Low (1 point) is ranked. Gone (1 point, worse goal difference)
    # is not, as it is not in this season.
    no_big = [m for m in HISTORY if "Big" not in (m.home, m.away) or m.season == "2324"]
    no_big += [_played("2425", date(2024, 8, 3), "Low", "Mid", 0, 0)]
    assert fbc.big_clubs(_tables(no_big), "E0", "2425", 3) == {"Mid", "Small", "Low"}


def test_big_clubs_is_empty_before_the_first_round_is_played() -> None:
    assert fbc.big_clubs(_tables(LAST), "E0", "2425", 3) == set()
    assert fbc.big_clubs(_tables(LAST + ROUND_ONE[:2]), "E0", "2425", 3) == set()
    assert fbc.big_clubs(_tables(HISTORY), "E0", "2324", 3) == set()  # no season before


def test_step_backs_a_big_strong_favourite_at_pinnacles_price() -> None:
    fixture = _fixture("Big", "New", {"PS": STRONG, "B365": (1.35, 5.0, 10.0)})
    forecasts, tables = fbc.step(HISTORY, [fixture], {"min_prob": 0.6, "top": 3})
    (fc,) = forecasts
    assert fc.bets == (betting.Bet(0, 1.0, "PS", 1.30),)
    assert abs(sum(fc.probs) - 1.0) < 1e-12
    assert tables.seen == len(HISTORY)


def test_step_backs_a_big_away_favourite() -> None:
    fixture = _fixture("New", "Big", {"PS": (11.0, 5.5, 1.30)})
    (fc,), _ = fbc.step(HISTORY, [fixture], {})
    assert fc.match_key == fixture.key
    assert fc.bets == (betting.Bet(2, 1.0, "PS", 1.30),)


def test_big_clubs_breaks_a_full_tie_by_the_tables_first_seen_order() -> None:
    # First and Busy are level on points (3), goal difference (+1) and goals (2); Busy played twice.
    last = [
        _played("2324", date(2024, 1, 1), "First", "X", 2, 1),
        _played("2324", date(2024, 1, 2), "Busy", "Y", 2, 0),
        _played("2324", date(2024, 1, 3), "Z", "Busy", 1, 0),
    ]
    now = [
        _played("2425", date(2024, 8, 1), "First", "Busy", 0, 0),
        _played("2425", date(2024, 8, 2), "Busy", "First", 0, 0),
    ]
    assert fbc.big_clubs(_tables(last + now), "E0", "2425", 1) == {"First"}


def test_step_reads_min_prob_and_top_from_the_parameters() -> None:
    strong = _fixture("Big", "New", {"PS": STRONG})
    (fc,), _ = fbc.step(HISTORY, [strong], {"min_prob": 0.8})
    assert fc.bets == ()
    edge = fbc.fair_probs(strong)
    assert edge is not None
    (fc,), _ = fbc.step(HISTORY, [strong], {"min_prob": edge[0]})  # not above, so no bet
    assert fc.bets == ()
    low = _fixture("Low", "New", {"PS": STRONG})
    (fc,), _ = fbc.step(HISTORY, [low], {"top": 4})
    assert fc.bets == (betting.Bet(0, 1.0, "PS", 1.30),)


def test_step_skips_a_strong_favourite_that_is_not_a_big_club() -> None:
    fixture = _fixture("Low", "New", {"PS": STRONG})
    (fc,), _ = fbc.step(HISTORY, [fixture], {"top": 3})
    assert fc.bets == ()


def test_step_skips_a_big_club_that_is_not_a_strong_favourite() -> None:
    fixture = _fixture("Big", "New", {"PS": (1.70, 4.0, 5.5)})  # fair probability about 0.57
    (fc,), _ = fbc.step(HISTORY, [fixture], {})
    assert fc.bets == ()


def test_step_skips_a_big_strong_favourite_before_the_first_round_is_played() -> None:
    fixture = _fixture("Big", "New", {"PS": STRONG}, date(2024, 8, 1))
    (fc,), _ = fbc.step(LAST, [fixture], {})
    assert fc.bets == ()


def test_step_places_no_bet_once_pinnacle_is_stale() -> None:
    fixture = _fixture("Big", "New", {"PS": STRONG}, fbc.PINNACLE_STALE_FROM)
    (fc,), _ = fbc.step(HISTORY, [fixture], {})
    assert fc.bets == ()


def test_step_without_pinnacle_gives_the_mean_odds_forecast_and_no_bet() -> None:
    soft = _fixture("Big", "New", {"B365": STRONG})
    bare = _fixture("Big", "Other", {"Avg": STRONG})  # a summary, not an individual book
    forecasts, _ = fbc.step(HISTORY, [soft, bare], {})
    (fc,) = forecasts
    assert fc.match_key == soft.key
    assert fc.bets == ()
    assert fc.probs[0] > 0.7


def test_step_reuses_its_tables_and_reads_only_new_matches() -> None:
    _, tables = fbc.step(LAST, [], {})
    assert tables.seen == len(LAST)
    _, again = fbc.step(HISTORY, [], {}, tables)
    assert again is tables
    assert tables.rows[("E0", "2425")]["Big"][3] == 2


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-big-club-favourites"

    assert betting.step_for(_Unit()) is fbc.step  # type: ignore[arg-type]
