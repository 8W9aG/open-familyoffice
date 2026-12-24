"""Tests for the winter-break form football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_winter_break_form as fwb

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"min_break_days": 14, "form_matches": 2, "after_matches": 2, "min_gap": 0.5}
BEFORE = date(2023, 12, 10)  # the last date of play before the break
RESTART = date(2024, 1, 5)  # 26 days on: the break's end


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = BEFORE,
    season: str = "2324",
    division: str = "D2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


# Before the break, over each team's last 2 matches: Hot 3.0, Mid 0.5, Cold 0.5; Once has 1 match.
EARLY = BEFORE - timedelta(days=7)
AUTUMN = [
    _match("Cold", "Hot", (0, 3), EARLY - timedelta(days=7)),  # older: outside Hot's last 2
    _match("Hot", "Mid", (2, 0), EARLY),
    _match("Cold", "Once", (0, 1), EARLY),
    _match("Other", "Cold", (2, 0), BEFORE - timedelta(days=1)),
    _match("Mid", "Cold", (1, 1), BEFORE),
    _match("Hot", "Other", (1, 0), BEFORE),
]


def _records(history: list[betting.Match]) -> fwb.Records:
    records = fwb.Records(14)
    records.read(history)
    return records


@pytest.mark.parametrize(
    ("day", "end"),
    [
        (RESTART, RESTART),  # a 26-day gap ending in January
        (BEFORE + timedelta(days=14), BEFORE + timedelta(days=14)),  # exactly 14 days
        (BEFORE + timedelta(days=13), None),  # 13 days: no break
        (date(2024, 3, 1), None),  # a long gap that ends in March
    ],
)
def test_a_break_ends_on_the_first_winter_date_after_a_long_gap(
    day: date, end: date | None
) -> None:
    assert _records(AUTUMN).break_end(_match("Hot", "Cold", None, day)) == end


def test_a_season_with_no_match_read_has_no_break() -> None:
    assert _records([]).break_end(_match("Hot", "Cold", None, RESTART)) is None


def test_the_first_break_is_kept_and_a_later_gap_ignored() -> None:
    later = date(2024, 2, 20)
    restart = _match("Hot", "Cold", (1, 1), RESTART)
    records = _records([*AUTUMN, restart, _match("A", "B", day=later)])
    assert records.breaks[("D2", "2324")] == RESTART
    assert records.break_end(_match("A", "B", None, later + timedelta(days=20))) == RESTART


def test_form_is_points_per_match_over_the_last_matches_before_the_break() -> None:
    records = _records([*AUTUMN, _match("Hot", "Cold", (0, 2), RESTART)])
    fixture = _match("Hot", "Cold", None, RESTART + timedelta(days=7))
    assert records.form(fixture, "Hot", RESTART, 2) == 3.0
    assert records.form(fixture, "Hot", RESTART, 3) == 3.0
    assert records.form(fixture, "Mid", RESTART, 2) == 0.5
    assert records.form(fixture, "Cold", RESTART, 2) == 0.5
    assert records.form(fixture, "Cold", RESTART, 4) == pytest.approx(1 / 4)
    assert records.form(fixture, "Once", RESTART, 2) is None
    assert records.form(fixture, "Hot", RESTART, 4) is None
    assert records.since(fixture, "Cold", RESTART) == 1
    assert records.since(fixture, "Mid", RESTART) == 0


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Mid", "Hot", betting.Bet(0, 1.0, "WH", 2.1)),  # home in worse form: home
        ("Hot", "Cold", betting.Bet(2, 1.0, "WH", 3.8)),  # away in worse form: away
        ("Mid", "Cold", None),  # equal form
        ("Hot", "Once", None),  # Once has no form
        ("Once", "Hot", None),
    ],
)
def test_the_team_in_worse_form_is_backed_after_the_break(
    home: str, away: str, bet: betting.Bet | None
) -> None:
    fixture = _match(home, away, None, RESTART)
    fc = fwb.forecast(fixture, _records(AUTUMN), PARAMS)
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == (RESTART.isoformat(), home, away)


@pytest.mark.parametrize(("min_gap", "bets"), [(2.5, 1), (2.51, 0)])
def test_a_gap_equal_to_min_gap_is_bet(min_gap: float, bets: int) -> None:
    fixture = _match("Mid", "Hot", None, RESTART)  # Mid 0.5 against Hot 3.0: a gap of 2.5
    fc = fwb.forecast(fixture, _records(AUTUMN), {**PARAMS, "min_gap": min_gap})
    assert fc is not None
    assert len(fc.bets) == bets


def test_with_no_least_gap_a_tie_backs_the_away_team() -> None:
    fixture = _match("Cold", "Mid", None, RESTART)  # Cold 0.5 against Mid 0.5
    fc = fwb.forecast(fixture, _records(AUTUMN), {**PARAMS, "min_gap": 0.0})
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 3.8),)


def test_no_bet_before_a_break() -> None:
    fixture = _match("Mid", "Hot", None, BEFORE + timedelta(days=7))
    fc = fwb.forecast(fixture, _records(AUTUMN), PARAMS)
    assert fc is not None
    assert fc.bets == ()


@pytest.mark.parametrize(
    ("played", "bet"),
    [
        (1, True),  # each has played 1 match since the break, below after_matches 2
        (2, False),  # Hot has played 2: past the first quarter
    ],
)
def test_bets_stop_once_a_team_has_played_after_matches_since_the_break(
    played: int, bet: bool
) -> None:
    since = [_match("Hot", "Mid", (1, 1), RESTART + timedelta(days=7 * i)) for i in range(played)]
    if played == 2:
        since = [since[0], _match("Hot", "Other", (1, 1), RESTART + timedelta(days=7))]
    fixture = _match("Mid", "Hot", None, RESTART + timedelta(days=30))
    fc = fwb.forecast(fixture, _records([*AUTUMN, *since]), PARAMS)
    assert fc is not None
    assert bool(fc.bets) is bet


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = fwb.forecast(_match("Mid", "Cold", None, RESTART, books=books), _records(AUTUMN), PARAMS)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    books = {"Max": (9.0, 9.0, 9.0), "BFE": (9.0, 9.0, 9.0)}
    fixture = _match("Mid", "Hot", None, RESTART, books=books)
    assert fwb.forecast(fixture, _records(AUTUMN), PARAMS) is None


def test_the_bet_is_at_the_best_price_of_any_book() -> None:
    books = {"B365": (2.4, 3.4, 3.9), "WH": (2.1, 3.3, 3.8)}
    fc = fwb.forecast(_match("Mid", "Hot", None, RESTART, books=books), _records(AUTUMN), PARAMS)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.4),)


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    upcoming = [
        _match("Mid", "Hot", None, RESTART),
        _match("Cold", "Other", None, RESTART, books={}),
    ]
    forecasts, records = fwb.step(AUTUMN, upcoming, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Mid"]
    assert forecasts[0].bets == (betting.Bet(0, 1.0, "WH", 2.1),)
    assert records.seen == len(AUTUMN)
    assert records.min_break_days == 14
    more = [*AUTUMN, _match("Mid", "Hot", (0, 0), RESTART)]
    again, same = fwb.step(more, [], PARAMS, records)
    assert again == []
    assert same is records
    assert records.seen == len(more)
    assert records.breaks == {("D2", "2324"): RESTART}
    assert records.results[("D2", "2324", "Mid")][-1] == (RESTART, 1)


def test_an_unplayed_match_moves_the_last_date_but_adds_no_result() -> None:
    records = _records([*AUTUMN, _match("Hot", "Cold", None, BEFORE + timedelta(days=5))])
    assert records.last[("D2", "2324")] == BEFORE + timedelta(days=5)
    assert len(records.results[("D2", "2324", "Hot")]) == 3


def test_a_team_never_read_has_no_form_and_no_matches_since_the_break() -> None:
    records = _records(AUTUMN)
    fixture = _match("Nobody", "Hot", None, RESTART)
    assert records.form(fixture, "Nobody", RESTART, 2) is None
    assert records.since(fixture, "Nobody", RESTART) == 0


def test_an_unplayed_match_does_not_stop_the_reading() -> None:
    records = _records([_match("Hot", "Cold", None, EARLY - timedelta(days=14)), *AUTUMN])
    assert len(records.results[("D2", "2324", "Hot")]) == 3
